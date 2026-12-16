# Introduction to Applied Modeling

Applied modeling is the core of the Meridian workflow, where you configure, run,
and interpret the model to gain insights into your marketing performance. This
section provides a comprehensive guide to the components of the Meridian model,
from understanding the input data and core concepts to advanced customization
with priors and calibration.

## The Meridian Model

This section covers the fundamental components of the Meridian model, from the
data it requires to the core mathematical structure.

| Page | Description |
|---|---|
| [Input Data](https://developers.google.com/meridian/docs/advanced-modeling/input-data.md.txt) | This page specifies the format and structure for the data you provide to Meridian. It details the different kinds of input data, like your main **KPI** , **media activity** , and **control variables** , and explains how the **model internally transforms** this data for analysis. |
| [Control Variables](https://developers.google.com/meridian/docs/advanced-modeling/control-variables.md.txt) | This page explains **control variables** , which are factors that can influence your results but aren't part of your **marketing treatments** . It covers how to choose the right ones to ensure your model's estimates are **accurate** and **unbiased**. |
| [Organic Media and Non-Media Treatment Variables](https://developers.google.com/meridian/docs/advanced-modeling/organic-and-non-media-variables.md.txt) | This page explains how to classify **treatment variables** that don't have a direct cost. It helps you decide whether to classify an activity as "**organic media** " (like a blog post) or a "**non-media treatment**" (like a price change) for accurate modeling. |
| [Paid Search Modeling](https://developers.google.com/meridian/docs/advanced-modeling/paid-search-modeling.md.txt) | Discover the best practices for modeling **paid search** campaigns. This guide highlights the importance of using **Google Query Volume** as a control variable to get an **unbiased** understanding of your search ads' true impact. |
| [Holdout Observations (Train and Test Split)](https://developers.google.com/meridian/docs/advanced-modeling/holdout-observations.md.txt) | This guide covers the practice of **holding out** a portion of your data to **test the model's performance** . It explains how this helps in comparing different model versions and provides recommendations on the best way to select this holdout data for reliable results. |
| [The Meridian Model Specification](https://developers.google.com/meridian/docs/advanced-modeling/model-spec.md.txt) | This page provides a look at the core mathematical equation behind the **Meridian model** . It breaks down the main components, including how it handles different **geographies** , adjusts for **trends** over time, and models the **non-linear effects of media**. |
| [Prevent a Negative Baseline](https://developers.google.com/meridian/docs/advanced-modeling/prevent-negative-baseline.md.txt) | Learn how to constrain the expected **baseline outcome** aggregated over all geos and time periods to be non-negative using `allows_negative_aggregate_baseline=False`. This page explains how the **knot reparameterization** and **prior truncation** work, highlights its properties, and describes how it interacts with **priors** and **Model Health**. |
| [Reach and Frequency](https://developers.google.com/meridian/docs/advanced-modeling/reach-frequency.md.txt) | Go beyond impression counts by modeling with **reach and frequency** . This guide explains how this approach can provide a more nuanced view of your media's effectiveness by accounting for how many people you reach and how often they see your ads. |
| [Media Saturation and Lagging](https://developers.google.com/meridian/docs/advanced-modeling/media-saturation-lagging.md.txt) | Understand the two fundamental concepts of marketing effects. This guide explains "**lagging effects** " (**Adstock** ), where a campaign's impact continues over time, and "**saturation** " (**Hill function**), which accounts for the diminishing returns as you spend more. |
| [Full-Funnel MMM](https://developers.google.com/meridian/docs/advanced-modeling/full-funnel.md.txt) | Learn how **Full-Funnel MMM** unifies measurement throughout the marketing funnel. This guide explains how Meridian solves the mediator-confounder dilemma by breaking the model into two stages. |

## Time Based Parameters

Learn how to effectively model time effects, including trend and seasonality,
within Meridian.

| Page | Description |
|---|---|
| [Setting Knots](https://developers.google.com/meridian/docs/advanced-modeling/setting-knots.md.txt) | Understand how Meridian models **time effects** using "**knots** ." This guide explains what knots are, how they create a flexible baseline for your model, and provides advice on choosing the right number of knots for your data, and describes **Automatic Knot Selection** in Meridian. |
| [Set the `max_lag` Parameter](https://developers.google.com/meridian/docs/advanced-modeling/set-max-lag-parameter.md.txt) | This page explains the `max_lag` setting, which controls how long the model assumes an ad's impact will last. It discusses the trade-offs involved in choosing a longer or shorter lag period and how it affects your model. |
| [Set the `adstock_decay_spec` Parameter](https://developers.google.com/meridian/docs/advanced-modeling/set-adstock-decay-spec-parameter.md.txt) | Fine-tune how your model understands the lagging effects of media. This page describes the different decay shapes (geometric and binomial) you can choose for the **Adstock function** and provides advice on which to use based on your marketing channels. |

## Backend Configuration

Learn about backend options and configuration.

| Page | Description |
|---|---|
| [Use the JAX backend](https://developers.google.com/meridian/docs/advanced-modeling/using-jax.md.txt) | Learn about Meridian's default JAX backend, 64-bit precision, type consistency, and legacy backend options. |

## Geo versus National level modeling

Learn how National and Geo level modeling work in Meridian

| Page | Description |
|---|---|
| [National-Level Modeling](https://developers.google.com/meridian/docs/advanced-modeling/national-models.md.txt) | Learn how Meridian adapts when you only have **national-level data** instead of data broken down by region. This page explains that it's treated as a special case of the **geo-level model** and details the automatic adjustments made. |

## Priors

Priors are a key feature of Bayesian modeling that allow you to incorporate
existing knowledge into the model. This section explains how to use them
effectively.

### Intro to Priors

| Page | Description |
|---|---|
| [Introduction to Priors](https://developers.google.com/meridian/docs/advanced-modeling/intro-priors.md.txt) | Learn the basics about priors in Meridian and how to incorporate your business logic and domain expertise into your MMM. |

### Treatment Prior Types

Meridian offers several ways to define priors, each with different implications
for the model.

| Page | Description |
|---|---|
| [Choose and Configure Treatment Prior Types](https://developers.google.com/meridian/docs/advanced-modeling/how-to-choose-treatment-prior-types.md.txt) | Learn how to understand, choose and specify the best prior type for your marketing activities. This guide explains the differences between **ROI** , **mROI** , **contribution** , and **coefficient** priors, and when to use them for different treatment types. It gives **code configuration examples** with **hypothetical real world examples** for setting various treatment prior types, and includes a **flowchart** to help you choose. It also compares ROI versus mROI for budget optimization. |
| [ROI, mROI, and Contribution Parameterizations](https://developers.google.com/meridian/docs/advanced-modeling/roi-mroi-contribution-parameterizations.md.txt) | This page dives into the mathematical details of how Meridian re-parameterizes the model to let you set **priors** directly on business metrics like **ROI** , **mROI** , or **contribution**. |

### Default Priors

Understand the out-of-the-box assumptions Meridian makes to get you started.

| Page | Description |
|---|---|
| [Default Prior Distributions](https://developers.google.com/meridian/docs/advanced-modeling/default-prior-distributions.md.txt) | This page details the default "**prior distributions** " that Meridian uses out-of-the-box. Priors are the initial assumptions the model makes about its parameters before it analyzes your data. This guide shows you the statistical shapes of these default assumptions. |
| [When the KPI is not Revenue (Default)](https://developers.google.com/meridian/docs/advanced-modeling/unknown-revenue-kpi-default.md.txt) | This page explains Meridian's default priors when the key performance indicator (KPI) is not revenue. It describes the concept of a "**total paid media contribution prior**," which helps anchor the model when a direct ROI is not applicable. |

### Custom Priors

Learn how to tailor the model to your specific business context by setting
custom priors based on experiments, benchmarks, or other domain knowledge.

| Page | Description |
|---|---|
| [Calibrate treatment priors](https://developers.google.com/meridian/docs/advanced-modeling/roi-priors-and-calibration.md.txt) | Learn about "**calibration** ," the process of incorporating existing knowledge into your model using **priors** . This guide explains how you can use results from past experiments or industry benchmarks to make your model's outputs more accurate and reliable. |
| [Set Custom ROI Priors Using Past Experiments](https://developers.google.com/meridian/docs/advanced-modeling/set-custom-priors-past-experiments.md.txt) | Learn how to use the Calibration Builder to systematically translate incrementality experiment results into ROI priors for your model. It covers statistical adjustments for spend, recency, and duration, as well as Bayesian distribution merging. |
| [When the KPI is not Revenue (Custom Priors)](https://developers.google.com/meridian/docs/advanced-modeling/unknown-revenue-kpi-custom.md.txt) | When your main business goal isn't measured in revenue (like user sign-ups), setting priors can be tricky. This page offers several strategies for creating **custom priors** that are meaningful for **non-revenue KPIs**. |
| [Set Custom Priors from a Combination of Distribution Families](https://developers.google.com/meridian/docs/advanced-modeling/custom-prior-combine-distribution-families.md.txt) | This guide shows an advanced technique for creating custom priors. It explains how you can combine different **statistical distributions** to more precisely reflect your prior beliefs about how a marketing channel should perform. |