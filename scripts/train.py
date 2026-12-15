"""Train the Bayesian MMM on the cleaned data and save results for the agent's MMM tool.
Run after data_load.py:   python scripts/train_mmm.py      (takes a few minutes)"""
import json

import pandas as pd

from mmm_copilot.data.config import ROOT, load_config
from mmm_copilot.models.mmm import BayesianMMM
from mmm_copilot.utils.logger import get_logger

log = get_logger("train_mmm")
HOLDOUT_WEEKS = 12


def main() -> None:
    conf = load_config()
    df = pd.read_parquet(ROOT / "data" / "processed" / "mmm_clean.parquet")
    out_dir = ROOT / "artifacts" / "mmm"

    model = BayesianMMM(media_cols=conf["media"], target=conf["target"])
    log.info("Fitting Bayesian MMM on %d weeks (this takes a few minutes)", len(df))
    model.fit(df)
    diag = model.diagnostics()
    log.info("Sampler: ok=%s | max r-hat=%.3f | min ESS=%.0f | divergences=%d",
             diag["ok"], diag["max_r_hat"], diag["min_ess_bulk"], diag["divergences"])

    log.info("Holdout test: refitting without the last %d weeks", HOLDOUT_WEEKS)
    metrics = model.holdout_evaluate(df, holdout_weeks=HOLDOUT_WEEKS)
    in_sample = model.accuracy(df)
    metrics.update(in_sample_r2=in_sample["r2"], in_sample_mape_pct=in_sample["mape_pct"])
    log.info("Holdout R2=%.3f | MAPE=%.1f%% | range coverage=%.0f%%",
             metrics["holdout_r2"], metrics["holdout_mape_pct"], metrics["holdout_coverage_pct"])

    results = model.summary(df, metrics)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2))
    model.save(out_dir / "model.nc")
    log.info("Saved results.json and model.nc to %s", out_dir)

    for c, v in sorted(results["channels"].items(), key=lambda kv: -kv[1]["marginal_roas"]["mean"]):
        r, m_ = v["avg_roas"], v["marginal_roas"]
        log.info("%-12s share %5.1f%% | avg ROAS %5.2f (%.1f-%.1f) | marginal %5.2f (%.1f-%.1f) | P(best marginal) %3.0f%%",
                 v["label"], v["contribution_share_pct"]["mean"], r["mean"], r["low"], r["high"],
                 m_["mean"], m_["low"], m_["high"], v["prob_best_marginal_roas_pct"])
    for w in results["warnings"]:
        log.warning(w)


if __name__ == "__main__":
    main()