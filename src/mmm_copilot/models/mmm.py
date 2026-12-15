"""Bayesian Marketing Mix Model built on PyMC-Marketing.

What it does, in order:
  1. prepares the inputs (promotion columns, standardised controls, trend)
  2. fits the model with MCMC sampling and checks the sampler was healthy
  3. measures accuracy (in-sample and on held-out weeks), including interval coverage
  4. turns the posterior into business numbers WITH uncertainty ranges:
     contribution, average ROAS, marginal ROAS, saturation curves, "probability this channel is best"
  5. saves/loads the fitted model

All sales numbers are in real units. PyMC-Marketing works internally on a 0-1 scale
(sales divided by max sales, spend divided by max spend); we convert back with `target_scale`/`channel_scale`.
"""
import json
from pathlib import Path

import arviz as az
import numpy as np
import pandas as pd
from pymc_marketing.mmm import MMM, GeometricAdstock, LogisticSaturation

try:                                           # where the Prior class lives depends on the library version
    from pymc_extras.prior import Prior
except ImportError:                            # pragma: no cover
    from pymc_marketing.prior import Prior

LOW_PCT, HIGH_PCT = 3, 97          # a 94% range
DEFAULT_SAMPLER = dict(chains=4, draws=1000, tune=1000, target_accept=0.95, random_seed=42)


# ---------------------------------------------------------------- metrics
def r2_score(actual, pred) -> float:
    return float(1 - ((actual - pred) ** 2).sum() / ((actual - actual.mean()) ** 2).sum())


def mape(actual, pred) -> float:
    return float(np.mean(np.abs((actual - pred) / actual)) * 100)


def accuracy_report(actual, draws) -> dict:
    """actual: real sales (1 value per week). draws: predictions, one row per week, one column per posterior sample."""
    pred = draws.mean(axis=1)
    low, high = np.percentile(draws, [LOW_PCT, HIGH_PCT], axis=1)
    return {"r2": r2_score(actual, pred), "mape_pct": mape(actual, pred),
            "interval_coverage_pct": float(np.mean((actual >= low) & (actual <= high)) * 100)}


def _range(samples: np.ndarray) -> dict:
    """mean and 94% range of a 1-D array of posterior samples."""
    return {"mean": float(samples.mean()), "low": float(np.percentile(samples, LOW_PCT)),
            "high": float(np.percentile(samples, HIGH_PCT))}


class BayesianMMM:
    def __init__(self, media_cols: list[str], target: str = "sales", date_col: str = "date",
                 holiday_col: str = "holiday", competitor_col: str = "competitor_spend",
                 l_max: int = 8, yearly_seasonality: int = 2, include_trend: bool = True,
                 baseline_nonnegative: bool = True):
        self.media_cols, self.target, self.date_col = list(media_cols), target, date_col
        self.holiday_col, self.competitor_col = holiday_col, competitor_col
        self.l_max, self.yearly_seasonality, self.include_trend = l_max, yearly_seasonality, include_trend
        self.baseline_nonnegative = baseline_nonnegative
        self.mmm = None                      # the PyMC-Marketing model; created in fit() / load()
        self.prep_ = {}                      # facts learned from the training data (means, promo columns...)

    # ================================================================ 1. input preparation
    def _learn_prep(self, df: pd.DataFrame) -> None:
        """Remember how to transform data, using the TRAINING data only."""
        p = self.prep_
        p["start_date"] = str(df[self.date_col].min().date())
        years = (df[self.date_col] - df[self.date_col].min()).dt.days / 365.25
        p["trend_mean"], p["trend_std"] = float(years.mean()), float(years.std())
        comp = df[self.competitor_col]
        p["comp_mean"], p["comp_std"] = float(comp.mean()), float(comp.std()) or 1.0
        if "sales_promotion" in df.columns:                    # promotion still stored as text
            p["promo_mode"] = "text"
            counts = df["sales_promotion"].value_counts()
            p["promo_levels"] = list(counts.index[1:])         # most common type = the reference
        else:                                                  # promotion already one-hot encoded
            p["promo_mode"] = "dummies"
            cols = [c for c in df.columns if "promo" in c.lower()]
            if len(cols) == 4:                                 # all types present -> drop "Normal"
                cols = [c for c in cols if not c.lower().endswith("normal")]
            p["promo_source_cols"] = cols

    def _promo_features(self, df: pd.DataFrame) -> pd.DataFrame:
        p = self.prep_
        if p["promo_mode"] == "text":
            out = pd.DataFrame({f"promo_{lv.replace(' ', '_')}": (df["sales_promotion"] == lv).astype(int)
                                for lv in p["promo_levels"]}, index=df.index)
        else:
            out = df[p["promo_source_cols"]].astype(int).copy()
            out.columns = [c.replace(" ", "_") for c in out.columns]
        return out

    def _design(self, df: pd.DataFrame):
        """Build the (X, y) tables PyMC-Marketing expects."""
        p = self.prep_
        X = df[[self.date_col] + self.media_cols].copy()
        X[self.holiday_col] = df[self.holiday_col].astype(float)
        X[self.competitor_col] = (df[self.competitor_col] - p["comp_mean"]) / p["comp_std"]   # standardised
        if self.include_trend:
            years = (df[self.date_col] - pd.Timestamp(p["start_date"])).dt.days / 365.25
            X["trend"] = (years - p["trend_mean"]) / p["trend_std"]
        X = pd.concat([X, self._promo_features(df)], axis=1)
        y = df[self.target] if self.target in df.columns else None
        return X, y

    def _control_cols(self, X: pd.DataFrame) -> list[str]:
        return [c for c in X.columns if c != self.date_col and c not in self.media_cols]

    def _build(self, controls: list[str]) -> MMM:
        # Sales cannot be negative with no marketing, so the baseline (intercept) may not be negative.
        config = {"intercept": Prior("HalfNormal", sigma=0.5)} if self.baseline_nonnegative else None
        return MMM(model_config=config, date_column=self.date_col, channel_columns=self.media_cols,
                   target_column=self.target, adstock=GeometricAdstock(l_max=self.l_max),
                   saturation=LogisticSaturation(), control_columns=controls,
                   yearly_seasonality=self.yearly_seasonality)

    # ================================================================ 2. fitting and diagnostics
    def fit(self, df: pd.DataFrame, **sampler_kwargs) -> "BayesianMMM":
        """Run MCMC. Pass e.g. chains=2, draws=500 to override the defaults."""
        self._learn_prep(df)
        X, y = self._design(df)
        self.mmm = self._build(self._control_cols(X))
        self.mmm.fit(X, y, **{**DEFAULT_SAMPLER, **sampler_kwargs})
        return self

    def diagnostics(self) -> dict:
        """Was the sampler healthy? (r-hat <= 1.01, enough effective samples, no divergences)."""
        divergences = int(self.mmm.idata["sample_stats"]["diverging"].sum())
        s = az.summary(self.mmm.fit_result, var_names=["saturation_beta", "saturation_lam", "adstock_alpha",
                                                       "intercept_contribution", "y_sigma"])
        max_rhat, min_ess = float(s["r_hat"].max()), float(s["ess_bulk"].min())
        return {"divergences": divergences, "max_r_hat": max_rhat, "min_ess_bulk": min_ess,
                "ok": divergences == 0 and max_rhat <= 1.01 and min_ess >= 400}

    # ================================================================ 3. prediction and accuracy
    def _target_scale(self) -> float:
        return float(self.mmm.get_scales_as_xarray()["target_scale"])

    def predict_draws(self, df: pd.DataFrame, include_history: bool = False) -> np.ndarray:
        """Predicted sales in real units. Shape: (weeks, posterior samples).
        include_history=True: borrow the last training weeks so carry-over (adstock) is right for new weeks."""
        X, _ = self._design(df)
        pp = self.mmm.sample_posterior_predictive(X, extend_idata=False, combined=True,
                                                  include_last_observations=include_history, random_seed=1)
        return pp["y"].values * self._target_scale()

    def accuracy(self, df: pd.DataFrame) -> dict:
        """Accuracy on the weeks the model was trained on."""
        return accuracy_report(df[self.target].values, self.predict_draws(df))

    def holdout_evaluate(self, df: pd.DataFrame, holdout_weeks: int = 12, **sampler_kwargs) -> dict:
        """Fit a SEPARATE model without the last weeks, then predict them. Self is not changed."""
        train, test = df.iloc[:-holdout_weeks], df.iloc[-holdout_weeks:]
        held = BayesianMMM(self.media_cols, self.target, self.date_col, self.holiday_col,
                           self.competitor_col, self.l_max, self.yearly_seasonality, self.include_trend,
                           self.baseline_nonnegative)
        held.fit(train, **sampler_kwargs)
        acc = accuracy_report(test[self.target].values, held.predict_draws(test, include_history=True))
        return {"holdout_weeks": holdout_weeks, "holdout_r2": acc["r2"], "holdout_mape_pct": acc["mape_pct"],
                "holdout_coverage_pct": acc["interval_coverage_pct"], "holdout_diagnostics": held.diagnostics()}

    # ================================================================ 4. business numbers with uncertainty
    def _samples(self, name: str, **sel) -> np.ndarray:
        """Posterior variable as an array with the sample axis (chain+draw merged) last."""
        a = self.mmm.idata["posterior"][name]
        if sel:
            a = a.sel(**sel)
        return a.stack(sample=("chain", "draw"))

    def summary(self, df: pd.DataFrame, metrics: dict | None = None) -> dict:
        """Everything the agent's MMM tool needs, as plain JSON-friendly Python. `df` = the training data."""
        media = self.media_cols
        ts = self._target_scale()
        n_weeks, total_sales = len(df), float(df[self.target].sum())
        scales = self.mmm.get_scales_as_xarray()["channel_scale"]
        cs = scales.sel(channel=media).values                                          # (channels,)

        contrib = (self._samples("channel_contribution").sel(channel=media) * ts).sum("date")
        contrib = contrib.transpose("channel", "sample").values                        # (channels, samples)
        beta = self._samples("saturation_beta").sel(channel=media).transpose("channel", "sample").values
        lam = self._samples("saturation_lam").sel(channel=media).transpose("channel", "sample").values
        alpha = self._samples("adstock_alpha").sel(channel=media).transpose("channel", "sample").values

        spend = df[media].values                                                       # (weeks, channels)
        total_spend = spend.sum(axis=0)
        typical = np.array([spend[spend[:, i] > 0, i].mean() if (spend[:, i] > 0).any() else 0.0
                            for i in range(len(media))])

        avg_roas = contrib / np.where(total_spend > 0, total_spend, np.nan)[:, None]
        share = 100 * contrib / total_sales
        # marginal ROAS at typical weekly spend: slope of ts*beta*tanh(lam*x/2) per unit of real spend
        x0 = (typical / cs)[:, None]
        marginal = ts * beta * (lam / (2 * cs[:, None])) * (1 - np.tanh(lam * x0 / 2) ** 2)

        best_avg = np.bincount(np.nanargmax(avg_roas, axis=0), minlength=len(media)) / avg_roas.shape[1] * 100
        best_marg = np.bincount(marginal.argmax(axis=0), minlength=len(media)) / marginal.shape[1] * 100

        channels = {}
        for i, c in enumerate(media):
            grid = np.linspace(0, 1.5 * float(spend[:, i].max()), 15)
            curve = ts * beta[i][:, None] * np.tanh(lam[i][:, None] * (grid / cs[i])[None, :] / 2)   # (samples, grid)
            channels[c] = {
                "label": c.replace("_spend", ""),
                "total_spend": float(total_spend[i]),
                "contribution": _range(contrib[i]),
                "contribution_share_pct": _range(share[i]),
                "avg_roas": _range(avg_roas[i]),
                "marginal_roas": _range(marginal[i]),
                "prob_best_avg_roas_pct": float(best_avg[i]),
                "prob_best_marginal_roas_pct": float(best_marg[i]),
                "typical_weekly_spend": float(typical[i]),
                "weeks_active": int((spend[:, i] > 0).sum()),
                "adstock_retention": float(alpha[i].mean()),
                "saturation_lam": float(lam[i].mean()),
                "response_curve": [{"weekly_spend": float(g), "weekly_sales": float(m), "low": float(lo), "high": float(hi)}
                                   for g, m, lo, hi in zip(grid, curve.mean(axis=0),
                                                           np.percentile(curve, LOW_PCT, axis=0),
                                                           np.percentile(curve, HIGH_PCT, axis=0))],
            }

        # everything that is not media
        icpt = (self._samples("intercept_contribution") * ts * n_weeks).values
        ctl = (self._samples("control_contribution") * ts).sum("date")
        sea = (self._samples("yearly_seasonality_contribution") * ts).sum("date").values

        def ctl_sum(pred):
            names = [n for n in ctl["control"].values if pred(str(n))]
            return ctl.sel(control=names).sum("control").values if names else np.zeros_like(icpt)

        other = {"baseline": icpt,
                 "trend_and_seasonality": ctl_sum(lambda n: n == "trend") + sea,
                 "promotions": ctl_sum(lambda n: "promo" in n.lower()),
                 "holiday": ctl_sum(lambda n: n == self.holiday_col),
                 "competitor": ctl_sum(lambda n: n == self.competitor_col)}
        non_media = {k: float(v.mean()) for k, v in other.items()}
        non_media["baseline_share_pct"] = 100 * non_media["baseline"] / total_sales
        media_total = contrib.sum(axis=0)

        diag = self.diagnostics()
        n_on = (spend > 0).sum(axis=1)
        warnings = ["Ranges show statistical uncertainty given the model; they do not cover the risk that the "
                    "model structure is wrong. Treat ROAS as indicative, not proven causal effects."]
        if not diag["ok"]:
            warnings.append(f"Sampler diagnostics are not clean (max r-hat {diag['max_r_hat']:.3f}, min ESS "
                            f"{diag['min_ess_bulk']:.0f}, divergences {diag['divergences']}); results may be unreliable.")
        if n_on.min() > 0:
            warnings.append(f"Every week had at least {int(n_on.min())} channels active, so there is no week "
                            "without media. The baseline vs media split is extrapolated and uncertain.")
        warnings.append("Marginal ROAS is only reliable near each channel's typical weekly spend; it says "
                        "little about spending several times more than the channel has ever spent.")
        if media_total.mean() / total_sales > 0.9:
            warnings.append("Media explains over 90% of sales in this model, which is unusually high.")
        for v in channels.values():
            r = v["avg_roas"]
            if r["mean"] > 0 and (r["high"] - r["low"]) > 1.5 * r["mean"]:
                warnings.append(f"{v['label']}: very uncertain (average ROAS 94% range {r['low']:.1f} to {r['high']:.1f}).")

        return {
            "model": {"type": "Bayesian MMM (PyMC-Marketing: geometric adstock, logistic saturation)",
                      "trained_on": {"start": str(df[self.date_col].min().date()),
                                     "end": str(df[self.date_col].max().date()), "weeks": int(n_weeks)},
                      "metrics": metrics or {}, "diagnostics": diag, "interval": "94%"},
            "channels": channels,
            "non_media": non_media,
            "totals": {"sales": total_sales, "media_contribution": float(media_total.mean()),
                       "media_share_pct": float(100 * media_total.mean() / total_sales)},
            "warnings": warnings,
        }

    # ================================================================ 5. save / load
    def save(self, path) -> None:
        """Writes <path> (the fitted model) and <path>.json (our preparation settings)."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.mmm.save(str(path))
        state = {"media_cols": self.media_cols, "target": self.target, "date_col": self.date_col,
                 "holiday_col": self.holiday_col, "competitor_col": self.competitor_col, "l_max": self.l_max,
                 "yearly_seasonality": self.yearly_seasonality, "include_trend": self.include_trend,
                 "baseline_nonnegative": self.baseline_nonnegative, "prep": self.prep_}
        path.with_suffix(".json").write_text(json.dumps(state, indent=2))

    @classmethod
    def load(cls, path) -> "BayesianMMM":
        path = Path(path)
        state = json.loads(path.with_suffix(".json").read_text())
        prep = state.pop("prep")
        obj = cls(**state)
        obj.prep_ = prep
        obj.mmm = MMM.load(str(path))
        return obj