import pandas as pd
import uuid
import random
from datetime import datetime

# =====================================================
# LOAD DATA
# =====================================================

holdings = pd.read_csv("holdings.csv")
securities = pd.read_csv("securities.csv")
market_prices = pd.read_csv("market_prices.csv")
portfolio_snapshots = pd.read_csv("portfolio_snapshots.csv")
tax_records = pd.read_csv("tax_records.csv")

# =====================================================
# LATEST PRICES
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

latest_prices = latest_prices[
    ["security_id", "close"]
]

# =====================================================
# PORTFOLIO MARKET VALUES
# =====================================================

portfolio_data = holdings.merge(
    securities,
    on="security_id"
)

portfolio_data = portfolio_data.merge(
    latest_prices,
    on="security_id"
)

portfolio_data["market_value"] = (
    portfolio_data["quantity"]
    *
    portfolio_data["close"]
)

# =====================================================
# ALLOCATION SNAPSHOTS
# =====================================================

allocation_rows = []

for portfolio_id in portfolio_data[
    "portfolio_id"
].unique():

    pf = portfolio_data[
        portfolio_data["portfolio_id"]
        == portfolio_id
    ]

    total_value = pf[
        "market_value"
    ].sum()

    # Asset Allocation
    asset_alloc = (
        pf.groupby("asset_class")
        ["market_value"]
        .sum()
    )

    for asset_class, value in asset_alloc.items():

        allocation_rows.append({

            "allocation_id":
                str(uuid.uuid4()),

            "portfolio_id":
                portfolio_id,

            "allocation_date":
                datetime.now().date(),

            "asset_class":
                asset_class,

            "sector":
                None,

            "country":
                None,

            "allocation_percentage":
                round(
                    value
                    / total_value
                    * 100,
                    2
                )
        })

    # Sector Allocation
    sector_alloc = (
        pf.groupby("sector")
        ["market_value"]
        .sum()
    )

    for sector, value in sector_alloc.items():

        allocation_rows.append({

            "allocation_id":
                str(uuid.uuid4()),

            "portfolio_id":
                portfolio_id,

            "allocation_date":
                datetime.now().date(),

            "asset_class":
                None,

            "sector":
                sector,

            "country":
                None,

            "allocation_percentage":
                round(
                    value
                    / total_value
                    * 100,
                    2
                )
        })

    # Country Allocation
    country_alloc = (
        pf.groupby("country")
        ["market_value"]
        .sum()
    )

    for country, value in country_alloc.items():

        allocation_rows.append({

            "allocation_id":
                str(uuid.uuid4()),

            "portfolio_id":
                portfolio_id,

            "allocation_date":
                datetime.now().date(),

            "asset_class":
                None,

            "sector":
                None,

            "country":
                country,

            "allocation_percentage":
                round(
                    value
                    / total_value
                    * 100,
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
# ANALYTICS SNAPSHOTS
# =====================================================

analytics_rows = []

latest_snapshots = (
    portfolio_snapshots
    .sort_values("snapshot_date")
    .groupby("portfolio_id")
    .tail(1)
)

for _, row in latest_snapshots.iterrows():

    portfolio_id = row[
        "portfolio_id"
    ]

    tax_record = tax_records[
        tax_records["portfolio_id"]
        == portfolio_id
    ]

    tax_payable = 0

    if len(tax_record):

        tax_payable = (
            tax_record.iloc[0]
            ["tax_payable"]
        )

    health_score = random.randint(
        70,
        95
    )

    risk_score = random.randint(
        40,
        85
    )

    diversification_score = random.randint(
        60,
        100
    )

    goal_score = random.randint(
        65,
        98
    )

    tax_efficiency_score = max(
        50,
        min(
            100,
            int(
                100
                - (
                    tax_payable
                    / max(
                        row["portfolio_value"],
                        1
                    )
                    * 1000
                )
            )
        )
    )

    analytics_rows.append({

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
    })

analytics_df = pd.DataFrame(
    analytics_rows
)

analytics_df.to_csv(
    "analytics_snapshots.csv",
    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print(
    "Allocation Records:",
    len(allocation_df)
)

print(
    "Analytics Records:",
    len(analytics_df)
)

print(
    "Portfolios:",
    analytics_df["portfolio_id"]
    .nunique()
)