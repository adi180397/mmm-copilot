# Model health score

The Meridian model health score gives a unified view of model integrity by
combining six individual health checks and the model level composite calibration
score into one metric ranging from 0 to 100. While individual diagnostics
provide granular insights into specific model components, the model health score
provides an aggregate measure on a model's health for causal inference. For a
detailed breakdown of the underlying diagnostics, see [Model health
checks](https://developers.google.com/meridian/docs/post-modeling/health-checks) and [Understand the model
level composite calibration
score](https://developers.google.com/meridian/docs/post-modeling/channel-recommendation#model-level-composite-calibration-score).

## Interpret health scores

We recommend you interpret these scores as directional insights rather than
absolute rankings of model quality. A score of 90 or greater suggests the model
does not exhibit serious statistical issues and can be used for decision making.
Conversely, a score of 70 or less indicates potential systematic errors, and you
should examine individual diagnostics closely to identify the root cause.

Keep the following guidelines in mind when evaluating your score:

- **Don't over-optimize an already high score.** Optimizing your model for small gains at high ranges (for example, from 90 to 95) does not necessarily yield a better model with additional business value. At these ranges, variations often reflect channel nuances or data noise rather than a meaningful difference in reliability. For example, a lack of prior-posterior shift leading to a slightly lower score is not always a negative signal; it may mean your prior was already well aligned with the observed data.
- **Inspect the underlying health score components.** The model health score is a relative measure for identifying potential issues, and a high overall score does not guarantee a model is accurate or reliable. Analyze the individual component checks rather than focusing solely on the aggregate score.
- **Review analysis results outside the health score.** Examining outputs not covered by the health score (such as response curves and Adstock and Hill effects) is crucial to confirming that key results align with your broader business objectives.

## Understand how the model health score is calculated

The health score logic follows a strict hierarchy where statistical validity is
a prerequisite for a meaningful result. Model
[convergence](https://developers.google.com/meridian/docs/post-modeling/health-checks.md.txt#convergence) serves as
the primary gate. If MCMC chains have not converged, the posterior estimates are
unreliable and the model's health score is zero.

For converged models, the health score is calculated as a weighted average of
component scores ($S_i$) from performed health checks such as goodness-of-fit,
negative baseline, and ROI consistency:
$$ \\text{Model health score} = \\frac{\\sum w_i S_i}{\\sum w_i}, $$

where $w_i$ represents the assigned weight for each check. For more details, see
[Understand the weighting of each health
check](https://developers.google.com/meridian/docs/post-modeling/health-score#health-checks-weights).

Each base health check uses a specific mathematical transformation to map its
diagnostic output to the 0 to 100 scale.

### Bayesian Posterior Predictive P-value (PPP)

The Bayesian PPP serves as a fundamental plausibility gate for assessing model
fit. Rather than acting as a continuous quality metric, it is treated as a
binary indicator of whether a model meets the threshold for statistical
plausibility, see [Bayesian Posterior Predictive
P-value](https://developers.google.com/meridian/docs/post-modeling/health-checks#bayesian-ppp) to learn more.

- `PASS` (Bayesian PPP `>= 0.05`): component score = 100

- `FAIL` (Bayesian PPP `< 0.05`): component score = 0

### Negative Baseline

This check evaluates the posterior probability that the baseline is negative
($P_{\\text{neg baseline}}$). The scoring methodology aligns with the health
check principle where a probability less than 0.2 represents negligible
statistical noise, while a probability exceeding 0.8 indicates a fundamental
model failure. See more details for this check in the [Negative
Baseline](https://developers.google.com/meridian/docs/post-modeling/health-checks#negative-baseline) section.
![Transformation of negative baseline probability to component score](https://developers.google.com/static/meridian/images/transformation_neg_baseline.png)

- `PASS` (Negative baseline probability `< 0.2`): component score = 100

- `REVIEW` (Negative baseline probability is between `0.2` and `0.8`): The
  score is linearly interpolated:

$$ \\text{Component score} = 100 \\times \\left(1-\\frac{P_{\\text{neg baseline}} - 0.2}{0.6}\\right) $$

- `FAIL` (Negative baseline probability `> 0.8`): component score = 0

### Goodness-of-Fit

For
[Goodness-of-Fit](https://developers.google.com/meridian/docs/post-modeling/health-checks.md.txt#goodness-of-fit),
the methodology uses a sigmoid function to map R-squared to the 0 to 100 scale,
reflecting a principle of diminishing returns. The curve heavily penalizes poor
fits, rises steeply through the middle range (0.3 to 0.7), and flattens as
R-squared approaches 1.0.
![Sigmoid transformation
of R-squared to component score](https://developers.google.com/static/meridian/images/transformation_rsq.png)

This discourages optimizing for predictive accuracy as a primary means to
achieve a higher health score, when causal inference is the true objective. It
discounts the marginal effort required to push an estimate from, for example,
0.91 to 0.93, as such gains may not correlate with better causal insights.

### Prior Posterior Shift for ROI

The score for [Prior Posterior Shift for
ROI](https://developers.google.com/meridian/docs/post-modeling/health-checks#prior-posterior-shift) is
derived from the failure rate, defined as the ratio of non-passing channels to
the total number of applicable channels, which is then passed through a power
transformation function.
![Power
transformation of failure rate to component score](https://developers.google.com/static/meridian/images/transformation_channel_level.png) $$ \\text{Component score} = 100 \\times \\left(1- \\text{failure rate}\\right)\^{0.4} $$

This creates a tolerance zone for minor noise in some channels but ensures the
score degrades rapidly if failures become systemic across the marketing mix.

### ROI Consistency

The score for [ROI
Consistency](https://developers.google.com/meridian/docs/post-modeling/health-checks#roi-consistency) is
derived from the channel failure rate using the same power transformation
methodology used for ROI prior posterior shift. This ensures that extreme ROI
values, which may indicate issues with baseline estimation or model
specification, are reflected in the health score.

### Composite Calibration Score

The [Model Level Composite Calibration
Score](https://developers.google.com/meridian/docs/post-modeling/channel-recommendation#model-level-composite-calibration-score)
is the average of the channel level composite calibration scores, where
calibrated channels are assigned a score of 100 and uncalibrated channels are
evaluated to a score between 0 and 100. Organic channels are not considered in
this metric.

## Understand the weighting of each health check

The health score follows a causal priority philosophy that emphasizes business
guardrails and causal plausibility over raw predictive power. A model that fits
historical data perfectly but violates fundamental business logic, such as
suggesting a negative baseline, receives a low score. This ensures the model is
reliable for decision making rather than merely rewarding high R squared values.
The weights assigned to each check reflect a principled hierarchy of these
criteria. Since no empirical ground truth exists for the relative importance of
these diagnostics, the preconfigured values provide a prioritized framework
designed to maintain directional reliability. We recommend you investigate each
check for a complete understanding of model health.

| Health Check | Weight |
|---|---|
| Negative Baseline | 22.5% |
| Bayesian PPP | 22.5% |
| Goodness-of-fit (R-squared) | 7.5% |
| Prior Posterior Shift for ROI | 12.5% |
| ROI Consistency | 12.5% |
| Composite Calibration Score | 22.5% |

### Understand score calculation when checks are skipped

To accommodate varying model configurations, the health score uses dynamic
normalization. If a specific check is skipped, its weight is removed from both
the numerator and the denominator. For example, the ROI Consistency check is not
performed if default priors were used; in such cases, its weight is excluded
from the calculation. The remaining weights are then normalized to ensure the
final score remains on a 0 to 100 scale regardless of the number of active
checks.