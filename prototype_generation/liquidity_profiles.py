import pandas as pd
import uuid

securities = pd.read_csv("securities.csv")

rows = []

for _, sec in securities.iterrows():

    symbol = sec["symbol"]

    if symbol in ["INDGOVBOND10Y", "CORPBOND"]:

        category = "Moderately Liquid"
        settlement = 5

    else:

        category = "Highly Liquid"
        settlement = 2

    rows.append({

        "liquidity_profile_id":
            str(uuid.uuid4()),

        "security_id":
            sec["security_id"],

        "liquidity_category":
            category,

        "settlement_days":
            settlement,

        "lockin_days":
            0,

        "redemption_days":
            settlement
    })

liquidity_df = pd.DataFrame(rows)

liquidity_df.to_csv(
    "liquidity_profiles.csv",
    index=False
)

print(
    f"Generated {len(liquidity_df)} liquidity profiles"
)