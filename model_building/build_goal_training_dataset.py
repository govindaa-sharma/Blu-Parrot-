import pandas as pd
import numpy as np
import random

# ==========================================
# LOAD SNAPSHOTS
# ==========================================

snapshots = pd.read_csv(
    "portfolio_snapshots.csv"
)

snapshots["snapshot_date"] = pd.to_datetime(
    snapshots["snapshot_date"]
)

snapshots = snapshots.sort_values(
    [
        "portfolio_id",
        "snapshot_date"
    ]
)

# ==========================================
# BUILD TRAINING ROWS
# ==========================================

training_rows = []

portfolio_ids = snapshots[
    "portfolio_id"
].unique()

for idx, portfolio_id in enumerate(
    portfolio_ids
):

    print(
        f"{idx+1}/{len(portfolio_ids)}"
    )

    pf = snapshots[
        snapshots["portfolio_id"]
        ==
        portfolio_id
    ].copy()

    pf = pf.sort_values(
        "snapshot_date"
    )

    # use monthly intervals
    monthly_points = pf.iloc[::30]

    for _, row in monthly_points.iterrows():

        start_date = row[
            "snapshot_date"
        ]

        current_value = row[
            "portfolio_value"
        ]

        if current_value <= 0:
            continue

        years_remaining = random.choice(
            [3, 5, 7, 10]
        )

        target_multiple = random.uniform(
            1.2,
            4.0
        )

        target_amount = (
            current_value
            * target_multiple
        )

        future_date = (
            start_date
            +
            pd.DateOffset(
                years=years_remaining
            )
        )

        future_rows = pf[
            pf["snapshot_date"]
            >= future_date
        ]

        if len(future_rows) == 0:
            continue

        future_value = (
            future_rows
            .iloc[0]
            ["portfolio_value"]
        )

        goal_achieved = int(
            future_value
            >= target_amount
        )

        # =====================
        # Historical Return
        # =====================

        lookback = pf[
            (
                pf["snapshot_date"]
                <
                start_date
            )
        ].tail(252)

        if len(lookback) < 100:
            continue

        returns = (
            lookback[
                "portfolio_value"
            ]
            .pct_change()
            .dropna()
        )

        annual_return = (
            returns.mean()
            * 252
        )

        volatility = (
            returns.std()
            * np.sqrt(252)
        )

        training_rows.append({

            "portfolio_id":
                portfolio_id,

            "current_value":
                current_value,

            "target_amount":
                target_amount,

            "target_multiple":
                target_multiple,

            "years_remaining":
                years_remaining,

            "annual_return":
                annual_return,

            "volatility":
                volatility,

            "future_value":
                future_value,

            "goal_achieved":
                goal_achieved
        })

# ==========================================
# SAVE
# ==========================================

goal_training = pd.DataFrame(
    training_rows
)

goal_training.to_csv(
    "goal_training_dataset.csv",
    index=False
)

print()
print(
    "Rows:",
    len(goal_training)
)

print(
    goal_training[
        "goal_achieved"
    ].value_counts()
)