import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://postgres:password@localhost:5432/travel_ads")

home = Path.home()
folders = [Path(__file__).parent, home / "Downloads", home / "Desktop", home / "Documents"]

csv_path = None
for folder in folders:
    found = list(folder.rglob("marketing_AB*.csv"))
    if found:
        csv_path = found[0]
        break

print(csv_path)
df = pd.read_csv(csv_path)
print(df.columns.tolist())
print(df.head())
df.to_sql("ab_test_raw", engine, if_exists="replace", index=False)
print(len(df))