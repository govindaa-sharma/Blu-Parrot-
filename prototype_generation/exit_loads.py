import pandas as pd
import uuid

securities = pd.read_csv(
    "securities.csv"
)

rows = []

for _, sec in securities.iterrows():

    symbol = sec["symbol"]

    exit_load = 0

    if symbol == "INDGOVBOND10Y":

        exit_load = 1

    elif symbol == "CORPBOND":

        exit_load = 2

    rows.append({

        "exit_load_id":
            str(uuid.uuid4()),

        "security_id":
            sec["security_id"],

        "minimum_holding_days":
            30,

        "exit_load_percent":
            exit_load
    })

exit_df = pd.DataFrame(rows)

exit_df.to_csv(
    "exit_loads.csv",
    index=False
)

print(
    f"Generated {len(exit_df)} exit load records"
)