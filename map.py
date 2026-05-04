import pandas as pd

df = pd.read_csv("daily.csv")

# normalize (VERY IMPORTANT)
df["state"] = df["state"].str.lower().str.strip()
df["district"] = df["district"].str.lower().str.strip()
df["market"] = df["market"].str.lower().str.strip()

# build mappings
state_district_map = (
    df.groupby("state")["district"]
    .unique()
    .apply(list)
    .to_dict()
)

district_market_map = (
    df.groupby("district")["market"]
    .unique()
    .apply(list)
    .to_dict()
)

# save them
import json

with open("state_district_map.json", "w") as f:
    json.dump(state_district_map, f)

with open("district_market_map.json", "w") as f:
    json.dump(district_market_map, f)

print("Done!")