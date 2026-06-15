import pandas as pd
import numpy as np

# =====================================================
# LOAD DATA
# =====================================================

holdings = pd.read_csv("holdings.csv")
securities = pd.read_csv("securities.csv")
market_prices = pd.read_csv("market_prices.csv")
snapshots = pd.read_csv("portfolio_snapshots.csv")
dividends = pd.read_csv("dividends.csv")
cashflows = pd.read_csv("fixed_income_cashflows.csv")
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
# HOLDING VALUES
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

# =====================================================
# TOTAL PORTFOLIO VALUE
# =====================================================

portfolio_value = portfolio[
    "market_value"
].sum()

print("\n========== PORTFOLIO ==========")

print(
    f"Portfolio Value: ₹{portfolio_value:,.2f}"
)

latest_snapshot = snapshots.iloc[-1]

print(
    f"Invested Value: ₹{latest_snapshot['invested_value']:,.2f}"
)

print(
    f"Total Gain: ₹{latest_snapshot['total_gain']:,.2f}"
)

# =====================================================
# ASSET ALLOCATION
# =====================================================

allocation = (
    portfolio
    .groupby("asset_class")
    ["market_value"]
    .sum()
)

allocation_pct = (
    allocation
    / portfolio_value
    * 100
)

print("\n========== ASSET ALLOCATION ==========")

for asset, pct in allocation_pct.items():

    print(
        f"{asset}: {pct:.2f}%"
    )

# =====================================================
# GEOGRAPHIC ALLOCATION
# =====================================================

geo = (
    portfolio
    .groupby("country")
    ["market_value"]
    .sum()
)

geo_pct = (
    geo
    / portfolio_value
    * 100
)

print("\n========== GEOGRAPHY ==========")

for country, pct in geo_pct.items():

    print(
        f"{country}: {pct:.2f}%"
    )

# =====================================================
# CONCENTRATION
# =====================================================

portfolio = portfolio.sort_values(
    "market_value",
    ascending=False
)

portfolio["weight"] = (
    portfolio["market_value"]
    / portfolio_value
)

largest = (
    portfolio.iloc[0]["weight"]
    * 100
)

top3 = (
    portfolio.head(3)["weight"]
    .sum()
    * 100
)

top5 = (
    portfolio.head(5)["weight"]
    .sum()
    * 100
)

print("\n========== CONCENTRATION ==========")

print(
    f"Largest Holding: {largest:.2f}%"
)

print(
    f"Top 3 Holdings: {top3:.2f}%"
)

print(
    f"Top 5 Holdings: {top5:.2f}%"
)

# =====================================================
# INCOME
# =====================================================

annual_dividend = (
    dividends["total_dividend"]
    .sum()
)

annual_interest = (
    cashflows["interest_received"]
    .sum()
    if len(cashflows) > 0
    else 0
)

print("\n========== INCOME ==========")

print(
    f"Dividend Income: ₹{annual_dividend:,.2f}"
)

print(
    f"Interest Income: ₹{annual_interest:,.2f}"
)

print(
    f"Total Income: ₹{annual_dividend + annual_interest:,.2f}"
)

# =====================================================
# TAX
# =====================================================

print("\n========== TAX ==========")

print(
    f"Tax Payable: ₹{tax_records['tax_payable'].sum():,.2f}"
)

# =====================================================
# CAGR
# =====================================================

start_value = snapshots.iloc[0][
    "portfolio_value"
]

end_value = snapshots.iloc[-1][
    "portfolio_value"
]

years = (
    len(snapshots)
    / 365
)

if start_value > 0:

    cagr = (
        (end_value / start_value)
        ** (1 / years)
        - 1
    ) * 100

else:

    cagr = 0

print("\n========== GROWTH ==========")

print(
    f"CAGR: {cagr:.2f}%"
)

print("\nAudit Complete")