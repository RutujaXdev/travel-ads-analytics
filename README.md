# Travel Ads Performance & Budget Optimization

## Project Overview

How should a travel company allocate a fixed advertising budget across different marketing channels to maximise returns?

I built this project to explore that question by analysing advertising performance, booking revenue, cancellations and A/B test results.

An important part of the analysis was accounting for cancellations. A booking that gets cancelled doesn't generate the same value as a completed booking, so I compared advertising returns both before and after cancellations.

## Dashboard

![Power BI Dashboard](dashboard.png)

## About the Data

This project combines three datasets:

- **Advertising data:** Simulated ad spend, impressions, clicks and conversions.
- **Booking data:** Cancellation status and booking values from Kaggle's Hotel Booking Demand dataset.
- **A/B testing data:** Kaggle's Marketing A/B Testing dataset.

Advertising performance data is simulated, and the results represent an analytical exercise rather than actual company performance.

## Key Findings

| Channel | ROAS | ROAS After Cancellations |
|---|---:|---:|
| Brand/Direct | 3.08 | 2.47 |
| Bing Search | 2.71 | 1.55 |
| Google Search | 2.13 | 1.22 |
| Meta | 0.90 | 0.63 |
| Display | 0.74 | 0.26 |

**What the analysis revealed:**

- Google Search appeared profitable before cancellations, but its post-cancellation ROAS dropped to 1.22.
- Display performed poorly, generating only 0.26 in revenue for every 1 spent after cancellations.
- Reallocating budget from Meta and Display towards Bing and Google increased post-cancellation revenue by approximately 3% in the model, while keeping the total budget unchanged.
- In the A/B test, the ad group recorded a 2.56% conversion rate compared with 1.79% for the control group (p < 0.001).

## Tools & Methodology

- **SQL (PostgreSQL):** Data cleaning, transformations, booking analysis and channel-level performance calculations.
- **Python:** Data processing, statistical A/B testing and budget optimization modelling.
- **Power BI:** Interactive dashboard for analysing advertising performance, cancellations and channel returns.

## Assumptions & Limitations

- Advertising spend, impressions, clicks and conversions are simulated.
- I mapped booking types to advertising channels based on my own assumptions.
- A 15% commission rate was assumed to estimate revenue.
- Budget allocation was restricted to between 0.5x and 2x of the original channel budgets. Brand/Direct budget increases were not permitted.
- Display and Meta estimates have lower reliability.
- Random assignment of the A/B test groups could not be independently verified.

These assumptions should be considered when interpreting the results. The analysis demonstrates a modelling approach, not a validated real-world advertising strategy.

## How to Run

1. Create a PostgreSQL database named `travel_ads`.
2. Install the required Python packages:

   ```bash
   pip install pandas numpy sqlalchemy psycopg2-binary scipy statsmodels
   ```

3. Download the required datasets from Kaggle:
   - Hotel Booking Demand
   - Marketing A/B Testing

4. Configure your PostgreSQL connection credentials in the Python files. Avoid committing passwords or other credentials to GitHub.

5. Run the scripts and SQL files in the following order:

   ```text
   load_bookings.py
   01_clean_bookings.sql
   create_campaigns.py
   03_channel_performance.sql
   load_ab.py
   04_ab_summary.sql
   ab_test.py
   budget_model.py
   ```

6. Open `travel_ads_dashboard.pbix` in Power BI Desktop.

## Future Improvements

- Incorporate more reliable channel-level conversion and attribution data.
- Test alternative budget allocation strategies.
- Account for uncertainty in channel performance estimates.
- Validate A/B test group assignment and experiment design.

---

**Built by Rutuja Kulkarni**
