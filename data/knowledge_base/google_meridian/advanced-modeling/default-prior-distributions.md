# Default prior distributions

This section describes the default prior distributions for the Meridian
model. All prior distributions are specified by the `prior_distribution`
argument, which accepts a
[`PriorDistribution`](https://developers.google.com/meridian/reference/api/meridian/model/prior_distribution/PriorDistribution.md.txt)
object. Each parameter has its own argument in the `PriorDistribution`
constructor, and the joint prior distribution assumes that all of the priors are
independent.

Distributions can be specified as either a vector (such as,
`tfp_jax.distributions.Normal(np.array([1.0, 2.0, 3.0], dtype=np.float64),`
`np.array([1.0, 1.0, 2.0], dtype=np.float64))`) or as a scalar (such as
`tfp_jax.distributions.Normal(np.float64(1.0), np.float64(2.0))`). All
scalar distributions are broadcast to the length of the parameter vector that
they represent.

## `knot_values`

**Parameter:** \\(b_k\\)

**Default Prior:** `Normal(0, 5)`

![Probability density for the normal distribution with mean=0 and
scale=5](https://developers.google.com/static/meridian/images/normal-0-5-density.png)

**Rationale:**

- Uninformative prior dictating how much time can have an effect.
- Uninformative because you want the flexibility to allow time to have a strong effect.
- Can be learned from the data given multiple geos per time period, and also multiple time periods per knot when the number of knots is low.

## `tau_g_excl_baseline`

**Parameter:** \\(\\tau_g\\)

**Default Prior:** `Normal(0, 5)`

![Probability density for the normal distribution with mean=0 and
scale=5](https://developers.google.com/static/meridian/images/normal-0-5-density.png)

**Rationale:**

- Uninformative prior dictating geo-differences.
- Uninformative because you want the flexibility to allow geo to have a strong effect.
- Can be learned from the data given multiple time periods per geo.

## `roi_m` and `roi_rf`

**Parameter:** \\(\\text{ROI}_i\^{\[M\]},\\text{ROI}_{i}\^{\[RF\]}\\)

> [!NOTE]
> **Note:** The "\[M\]" and "\[RF\]" notation denotes media and R\&F media.

**Default Prior:** `LogNormal(0.2, 0.9)`

![Probability density for the log-normal
distribution](https://developers.google.com/static/meridian/images/lognormal-density.png)

**Rationale:**

- This prior says that *a priori* the mean ROI of each channel is 1.83, 50% of ROIs are greater than 1.22, 80% are between 0.5 and 6.0, 95% are between 0.25 and 9.0, and 99% are less than 10.0.
- If the KPI is not revenue and revenue per KPI data is unavailable, a common ROI prior is placed on all channels such that the proportion of the KPI that is incremental due to all paid media channels has a prior mean of 40% and standard deviation of 20% (referred to as a "total paid media contribution prior"). For more considerations around this default, see [Default
  total paid media contribution prior](https://developers.google.com/meridian/docs/advanced-modeling/unknown-revenue-kpi-default).
- The default distribution is strictly positive, which is required when media coefficient random effects are log-normal (`media_effects_dist='log_normal'`). A prior allowing negative values could be used when random effects are `media_effects_dist='normal'`, but this isn't generally recommended as it can inflate the posterior variance and cause MCMC sampling convergence problems.

## `mroi_m` and `mroi_rf`

**Parameter:** \\(\\text{mROI}_i\^{\[M\]},\\text{mROI}_{i}\^{\[RF\]}\\)

> [!NOTE]
> **Note:** The "\[M\]" and "\[RF\]" notation denotes media and R\&F media.

**Default Prior:** `LogNormal(0.0, 0.5)`

![Probability density for the mroi
log-normal](https://developers.google.com/static/meridian/images/lognormal-00-05-density.png)

**Rationale:**

- This prior says that *a priori* the mean mROI of each channel is 1.13, 50% of mROIs are greater than 1.0, 80% are between 0.53 and 1.90, 95% are between 0.33 and 2.66, and 99% are less than 3.20.
- By default, each channel is assigned the same mROI prior.
- If the KPI is not revenue and revenue per KPI data is unavailable, mROI priors can still be used, but you must specify a custom distribution for `roi_m` and `roi_rf`. In this case, mROI is interpreted as incremental KPI units per spend unit (attributed to a small spend increase).

> [!NOTE]
> **Note:** For more information, see [Comparison of ROI and mROI priors for paid media](https://developers.google.com/meridian/docs/advanced-modeling/how-to-choose-treatment-prior-types.md.txt#paid_media_considerations).

## `contribution_m`, `contribution_rf`, `contribution_om`, and `contribution_orf`

**Parameter:** \\(\\text{Contribution}_i\^{\[M\]},\\text{Contribution}_{i}\^{\[RF\]}\\),
\\(\\text{Contribution}_i\^{\[OM\]},\\text{Contribution}_{i}\^{\[ORF\]}\\)

> [!NOTE]
> **Note:** The "\[M\]", "\[RF\]", "\[OM\]", and "\[ORF\]" notation denotes media, R\&F media, organic media, and organic R\&F media.

**Default Prior:** `Beta(1.0, 99.0)`

![Probability density for the contribution prior distribution](https://developers.google.com/static/meridian/images/default-density-contribution.png)

**Rationale:**

- The default prior says that *a priori* the mean contribution of each channel is 1%, 50% of contribution values are greater than 0.7%, 80% are between 0.1% and 2.3%, 95% are between 0.03% and 3.7%, and 99% are less than 4.5%.
- The default distribution does not allow the contribution of any individual channel to exceed 1.0 (100% of observed outcome). However, this does not necessarily prevent the combined contribution of multiple channels from exceeding 100%.
- The default distribution is strictly positive, which is required when media coefficient random effects are log-normal (`media_effects_dist='log_normal'`). A prior allowing negative values could be used when random effects are `media_effects_dist='normal'`, but this isn't generally recommended as it can inflate the posterior variance and cause MCMC sampling convergence problems.
- The default distribution is fairly regularizing to mitigate MCMC convergence and negative baseline issues. Consider setting a custom prior that makes sense for your use case.

## `contribution_n`

**Parameter:** \\(\\text{Contribution}_i\^{\[N\]}\\)

> [!NOTE]
> **Note:** The "\[N\]" notation denotes non-media treatments.

**Default Prior:** `TruncatedNormal(0.0, 0.1, -1.0, 1.0)`

![Probability density for the contribution prior distribution](https://developers.google.com/static/meridian/images/default-density-contribution_n.png)

**Rationale:**

- The default prior says that *a priori* the mean and median contribution of each channel is 0% of total observed outcome, 80% are between -12.8% and +12.8%, and 95% are between -19.6% and +19.6%, and 99% are between -25.8% and +25.8%.
- The default prior allows negative values because non-media can have either a negative or positive contribution, depending on what the treatment is and what the corresponding baseline treatment value is. If you have prior knowledge that the contribution of a particular variable is strictly positive or negative, this should be incorporated into the prior.

## `beta_m`, `beta_rf`, `beta_om`, and `beta_orf`

**Parameter:** \\(\\beta_i\^{\[M\]},\\beta_{i}\^{\[RF\]},\\beta_{i}\^{\[OM\]},
\\beta_{i}\^{\[ORF\]}\\)

> [!NOTE]
> **Note:** The "\[M\]", "\[RF\]", "\[OM\]", and "\[ORF\]" notation denotes media, R\&F media, organic media, and organic R\&F media.

**Default Prior:** `HalfNormal(5)`

![Probability density for the half-normal distribution with
scale=5](https://developers.google.com/static/meridian/images/halfnormal-5-density.png)

**Rationale:**

- Uninformative prior distribution on the parameter for the hierarchical distribution of geo-level media effects for organic media channels for impression and reach and frequency paid media channels respectively (`beta_gom; beta_gorf`). When `media_effects_dist` is set to `'normal'`, it is the hierarchical mean. When `media_effects_dist` is set to `'log_normal'`, it is the hierarchical parameter for the mean of the underlying, log-transformed, `Normal` distribution.
- Uninformative prior distribution on the parameter for the hierarchical distribution of geo-level media effects for paid media channels for impression and reach and frequency paid media channels respectively (`beta_gm; beta_grf`). When `media_effects_dist` is set to `'normal'`, it is the hierarchical mean. When `media_effects_dist` is set to `'log_normal'`, it is the hierarchical parameter for the mean of the underlying, log-transformed, `Normal` distribution.
- Uninformative because the interpretation of `beta_m`, `beta_rf`, `beta_om` and `beta_orf` can vary widely given transformations, scaling, and the kind of media execution.
- By default, Meridian uses ROI priors (`roi_m` and `roi_rf`) for paid media channels. To use `beta_m` and `beta_rf` priors for paid media, set `media_prior_type='coefficient'` and `rf_prior_type='coefficient'`.
- By default, Meridian uses contribution priors for organic media
  channels (`contribution_om` and `contribution_orf`). To use `beta_om` and
  `beta_orf` priors for organic media, set
  `organic_media_prior_type='coefficient'` and
  `organic_rf_prior_type='coefficient'`.

  - `[M]` denotes a paid media channel with impressions.
  - `[RF]` denotes a paid media channel with reach and frequency.
  - `[OM]` denotes an organic media channel with impressions.
  - `[ORF]` denotes an organic media channel with reach and frequency.

## `eta_m`, `eta_rf`, `eta_om`, and `eta_orf`

**Parameter:** \\(\\eta_i\^{\[M\]},\\eta_{i}\^{\[RF\]},\\eta_{i}\^{\[OM\]},
\\eta_{i}\^{\[ORF\]}\\)

> [!NOTE]
> **Note:** The "\[M\]", "\[RF\]", "\[OM\]", and "\[ORF\]" notation denotes media, R\&F media, organic media, and organic R\&F media.

**Default Prior:** `HalfNormal(1)`

![Probability density for the half-normal distribution with
scale=1](https://developers.google.com/static/meridian/images/halfnormal-1-density-eta.png)

**Rationale:**

Moderate regularization encourages pooling across geos. This leads to lower
variance estimates at the cost of increased bias, and allows the model to use
the data more efficiently.

## `gamma_c` and `gamma_n`

**Parameter:** \\(\\gamma_i\^{\[C\]},\\gamma_i\^{\[N\]}\\)

> [!NOTE]
> **Note:** The "\[C\]" and "\[N\]" notation denotes controls and non-media treatments.

**Default Prior:** `Normal(0, 5)`

![Probability density for the normal distribution with mean=0 and
scale=5](https://developers.google.com/static/meridian/images/normal-0-5-density.png)

**Rationale:**

- Uninformative because of the wide range of control or non-media treatment variables you can possibly see.
- By default, Meridian uses contribution priors (`contribution_n`) for non-media treatment channels. To use `gamma_n` priors for non-media treatments, set `non_media_treatments_prior_type='coefficient'`.

## `xi_c` and `xi_n`

**Parameter:** \\(\\xi_i\^{\[C\]},\\xi_i\^{\[N\]}\\)

> [!NOTE]
> **Note:** The "\[C\]" and "\[N\]" notation denotes controls and non-media treatments.

**Default Prior:** `HalfNormal(5)`

![Probability density for the half-normal distribution with
scale=5](https://developers.google.com/static/meridian/images/halfnormal-5-density.png)

**Rationale:**

- Uninformative to allow a wide range of geo variation in control and non-media treatment variable effects.
- By default, pooling is weaker for control and non-media treatment effects than for media effects because control effects are simple linear effects (without the complexity of Hill and Adstock transformations).

## `alpha_m`, `alpha_rf`, `alpha_om`, and `alpha_orf`

**Parameter:** \\(\\alpha_i\^{\[M\]},\\alpha_{i}\^{\[RF\]},\\alpha_{i}\^{\[OM\]},
\\alpha_{i}\^{\[ORF\]}\\)

> [!NOTE]
> **Note:** The "\[M\]", "\[RF\]", "\[OM\]", and "\[ORF\]" notation denotes media, R\&F media, organic media, and organic R\&F media.

**Default Prior:** `Uniform(0, 1)`

![Probability density for the standard uniform
distribution](https://developers.google.com/static/meridian/images/uniform-0-1-density-alpha.png)

**Rationale:**

- Uninformative to allow data to inform the decay rate.

- If you have intuition about the decay rate, consider setting a custom prior
  that makes sense for your use case. See
  [The alpha prior](https://developers.google.com/meridian/docs/advanced-modeling/set-adstock-decay-spec-parameter.md.txt#the_alpha_prior)
  for guidance on setting a custom prior.

## `ec_m` and `ec_om`

**Parameter:** \\(ec_i\^{\[M\]}, ec_{i}\^{\[OM\]}\\)

> [!NOTE]
> **Note:** The "\[M\]" and "\[OM\]" notation denotes media and organic media.

**Default Prior:** `TruncatedNormal(0.8, 0.8, 0.1, 10)`. This is the conditional
distribution \\(X\|0.1 \< X \< 10\\), where \\(X \\sim N(0.8,0.8)\\).

![Probability density for a truncated normal
distribution](https://developers.google.com/static/meridian/images/truncnorm-08-08-01-100-density-ec.png)

**Rationale:**

- The data is scaled such that when \\(ec=1\\), the half-saturation happens at the median of the non-zero media units per capita across geos and time. \\(ec=X\\) means that the half-saturation happens at \\(X\\) times the median of the non-zero media units per capita across geos and time.
- This prior has mean near one, which is a reasonable a priori assumption of where the half-saturation happens.
- The truncation is done to keep the parameter within a reasonable range for parameter identifiability.
- If a channel is way under-saturated (\\(ec \> 10\\)) or way over-saturated (\\(ec \< 0.1\\)), the data does not really contain information about the half-saturation point anyway. In such cases, the `ec_m` parameter determines the shape of the response curve, but shouldn't be interpreted as an accurate estimate of half-saturation.

## `ec_rf` and `ec_orf`

**Parameter:** \\(ec_{i}\^{\[RF\]},ec_{i}\^{\[ORF\]}\\)

> [!NOTE]
> **Note:** The "\[RF\]" and "\[ORF\]" notation denotes R\&F media and organic R\&F media.

**Default Prior:** `LogNormal(0.7, 0.4) + 1`

![Probability density for a transformed log-normal
distribution](https://developers.google.com/static/meridian/images/trans-lognorm-07-04-density-ec.png)

```python
# TensorFlow Probability Syntax
import numpy as np
import tensorflow_probability.substrates.jax as tfp_jax

tfp_jax.distributions.TransformedDistribution(
    tfp_jax.distributions.LogNormal(np.float64(0.7), np.float64(0.4)),
    tfp_jax.bijectors.Shift(np.float64(1.0)),
)
```

**Rationale:**

- Moderately informative to prevent non-identification with `slope_rf`.
- Set in conjunction with the `slope_rf` prior so that the prior distribution for optimal frequency has a mean of 2.1 and 90% CI of `[1.0, 4.4]`. This is considered to be a reasonable range of optimal frequency.

## `slope_m` and `slope_om`

**Parameter:** \\(\\text{slope}_i\^{\[M\]},\\text{slope}_{i}\^{\[OM\]}\\)

> [!NOTE]
> **Note:** The "\[M\]", and "\[OM\]" notation denotes media and organic media.

**Default Prior:** `Deterministic(1)`

**Rationale:**

- Difficult to learn because of identifiability reasons.
- `Deterministic(1)` means it is restricted to concave Hill curves.
- The budget optimization algorithm produces a global optimum when Hill curves are concave. Changing this prior can lead to non-concave Hill curves and budget optimization can no longer produce a global optimum.

## `slope_rf` and `slope_orf`

**Parameter:** \\(\\text{slope}_{i}\^{\[RF\]},\\text{slope}_{i}\^{\[ORF\]}\\)

> [!NOTE]
> **Note:** The "\[RF\]" and "\[ORF\]" notation denotes R\&F media and organic R\&F media.

**Default Prior:** `LogNormal(0.7, 0.4)`

![Probability density for a log-normal
distribution](https://developers.google.com/static/meridian/images/lognormal-07-04-density-slope.png)

**Rationale:**

- Moderately informative to prevent non-identification with `ec_rf`.
- Set in conjunction with the `ec_rf` prior so that the prior distribution for
  optimal frequency has a mean of 2.1 and 90% CI of `[1, 4.4]`, a reasonable
  range of optimal frequency.

  - `[M]` denotes a paid media channel with impressions.
  - `[RF]` denotes a paid media channel with reach and frequency.
  - `[OM]` denotes an organic media channel with impressions.
  - `[ORF]` denotes an organic media channel with reach and frequency.

## `sigma`

**Parameter:** \\(\\sigma_g\\)

**Default Prior:** `HalfNormal(5)`

![Probability density for the half-normal distribution with
scale=5](https://developers.google.com/static/meridian/images/halfnormal-5-density.png)

**Rationale:**

Uninformative because residual variance varies widely by advertiser.