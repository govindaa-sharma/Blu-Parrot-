import pandas as pd
import uuid
from datetime import datetime

# =====================================================
# LOAD DATA
# =====================================================

analytics = pd.read_csv(
    "analytics_snapshots.csv"
)

allocations = pd.read_csv(
    "allocation_snapshots.csv"
)

holdings = pd.read_csv(
    "holdings.csv"
)

market_prices = pd.read_csv(
    "market_prices.csv"
)

securities = pd.read_csv(
    "securities.csv"
)

tax_records = pd.read_csv(
    "tax_records.csv"
)

portfolio_id = holdings.iloc[0][
    "portfolio_id"
]

# =====================================================
# LATEST VALUES
# =====================================================

market_prices["date"] = pd.to_datetime(
    market_prices["date"]
)

latest_prices = (
    market_prices
    .sort_values("date")
    .groupby("security_id")
    .tail(1)
)

portfolio = holdings.merge(
    securities,
    on="security_id"
)

portfolio = portfolio.merge(
    latest_prices[
        ["security_id", "close"]
    ],
    on="security_id"
)

portfolio["market_value"] = (
    portfolio["quantity"]
    * portfolio["close"]
)

portfolio_value = (
    portfolio["market_value"]
    .sum()
)

# =====================================================
# CONCENTRATION
# =====================================================

portfolio = portfolio.sort_values(
    "market_value",
    ascending=False
)

largest_weight = (
    portfolio.iloc[0]["market_value"]
    / portfolio_value
    * 100
)

# =====================================================
# EQUITY %
# =====================================================

equity_row = allocations[
    allocations["asset_class"]
    == "Equity"
]

equity_pct = (
    equity_row.iloc[0]
    ["allocation_percentage"]
)

# =====================================================
# ALERTS
# =====================================================

alerts = []

# ----------------------------------
# Concentration Alert
# ----------------------------------

if largest_weight > 15:

    alerts.append({

        "alert_id":
            str(uuid.uuid4()),

        "portfolio_id":
            portfolio_id,

        "alert_type":
            "Concentration Alert",

        "severity":
            "HIGH",

        "message":
            f"Largest holding represents "
            f"{largest_weight:.2f}% "
            f"of portfolio.",

        "is_read":
            False,

        "created_at":
            datetime.now()
    })

# ----------------------------------
# Rebalancing Alert
# ----------------------------------

if equity_pct > 75:

    alerts.append({

        "alert_id":
            str(uuid.uuid4()),

        "portfolio_id":
            portfolio_id,

        "alert_type":
            "Rebalancing Recommended",

        "severity":
            "MEDIUM",

        "message":
            f"Equity allocation is "
            f"{equity_pct:.2f}% "
            f"which exceeds target.",

        "is_read":
            False,

        "created_at":
            datetime.now()
    })

# ----------------------------------
# Tax Optimization
# ----------------------------------

tax_due = (
    tax_records["tax_payable"]
    .sum()
)

if tax_due > 0:

    alerts.append({

        "alert_id":
            str(uuid.uuid4()),

        "portfolio_id":
            portfolio_id,

        "alert_type":
            "Tax Optimization",

        "severity":
            "MEDIUM",

        "message":
            f"Estimated tax liability "
            f"is ₹{tax_due:,.2f}.",

        "is_read":
            False,

        "created_at":
            datetime.now()
    })

# ----------------------------------
# Drawdown Notice
# ----------------------------------

alerts.append({

    "alert_id":
        str(uuid.uuid4()),

    "portfolio_id":
        portfolio_id,

    "alert_type":
        "Drawdown Notice",

    "severity":
        "LOW",

    "message":
        "Portfolio remains below "
        "its recent peak value.",

    "is_read":
        False,

    "created_at":
        datetime.now()
})

# =====================================================
# SAVE
# =====================================================

alerts_df = pd.DataFrame(
    alerts
)

alerts_df.to_csv(
    "alerts.csv",
    index=False
)

print(
    f"Generated {len(alerts_df)} alerts"
)

print(
    alerts_df[
        [
            "alert_type",
            "severity"
        ]
    ]
)