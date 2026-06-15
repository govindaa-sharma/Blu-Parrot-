import pandas as pd
import numpy as np
from tqdm import tqdm

# =====================================================
# LOAD DATA
# =====================================================

goals = pd.read_csv(
    "goals.csv"
)

snapshots = pd.read_csv(
    "portfolio_snapshots.csv"
)

snapshots["snapshot_date"] = pd.to_datetime(
    snapshots["snapshot_date"]
)

goals["target_date"] = pd.to_datetime(
    goals["target_date"]
)

# =====================================================
# CONFIG
# =====================================================

N_SIMULATIONS = 10000

TRADING_DAYS = 252

# =====================================================
# BUILD RETURN CACHE
# =====================================================

print("Building return cache...")

return_cache = {}

for portfolio_id in snapshots[
    "portfolio_id"
].unique():

    pf = snapshots[
        snapshots["portfolio_id"]
        ==
        portfolio_id
    ].copy()

    pf = pf.sort_values(
        "snapshot_date"
    )

    returns = (
        pf["portfolio_value"]
        .pct_change()
        .dropna()
        .values
    )

    return_cache[
        portfolio_id
    ] = returns

print(
    f"Cached returns for "
    f"{len(return_cache)} portfolios"
)

# =====================================================
# MONTE CARLO
# =====================================================

forecast_rows = []

for _, goal in tqdm(
    goals.iterrows(),
    total=len(goals)
):

    portfolio_id = goal[
        "portfolio_id"
    ]

    current_value = float(
        goal["current_amount"]
    )

    target_amount = float(
        goal["target_amount"]
    )

    target_date = goal[
        "target_date"
    ]

    years_remaining = max(
        (
            target_date.year
            - 2026
        ),
        1
    )

    returns = return_cache.get(
        portfolio_id
    )

    if returns is None:
        continue

    if len(returns) < 100:
        continue

    future_values = []

    # =====================================
    # SIMULATIONS
    # =====================================

    for _ in range(
        N_SIMULATIONS
    ):

        value = current_value

        sampled_returns = np.random.choice(

            returns,

            size=years_remaining
            * TRADING_DAYS,

            replace=True
        )

        for r in sampled_returns:

            value *= (
                1 + r
            )

        future_values.append(
            value
        )

    future_values = np.array(
        future_values
    )

    success_probability = (

        future_values
        >= target_amount

    ).mean()

    forecast_rows.append({

        "goal_id":
            goal["goal_id"],

        "portfolio_id":
            portfolio_id,

        "goal_name":
            goal["goal_name"],

        "current_value":
            current_value,

        "target_amount":
            target_amount,

        "years_remaining":
            years_remaining,

        "success_probability":
            round(
                success_probability
                * 100,
                2
            ),

        "median_future_value":
            round(
                np.median(
                    future_values
                ),
                2
            ),

        "p10_future_value":
            round(
                np.percentile(
                    future_values,
                    10
                ),
                2
            ),

        "p90_future_value":
            round(
                np.percentile(
                    future_values,
                    90
                ),
                2
            )
    })

# =====================================================
# SAVE
# =====================================================

forecast_df = pd.DataFrame(
    forecast_rows
)

forecast_df.to_csv(

    "goal_forecasts.csv",

    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print()
print(
    "Goal Forecasts:",
    len(forecast_df)
)

print()

print(
    forecast_df[
        [
            "goal_name",
            "success_probability"
        ]
    ]
    .head(10)
)