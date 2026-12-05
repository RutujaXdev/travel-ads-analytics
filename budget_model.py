import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://postgres:password@localhost:5432/travel_ads")

daily = pd.read_sql("select * from campaign_daily", engine)
cmap = pd.read_sql("select * from channel_map", engine)
daily["date"] = pd.to_datetime(daily["date"])
daily["month"] = daily["date"].dt.month
daily["weekend"] = (daily["date"].dt.dayofweek >= 5).astype(int)
daily = daily[(daily.bookings > 0) & (daily.spend > 0)]

rows = []
for ch, g in daily.groupby("channel"):
    fit = smf.ols("np.log(bookings) ~ np.log(spend) + C(month) + weekend", data=g).fit()
    rows.append((ch, fit.params["np.log(spend)"], fit.bse["np.log(spend)"], fit.rsquared))
elast = pd.DataFrame(rows, columns=["channel", "b", "b_se", "r2"])

tot = daily.groupby("channel").agg(spend=("spend", "sum"), bookings=("bookings", "sum")).reset_index()
keep = ["channel", "avg_booking_value", "commission_rate", "value_lost_share"]
plan = tot.merge(elast, on="channel").merge(cmap[keep], on="channel")
for c in ["avg_booking_value", "commission_rate", "value_lost_share"]:
    plan[c] = plan[c].astype(float)

plan["rev_per_booking"] = plan.avg_booking_value * plan.commission_rate * (1 - plan.value_lost_share)
plan["rev_now"] = plan.bookings * plan.rev_per_booking
plan["marginal_roas"] = plan.rev_now / plan.spend * plan.b

S0 = plan.spend.values
B0 = plan.bookings.values
R = plan.rev_per_booking.values
lo = np.full(len(plan), 0.5)
hi = np.where(plan.channel == "Brand/Direct", 1.0, 2.0)


def solve(b):
    b = np.clip(b, 0.05, 0.95)
    k = lo.copy()
    left = S0.sum() - (k * S0).sum()
    step = S0.sum() / 2000
    while left > 1e-6:
        gain = R * B0 * b * k ** (b - 1) / S0
        gain = np.where(k < hi - 1e-9, gain, -np.inf)
        if np.isinf(gain.max()):
            break
        i = int(np.argmax(gain))
        add = min(step, left, (hi[i] - k[i]) * S0[i])
        k[i] += add / S0[i]
        left -= add
    return k, (R * B0 * k ** b).sum()


k, rev_new = solve(plan.b.values)

plan["spend_new"] = k * S0
plan["change_pct"] = (k - 1) * 100
plan["bookings_new"] = B0 * k ** plan.b.values
plan["rev_new"] = R * plan.bookings_new
plan["marginal_roas_new"] = plan.rev_new / plan.spend_new * plan.b

show = plan[["channel", "b", "marginal_roas", "spend", "spend_new", "change_pct", "marginal_roas_new"]]
print(show.round(2).to_string(index=False))

now = plan.rev_now.sum()
print("total budget:", round(S0.sum()), "| spend after:", round(plan.spend_new.sum()))
print("revenue now:", round(now), "| revenue new:", round(rev_new))
print("uplift:", round((rev_new / now - 1) * 100, 1), "%")

for shift in (-2, 0, 2):
    _, r = solve(plan.b.values + shift * plan.b_se.values)
    print("elasticity", shift, "se -> uplift", round((r / now - 1) * 100, 1), "%")

curves = []
for i, ch in enumerate(plan.channel):
    for m in np.linspace(0.5, 2.0, 16):
        bk = B0[i] * m ** plan.b.values[i]
        curves.append((ch, m, S0[i] * m, bk, bk * R[i]))
curves = pd.DataFrame(curves, columns=["channel", "multiplier", "spend", "bookings", "revenue_kept"])

curves.to_sql("response_curves", engine, if_exists="replace", index=False)
plan.drop(columns=["rev_per_booking"]).to_sql("budget_plan", engine, if_exists="replace", index=False)