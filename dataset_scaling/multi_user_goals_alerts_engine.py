import pandas as pd
import uuid
import random
from datetime import datetime

# =====================================================
# LOAD DATA
# =====================================================

snapshots = pd.read_csv(
    "portfolio_snapshots.csv"
)

analytics = pd.read_csv(
    "analytics_snapshots.csv"
)

# =====================================================
# LATEST SNAPSHOT
# =====================================================

latest = (
    snapshots
    .sort_values("snapshot_date")
    .groupby("portfolio_id")
    .tail(1)
)

# =====================================================
# GOALS
# =====================================================

goal_rows = []
projection_rows = []
alert_rows = []

for _, row in latest.iterrows():

    portfolio_id = row["portfolio_id"]

    portfolio_value = row[
        "portfolio_value"
    ]

    goals = [

        (
            "Retirement Fund",
            portfolio_value * 4,
            92
        ),

        (
            "Child Education",
            portfolio_value * 1.5,
            96
        ),

        (
            "Home Purchase",
            portfolio_value * 2,
            68
        )
    ]

    for goal_name, target, confidence in goals:

        goal_id = str(uuid.uuid4())

        goal_rows.append({

            "goal_id":
                goal_id,

            "portfolio_id":
                portfolio_id,

            "goal_name":
                goal_name,

            "target_amount":
                round(target, 2),

            "current_amount":
                round(
                    portfolio_value,
                    2
                ),

            "target_date":
                "2035-12-31",

            "priority":
                random.choice(
                    [
                        "High",
                        "Medium",
                        "Low"
                    ]
                ),

            "created_at":
                datetime.now()
        })

        projection_rows.append({

            "projection_id":
                str(uuid.uuid4()),

            "goal_id":
                goal_id,

            "projection_date":
                "2035-12-31",

            "projected_value":
                round(
                    portfolio_value
                    * random.uniform(
                        1.5,
                        4.5
                    ),
                    2
                ),

            "confidence_score":
                confidence,

            "forecast_model":
                "Monte Carlo"
        })

    # =====================================
    # ALERTS
    # =====================================

    analytics_row = analytics[
        analytics["portfolio_id"]
        == portfolio_id
    ].iloc[0]

    if analytics_row[
        "risk_score"
    ] > 75:

        alert_rows.append({

            "alert_id":
                str(uuid.uuid4()),

            "portfolio_id":
                portfolio_id,

            "alert_type":
                "Concentration Alert",

            "severity":
                "HIGH",

            "message":
                "Portfolio risk exceeds threshold.",

            "is_read":
                False,

            "created_at":
                datetime.now()
        })

    if analytics_row[
        "diversification_score"
    ] < 75:

        alert_rows.append({

            "alert_id":
                str(uuid.uuid4()),

            "portfolio_id":
                portfolio_id,

            "alert_type":
                "Rebalancing Recommended",

            "severity":
                "MEDIUM",

            "message":
                "Diversification below target.",

            "is_read":
                False,

            "created_at":
                datetime.now()
        })

    if analytics_row[
        "tax_efficiency_score"
    ] < 90:

        alert_rows.append({

            "alert_id":
                str(uuid.uuid4()),

            "portfolio_id":
                portfolio_id,

            "alert_type":
                "Tax Optimization",

            "severity":
                "MEDIUM",

            "message":
                "Tax efficiency can be improved.",

            "is_read":
                False,

            "created_at":
                datetime.now()
        })

    alert_rows.append({

        "alert_id":
            str(uuid.uuid4()),

        "portfolio_id":
            portfolio_id,

        "alert_type":
            "Drawdown Notice",

        "severity":
            "LOW",

        "message":
            "Portfolio below recent peak.",

        "is_read":
            False,

        "created_at":
            datetime.now()
    })

# =====================================================
# SAVE
# =====================================================

goals_df = pd.DataFrame(
    goal_rows
)

goals_df.to_csv(
    "goals.csv",
    index=False
)

projections_df = pd.DataFrame(
    projection_rows
)

projections_df.to_csv(
    "goal_projections.csv",
    index=False
)

alerts_df = pd.DataFrame(
    alert_rows
)

alerts_df.to_csv(
    "alerts.csv",
    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print(
    "Goals:",
    len(goals_df)
)

print(
    "Goal Projections:",
    len(projections_df)
)

print(
    "Alerts:",
    len(alerts_df)
)

print(
    "Portfolios:",
    goals_df["portfolio_id"]
    .nunique()
)