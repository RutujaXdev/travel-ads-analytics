# Travel Ads Performance & Budget Optimization

> **Data note:** Ad spend, impressions, clicks and conversions in this project are **simulated** by a script with a fixed random seed. Booking quality (cancellations, booking value) comes from the real Kaggle *Hotel Booking Demand* dataset, and the A/B test uses the real Kaggle *Marketing A/B Testing* dataset. The numbers show what the method finds, not real campaign results from any company.

## Business question

If a travel marketing team has a fixed budget, which channels deserve more money, and what is the real return once cancellations are taken out?

## Dashboard

![Dashboard](dashboard/dashboard.png)

## Key findings

**1. Cancellations change which channels look profitable.**
37% of the 119,390 bookings were cancelled. Online travel agent bookings lost 42.8% of their value to cancellations, versus 19.7% for direct bookings.

| Channel | ROAS | Cancellation-adjusted ROAS |
|---|---|---|
| Brand/Direct | 3.08 | 2.47 |
| Bing Search | 2.71 | 1.55 |
| Google Search | 2.13 | 1.22 |
| Meta | 0.90 | 0.63 |
| Display | 0.74 | 0.26 |

Google Search looks comfortably profitable until cancellations are counted, when it is barely above break-even. Display returns about a quarter of what is spent.

**2. The new ad beat the control.**
On 588,101 users, the ad group converted at 2.56% versus 1.79% for the PSA control: +0.77 percentage points (43% relative), 95% CI 0.60 to 0.94 pp, p < 0.001 (z-test and chi-square agree). The control group (23,524 users) was above the 12,474 needed to detect a 0.5 pp lift at 80% power.

**3. Reallocating the same budget raises adjusted revenue by about 3%.**
Moving spend from Meta and Display (each cut by 50%) to Bing (+70%) and Google (+8.5%) lifts cancellation-adjusted revenue by 3.1% with the total budget unchanged. The result stays between 2.9% and 3.8% when the fitted curves are varied by two standard errors.

After the move, the marginal ROAS of Google and Bing is about 0.88, below 1. The last unit of spend there returns less than it costs, so reducing total spend would be the next thing to test.

## Method

1. **Funnel and channel analysis (SQL):** impressions, clicks, bookings, CPA, ROAS, and ROAS adjusted for cancelled booking value.
2. **A/B test (Python):** two-proportion z-test, chi-square, confidence interval, power calculation, and an exposure analysis.
3. **Budget model (Python):** a log-log regression per channel (controlling for month and weekend) gives a diminishing-returns exponent. A greedy allocator then spreads the same budget to equalise marginal returns, with each channel limited to 0.5x to 2x of current spend and Brand/Direct capped at 1.0x.
4. **Dashboard (Power BI):** one page for account managers.

## Assumptions and limitations

- Spend, clicks and conversions are simulated. The diminishing-returns shape was built into the simulation, so the model recovers it by design. The method is what this project shows.
- Each ad channel borrows its booking quality from a real booking segment (Google and Bing from Online TA, Meta from Offline TA/TO, Display from Groups, Brand/Direct from Direct). This mapping is an assumption.
- Revenue is a 15% commission on booking value (assumed). Customer lifetime value is not included.
- The A/B groups are split 96/4. I assumed random assignment but could not verify it. The dataset has no ad cost, so profit per conversion cannot be calculated.
- The exposure table (conversion rate by ads seen) is correlation, not causation.
- Display and Meta have weak curve fits (R² of 0.30 and 0.44), so their cuts are less certain.
- The 0.5x to 2x limits strongly shape the recommendation. A real team would set them from business knowledge.

## How to reproduce

1. Install PostgreSQL and create a database called `travel_ads`.
2. Install the packages: `pip install pandas numpy sqlalchemy psycopg2-binary scipy statsmodels`
3. Download *Hotel Booking Demand* and *Marketing A/B Testing* from Kaggle.
4. Replace `YOUR_PASSWORD` in each script with your own Postgres password.
5. Run in this order:
   1. `scripts/load_bookings.py`
   2. `sql/01_clean_bookings.sql`
   3. `scripts/create_campaigns.py`
   4. `sql/03_channel_performance.sql`
   5. `scripts/load_ab.py`
   6. `sql/04_ab_summary.sql`
   7. `scripts/ab_test.py`
   8. `scripts/budget_model.py`
6. Open `dashboard/travel_ads_dashboard.pbix` in Power BI Desktop and connect it to `travel_ads`. (`sql/02_channel_summary.sql` is an optional exploration query.)

## Tools

Python (pandas, numpy, scipy, statsmodels), PostgreSQL, SQL, Power BI.

## About

Built by Rutuja Kulkarni
