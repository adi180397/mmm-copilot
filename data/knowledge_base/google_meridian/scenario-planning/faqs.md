# FAQs + Troubleshooting

#### My visualization chart is not appearing. Instead, it says, "Community Visualization Disabled"

![Error message indicating that community visualization is disabled.](https://developers.google.com/static/meridian/images/scenario-planner-faq1.png)


The issue is because the report hasn't been saved yet. Follow the instructions:

1. Click the "Edit and share" button at the top of the page ![Edit and share button](https://developers.google.com/static/meridian/images/scenario-planner-faq1-step1.png)
2. Click the "Acknowledge and save" button in the pop up window ![Acknowledge and save button](https://developers.google.com/static/meridian/images/scenario-planner-faq1-step2.png)
3. Scroll to find the charts that require authorization and click the "Allow" text ![Chart with allow text](https://developers.google.com/static/meridian/images/scenario-planner-faq1-step3.png)
4. In the pop up window, click the "Allow" button to grant consent to the community visualization
![Allow button in the pop up window](https://developers.google.com/static/meridian/images/scenario-planner-faq1-step4.png)
5. Refresh the page and the charts should display correctly ![Charts show up correctly](https://developers.google.com/static/meridian/images/scenario-planner-faq1-step5.png)

#### I am encountering a "Data Set Configuration Error" on the "Plan" page.

Usually, this is caused by an infeasible scenario setup. Click "See details" to get more insight into the error. If you encounter any issues that you are unable to resolve while using the tool, report the issue to the Meridian [GitHub Issues page](https://github.com/google/meridian/issues).
![Data set configuration error](https://developers.google.com/static/meridian/images/scenario-planner-image12.png) ![Community connector error details](https://developers.google.com/static/meridian/images/scenario-planner-image13.png) Example of a system error message (a) and the detailed error information (b) after clicking "See details".

#### The Colab is stuck at the "Generate dashboard" section or it takes too long to generate.

The performance of scenario generation varies depending on the model size, time granularity, and hardware selection. If you are experiencing long processing times, try reducing the granularity or limiting the reach and frequency range if enabled.
If there is still no improvement or the running cell continuously crashes, report the issue to the Meridian [GitHub Issues page](https://github.com/google/meridian/issues). To help us resolve your issue in depth, we will need detailed information on how to reproduce the error.