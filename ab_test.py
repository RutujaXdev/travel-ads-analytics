import numpy as np
import pandas as pd
from scipy import stats
from sqlalchemy import create_engine
from statsmodels.stats.proportion import proportions_ztest, proportion_effectsize
from statsmodels.stats.power import NormalIndPower

engine = create_engine("postgresql+psycopg2://postgres:password@localhost:5432/travel_ads")
df = pd.read_sql("select * from ab_test_raw", engine).drop(columns=["Unnamed: 0"])
df.columns = [c.replace(" ", "_") for c in df.columns]
df["converted"] = df["converted"].astype(int)

print(len(df), "rows,", df["user_id"].duplicated().sum(), "duplicate users")
summary = df.groupby("test_group")["converted"].agg(users="count", conversions="sum", rate="mean")
summary["share"] = summary["users"] / summary["users"].sum()
print(summary.round(4))

ad = df.loc[df.test_group == "ad", "converted"]
psa = df.loc[df.test_group == "psa", "converted"]
p1, p2 = ad.mean(), psa.mean()
n1, n2 = len(ad), len(psa)

z, p = proportions_ztest([ad.sum(), psa.sum()], [n1, n2])
chi_p = stats.chi2_contingency(pd.crosstab(df.test_group, df.converted))[1]

diff = p1 - p2
se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
lo, hi = diff - 1.96 * se, diff + 1.96 * se

print("ad rate", round(p1 * 100, 3), "% | psa rate", round(p2 * 100, 3), "%")
print("abs lift", round(diff * 100, 3), "pp | relative lift", round(diff / p2 * 100, 1), "%")
print("95% CI for difference:", round(lo * 100, 3), "to", round(hi * 100, 3), "pp")
print("z =", round(z, 2), "| p (z-test) =", p, "| p (chi-square) =", chi_p)

es = proportion_effectsize(p2 + 0.005, p2)
need = NormalIndPower().solve_power(es, alpha=0.05, power=0.8, ratio=1)
print("users per group to detect a 0.5pp lift at 80% power:", int(np.ceil(need)))

ads = df[df.test_group == "ad"].copy()
ads["exposure"] = pd.cut(ads["total_ads"], [0, 10, 50, 100, 250, ads["total_ads"].max()], include_lowest=True)
print(ads.groupby("exposure", observed=True)["converted"].agg(users="count", rate="mean").round(4))