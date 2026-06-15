import pandas as pd
import uuid
from datetime import datetime

# =====================================================
# LOAD DATA
# =====================================================

snapshots = pd.read_csv(
    "portfolio_snapshots.csv"
)

portfolios = pd.read_csv(
    "portfolios.csv"
)

portfolio_id = portfolios.iloc[0][
    "portfolio_id"
]

current_value = snapshots.iloc[-1][
    "portfolio_value"
]

# =====================================================
# GOALS
# =====================================================

today = pd.Timestamp.today()

goals_data = [

    {
        "goal_name":
            "Retirement Fund",

        "target_amount":
            20000000,

        "current_amount":
            current_value,

        "target_date":
            "2040-12-31",

        "priority":
            "HIGH"
    },

    {
        "goal_name":
            "Child Education",

        "target_amount":
            7500000,

        "current_amount":
            current_value * 0.55,

        "target_date":
            "2035-12-31",

        "priority":
            "MEDIUM"
    },

    {
        "goal_name":
            "Home Purchase",

        "target_amount":
            15000000,

        "current_amount":
            current_value * 0.45,

        "target_date":
            "2032-12-31",

        "priority":
            "HIGH"
    }
]

goal_rows = []

projection_rows = []

confidence_map = {
    "Retirement Fund": 92,
    "Child Education": 96,
    "Home Purchase": 68
}

growth_map = {
    "Retirement Fund": 1.85,
    "Child Education": 1.35,
    "Home Purchase": 1.10
}

# =====================================================
# GENERATE
# =====================================================

for goal in goals_data:

    goal_id = str(uuid.uuid4())

    goal_rows.append({

        "goal_id":
            goal_id,

        "portfolio_id":
            portfolio_id,

        "goal_name":
            goal["goal_name"],

        "target_amount":
            round(
                goal["target_amount"],
                2
            ),

        "current_amount":
            round(
                goal["current_amount"],
                2
            ),

        "target_date":
            goal["target_date"],

        "priority":
            goal["priority"],

        "created_at":
            datetime.now()
    })

    projected_value = (

        goal["current_amount"]

        *

        growth_map[
            goal["goal_name"]
        ]
    )

    projection_rows.append({

        "projection_id":
            str(uuid.uuid4()),

        "goal_id":
            goal_id,

        "projection_date":
            datetime.now(),

        "projected_value":
            round(
                projected_value,
                2
            ),

        "confidence_score":
            confidence_map[
                goal["goal_name"]
            ],

        "forecast_model":
            "Monte Carlo Simulation"
    })

# =====================================================
# SAVE
# =====================================================

goals_df = pd.DataFrame(
    goal_rows
)

projections_df = pd.DataFrame(
    projection_rows
)

goals_df.to_csv(
    "goals.csv",
    index=False
)

projections_df.to_csv(
    "goal_projections.csv",
    index=False
)

print(
    f"Goals Generated: {len(goals_df)}"
)

print(
    f"Goal Projections Generated: {len(projections_df)}"
)

print("\nGoal Confidence Scores:")

print(
    projections_df[
        [
            "confidence_score"
        ]
    ]
)