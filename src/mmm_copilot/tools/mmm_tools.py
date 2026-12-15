"""MMM tool: reads the saved model results and turns them into short text for the LLM.
It never refits the model; training is a separate step (scripts/train_mmm.py)."""
import json
from pathlib import Path

from ..data.config import ROOT

RESULTS_PATH = ROOT / "artifacts" / "mmm" / "results.json"


def load_results(path: str | Path = RESULTS_PATH) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"MMM results not found at {path}. Run: python scripts/train_mmm.py")
    return json.loads(path.read_text())


def _money(x: float) -> str:
    return f"{x:,.0f}"


def _rng(d: dict, nd: int = 1, unit: str = "") -> str:
    """'8.4 (94% range 5.0 to 12.0)' from {'mean':..,'low':..,'high':..}"""
    return f"{d['mean']:.{nd}f}{unit} (94% range {d['low']:.{nd}f} to {d['high']:.{nd}f})"


def summarize(results: dict) -> str:
    """Compact, pre-sorted text so the LLM reads numbers instead of doing maths."""
    m, ch, nm, tot = results["model"], results["channels"], results["non_media"], results["totals"]
    metrics, diag = m.get("metrics", {}), m.get("diagnostics", {})
    lines = [f"Model: {m['type']}, trained on {m['trained_on']['start']} to {m['trained_on']['end']} "
             f"({m['trained_on']['weeks']} weeks). All ranges are 94% credible ranges."]
    if diag:
        lines.append("Sampler check: " + ("clean" if diag.get("ok") else "NOT clean") +
                     f" (max r-hat {diag['max_r_hat']:.3f}, min effective samples {diag['min_ess_bulk']:.0f}, "
                     f"divergences {diag['divergences']}).")
    if "holdout_r2" in metrics:
        lines.append(f"Accuracy on the last {metrics['holdout_weeks']} weeks held out from training: "
                     f"R2 {metrics['holdout_r2']:.2f}, average error {metrics['holdout_mape_pct']:.1f}%, actual sales inside "
                     f"the model's range in {metrics.get('holdout_coverage_pct', float('nan')):.0f}% of those weeks.")
    lines += ["ROAS = sales generated per 1 unit of spend (currency not specified in the data).",
              "Marginal ROAS = return on the NEXT unit of spend at typical weekly spend.",
              "'Chance best' = share of plausible model outcomes in which that channel ranks first.", "",
              "Channels (sorted by marginal ROAS, highest first):"]
    for v in sorted(ch.values(), key=lambda v: -v["marginal_roas"]["mean"]):
        lines.append(f"- {v['label']}: total spend {_money(v['total_spend'])} | share of sales "
                     f"{_rng(v['contribution_share_pct'], 1, '%')} | average ROAS {_rng(v['avg_roas'], 1)} | "
                     f"marginal ROAS {_rng(v['marginal_roas'], 1)} | chance best on average ROAS "
                     f"{v['prob_best_avg_roas_pct']:.0f}% | chance best on marginal ROAS "
                     f"{v['prob_best_marginal_roas_pct']:.0f}% | typical weekly spend "
                     f"{_money(v['typical_weekly_spend'])} | active {v['weeks_active']} weeks")
    by_avg = [v["label"] for v in sorted(ch.values(), key=lambda v: -v["avg_roas"]["mean"])]
    by_share = [v["label"] for v in sorted(ch.values(), key=lambda v: -v["contribution_share_pct"]["mean"])]
    lines += ["", "Ranking by average ROAS (best estimate): " + " > ".join(by_avg),
              "Ranking by share of sales (best estimate): " + " > ".join(by_share), "",
              f"Media overall: {tot['media_share_pct']:.1f}% of sales. Baseline {nm['baseline_share_pct']:.1f}%. "
              "Other drivers (sales units): "
              + ", ".join(f"{k.replace('_', ' ')} {_money(nm[k])}"
                          for k in ("trend_and_seasonality", "promotions", "holiday", "competitor")),
              "", "Caveats:"] + [f"- {w}" for w in results["warnings"]]
    return "\n".join(lines)