import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine("postgresql+psycopg2://postgres:password@localhost:5432/travel_ads")
rng = np.random.default_rng(42)

channels = {
    "Google Search": dict(seg="Online TA", dist="TA/TO", imps=60000, ctr=0.045, cpc=0.90, cvr=0.030),
    "Bing Search": dict(seg="Online TA", dist="TA/TO", imps=15000, ctr=0.038, cpc=0.60, cvr=0.026),
    "Meta": dict(seg="Offline TA/TO", dist="TA/TO", imps=120000, ctr=0.011, cpc=0.50, cvr=0.009),
    "Display": dict(seg="Groups", dist="TA/TO", imps=250000, ctr=0.004, cpc=0.25, cvr=0.005),
    "Brand/Direct": dict(seg="Direct", dist="Direct", imps=20000, ctr=0.08, cpc=0.70, cvr=0.035),
}

season = {1: .80, 2: .85, 3: .95, 4: 1.0, 5: 1.05, 6: 1.15,
          7: 1.30, 8: 1.30, 9: 1.10, 10: 1.0, 11: .85, 12: .90}
days = pd.date_range("2016-01-01", "2016-12-31")

rows = []
for name, p in channels.items():
    for d in days:
        bid_index = rng.uniform(0.6, 1.4)
        f = season[d.month] * (1.08 if d.dayofweek >= 5 else 1.0)
        imps = rng.poisson(p["imps"] * f * bid_index ** 0.8)
        clicks = rng.binomial(imps, p["ctr"])
        cpc = p["cpc"] * bid_index ** 0.3
        spend = round(clicks * cpc, 2)
        bookings = rng.binomial(clicks, p["cvr"])
        rows.append((d.date(), name, imps, clicks, spend, bookings, round(bid_index, 2)))

campaign = pd.DataFrame(rows, columns=["date", "channel", "impressions", "clicks", "spend", "bookings", "bid_index"])
campaign.to_sql("campaign_daily", engine, if_exists="replace", index=False)

stats = pd.read_sql(text("""
    select market_segment, distribution_channel,
           avg(booking_value) as avg_booking_value,
           avg(is_canceled) as cancel_rate,
           1 - sum(booking_value) filter (where is_canceled = 0) / sum(booking_value) as value_lost_share
    from bookings_clean
    group by 1, 2
"""), engine)
stats = stats.astype({"avg_booking_value": float, "cancel_rate": float, "value_lost_share": float})

mapping = pd.DataFrame(
    [(n, p["seg"], p["dist"]) for n, p in channels.items()],
    columns=["channel", "market_segment", "distribution_channel"],
)
channel_map = mapping.merge(stats, on=["market_segment", "distribution_channel"])
channel_map["commission_rate"] = 0.15
channel_map.to_sql("channel_map", engine, if_exists="replace", index=False)

print(len(campaign))
print(campaign.groupby("channel")[["spend", "bookings"]].sum().round(0))
print(channel_map.round(3))