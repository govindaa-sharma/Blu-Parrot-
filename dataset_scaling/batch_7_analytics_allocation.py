import pandas as pd
import numpy as np
import uuid
from datetime import datetime

# =====================================================
# LOAD DATA
# =====================================================

holdings = pd.read_csv("holdings.csv")
securities = pd.read_csv("securities.csv")
market_prices = pd.read_csv("market_prices.csv")
snapshots = pd.read_csv("portfolio_snapshots.csv")
tax_records = pd.read_csv("tax_records.csv")

market_prices["date"] = pd.to_datetime(
    market_prices["date"]
)

# =====================================================
# LATEST PRICES
# =====================================================

latest_prices = (
    market_prices
    .sort_values("date")
    .groupby("security_id")
    .tail(1)
)

latest_prices = latest_prices[
    ["security_id", "close"]
]

# =====================================================
# MERGE PORTFOLIO
# =====================================================

portfolio = holdings.merge(
    securities,
    on="security_id"
)

portfolio = portfolio.merge(
    latest_prices,
    on="security_id"
)

portfolio["market_value"] = (
    portfolio["quantity"]
    * portfolio["close"]
)

portfolio_value = portfolio[
    "market_value"
].sum()

portfolio_id = holdings.iloc[0][
    "portfolio_id"
]

today = pd.Timestamp.today().date()

# =====================================================
# ALLOCATION SNAPSHOTS
# =====================================================

allocation_rows = []

# -----------------------------
# Asset Class Allocation
# -----------------------------

asset_alloc = (
    portfolio.groupby("asset_class")
    ["market_value"]
    .sum()
)

for asset, value in asset_alloc.items():

    allocation_rows.append({
        "allocation_id": str(uuid.uuid4()),
        "portfolio_id": portfolio_id,
        "allocation_date": today,
        "asset_class": asset,
        "sector": None,
        "country": None,
        "allocation_percentage":
            round(
                value / portfolio_value * 100,
                2
            )
    })

# -----------------------------
# Sector Allocation
# -----------------------------

sector_alloc = (
    portfolio.groupby("sector")
    ["market_value"]
    .sum()
)

for sector, value in sector_alloc.items():

    allocation_rows.append({
        "allocation_id": str(uuid.uuid4()),
        "portfolio_id": portfolio_id,
        "allocation_date": today,
        "asset_class": None,
        "sector": sector,
        "country": None,
        "allocation_percentage":
            round(
                value / portfolio_value * 100,
                2
            )
    })

# -----------------------------
# Country Allocation
# -----------------------------

country_alloc = (
    portfolio.groupby("country")
    ["market_value"]
    .sum()
)

for country, value in country_alloc.items():

    allocation_rows.append({
        "allocation_id": str(uuid.uuid4()),
        "portfolio_id": portfolio_id,
        "allocation_date": today,
        "asset_class": None,
        "sector": None,
        "country": country,
        "allocation_percentage":
            round(
                value / portfolio_value * 100,
                2
            )
    })

allocation_df = pd.DataFrame(
    allocation_rows
)

allocation_df.to_csv(
    "allocation_snapshots.csv",
    index=False
)

# =====================================================
# ANALYTICS SNAPSHOT
# =====================================================

# -----------------------------
# Diversification Score
# -----------------------------

num_holdings = len(portfolio)

num_sectors = portfolio[
    "sector"
].nunique()

num_countries = portfolio[
    "country"
].nunique()

diversification_score = min(
    100,
    int(
        num_holdings * 3
        + num_sectors * 5
        + num_countries * 10
    )
)

# -----------------------------
# Risk Score
# -----------------------------

portfolio = portfolio.sort_values(
    "market_value",
    ascending=False
)

largest_weight = (
    portfolio.iloc[0]["market_value"]
    / portfolio_value
)

top3_weight = (
    portfolio.head(3)["market_value"]
    .sum()
    / portfolio_value
)

risk_score = int(
    100
    - (
        largest_weight * 40
        + top3_weight * 60
    )
)

risk_score = max(
    40,
    min(
        100,
        risk_score
    )
)

# -----------------------------
# Tax Efficiency Score
# -----------------------------

latest_snapshot = snapshots.iloc[-1]

total_gain = latest_snapshot[
    "total_gain"
]

tax_paid = tax_records[
    "tax_payable"
].sum()

if total_gain > 0:

    tax_efficiency_score = int(
        (
            1
            - tax_paid / total_gain
        ) * 100
    )

else:

    tax_efficiency_score = 80

tax_efficiency_score = min(
    tax_efficiency_score,
    100
)

# -----------------------------
# Goal Score
# -----------------------------

if portfolio_value >= 10000000:

    goal_score = 92

elif portfolio_value >= 7500000:

    goal_score = 85

elif portfolio_value >= 5000000:

    goal_score = 75

else:

    goal_score = 60

# -----------------------------
# Health Score
# -----------------------------

health_score = int(

    diversification_score * 0.30 +

    risk_score * 0.25 +

    goal_score * 0.25 +

    tax_efficiency_score * 0.20
)

analytics_df = pd.DataFrame([
    {
        "analytics_snapshot_id":
            str(uuid.uuid4()),

        "portfolio_id":
            portfolio_id,

        "health_score":
            health_score,

        "risk_score":
            risk_score,

        "diversification_score":
            diversification_score,

        "goal_score":
            goal_score,

        "tax_efficiency_score":
            tax_efficiency_score,

        "generated_at":
            datetime.now()
    }
])

analytics_df.to_csv(
    "analytics_snapshots.csv",
    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print("\n========== ANALYTICS ==========")

print(
    f"Health Score: {health_score}"
)

print(
    f"Risk Score: {risk_score}"
)

print(
    f"Diversification Score: {diversification_score}"
)

print(
    f"Goal Score: {goal_score}"
)

print(
    f"Tax Efficiency Score: {tax_efficiency_score}"
)

print(
    f"\nAllocation Records: {len(allocation_df)}"
)

print(
    f"Analytics Records: {len(analytics_df)}"
)