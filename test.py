# import pandas as pd

# print(pd.read_csv("users.csv").columns.tolist())
# print(pd.read_csv("portfolios.csv").columns.tolist())
# print(pd.read_csv("securities.csv").columns.tolist())
# print(pd.read_csv("market_prices.csv").columns.tolist())

# print(len(pd.read_csv("transactions.csv")))

# import pandas as pd

# holdings = pd.read_csv("holdings.csv")
# securities = pd.read_csv("securities.csv")

# merged = holdings.merge(
#     securities[["security_id", "symbol"]],
#     on="security_id"
# )

# print(merged[["symbol", "quantity"]])

# import pandas as pd

# snap = pd.read_csv("portfolio_snapshots.csv")

# print("Rows:", len(snap))
# print("\nLatest Snapshot:")
# print(snap.tail(1))

# div = pd.read_csv("dividends.csv")
# print("Annual Dividend:", div["total_dividend"].sum())

# cf = pd.read_csv("fixed_income_cashflows.csv")
# print("Annual Interest:", cf["interest_received"].sum())

# tax = pd.read_csv("tax_records.csv")
# print(tax)

# import pandas as pd

# holdings = pd.read_csv("holdings.csv")
# securities = pd.read_csv("securities.csv")

# merged = holdings.merge(
#     securities[["security_id","symbol"]],
#     on="security_id"
# )

# print(merged[["symbol","quantity"]])

# import pandas as pd

# p = pd.read_csv("portfolios.csv")
# print(p["portfolio_name"].value_counts())

# import pandas as pd

# print("PORTFOLIOS")
# print(pd.read_csv("portfolios.csv").head())
# print()

# print("SECURITIES")
# print(pd.read_csv("securities.csv").columns.tolist())
# print(pd.read_csv("securities.csv")[["symbol"]].head(20))
# print()

# print("MARKET PRICES")
# mp = pd.read_csv("market_prices.csv")
# print(mp.columns.tolist())
# print(mp.head())
# print()

# print("ROWS IN MARKET PRICES")
# print(len(mp))

# import pandas as pd

# t = pd.read_csv("transactions.csv")

# print(len(t))
# print(t["portfolio_id"].nunique())
# print(t["transaction_type"].value_counts())

# import pandas as pd

# s = pd.read_csv(
#     "portfolio_snapshots.csv"
# )

# print(len(s))
# print(
#     s["portfolio_id"]
#     .nunique()
# )

# import pandas as pd

# snap = pd.read_csv(
#     "portfolio_snapshots.csv"
# )

# latest = (
#     snap.sort_values("snapshot_date")
#         .groupby("portfolio_id")
#         .tail(1)
# )

# print(
#     latest["portfolio_value"]
#     .describe()
# )

# print(
#     "\nTop 10 Values:"
# )

# print(
#     latest["portfolio_value"]
#     .sort_values(ascending=False)
#     .head(10)
# )

# import pandas as pd

# print("GOALS")
# print(pd.read_csv("goals.csv").columns.tolist())

# print("\nANALYTICS")
# print(pd.read_csv("analytics_snapshots.csv").columns.tolist())

# print("\nALLOCATIONS")
# print(pd.read_csv("allocation_snapshots.csv").columns.tolist())

# print("\nPEER")
# print(pd.read_csv("peer_benchmarks.csv").columns.tolist())


# import pandas as pd

# alloc = pd.read_csv("allocation_snapshots.csv")

# print(alloc.head(20))

# print("\nUnique Asset Classes:")
# print(alloc["asset_class"].dropna().unique())

# import pandas as pd

# snap = pd.read_csv("portfolio_snapshots.csv")

# print(snap["snapshot_date"].min())
# print(snap["snapshot_date"].max())

# print(snap["portfolio_id"].nunique())

# print(len(snap))

# import pandas as pd
# import numpy as np

# snap = pd.read_csv("portfolio_snapshots.csv")

# snap["snapshot_date"] = pd.to_datetime(
#     snap["snapshot_date"]
# )

# portfolio = snap["portfolio_id"].iloc[0]

# pf = snap[
#     snap["portfolio_id"] == portfolio
# ].sort_values("snapshot_date")

# returns = (
#     pf["portfolio_value"]
#     .pct_change()
#     .dropna()
# )

# annual_return = returns.mean() * 252

# volatility = returns.std() * np.sqrt(252)

# print("Annual Return:", annual_return)
# print("Volatility:", volatility)

# import pandas as pd

# goals = pd.read_csv("goals.csv")

# print(goals[[
#     "goal_name",
#     "current_amount",
#     "target_amount"
# ]].head(20))

# print("\nTarget / Current Ratio")

# ratio = (
#     goals["target_amount"]
#     /
#     goals["current_amount"]
# )

# print(ratio.describe())

# import pandas as pd

# snap = pd.read_csv("portfolio_snapshots.csv")

# latest = (
#     snap.sort_values("snapshot_date")
#         .groupby("portfolio_id")
#         .tail(1)
# )

# print(
#     (
#         latest["portfolio_value"]
#         /
#         latest["invested_value"]
#     ).describe()
# )

# import pandas as pd

# print("HOLDINGS")
# print(pd.read_csv("holdings.csv").columns.tolist())

# print()

# print("MARKET PRICES")
# print(pd.read_csv("market_prices.csv").columns.tolist())

# print()

# print("SECURITIES")
# print(pd.read_csv("securities.csv").columns.tolist())

# import pandas as pd

# prices = pd.read_csv("market_prices.csv")

# print("Unique securities:", prices["security_id"].nunique())

# print("Rows:", len(prices))

# print(
#     prices.groupby("security_id")
#     .size()
#     .describe()
# )

# import pandas as pd

# goals = pd.read_csv("goals.csv")

# print(goals["target_date"].min())
# print(goals["target_date"].max())

import pandas as pd

print(pd.read_csv("goals.csv").columns.tolist())