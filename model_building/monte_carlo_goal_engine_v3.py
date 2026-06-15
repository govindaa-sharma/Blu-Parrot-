import pandas as pd
import numpy as np
from tqdm import tqdm

# =====================================================
# CONFIG
# =====================================================

N_SIMULATIONS = 10000      # use 10000 after validation
CURRENT_YEAR = 2026

# =====================================================
# LOAD DATA
# =====================================================

print("Loading files...")

goals = pd.read_csv("goals.csv")
holdings = pd.read_csv("holdings.csv")
prices = pd.read_csv("market_prices.csv")

prices["date"] = pd.to_datetime(prices["date"])
goals["target_date"] = pd.to_datetime(goals["target_date"])

# =====================================================
# BUILD RETURN MATRIX
# =====================================================

print("Building return matrix...")

price_matrix = prices.pivot(
    index="date",
    columns="security_id",
    values="close"
)

returns = (
    price_matrix
    .pct_change()
    .dropna()
)

# =====================================================
# ASSET STATISTICS
# =====================================================

mu_assets = returns.mean() * 252
cov_assets = returns.cov() * 252

# =====================================================
# LATEST PRICES
# =====================================================

latest_prices = (
    prices.sort_values("date")
    .groupby("security_id")
    .tail(1)
    .set_index("security_id")["close"]
)

# =====================================================
# FORECASTS
# =====================================================

forecast_rows = []

portfolio_ids = goals["portfolio_id"].unique()

print("Running Monte Carlo...")

for portfolio_id in tqdm(portfolio_ids):

    # -----------------------------------------
    # Holdings
    # -----------------------------------------

    pf_holdings = holdings[
        holdings["portfolio_id"] == portfolio_id
    ].copy()

    if len(pf_holdings) == 0:
        continue

    # -----------------------------------------
    # Market values
    # -----------------------------------------

    pf_holdings["latest_price"] = (
        pf_holdings["security_id"]
        .map(latest_prices)
    )

    pf_holdings = pf_holdings.dropna(
        subset=["latest_price"]
    )

    if len(pf_holdings) == 0:
        continue

    pf_holdings["market_value"] = (
        pf_holdings["quantity"]
        * pf_holdings["latest_price"]
    )

    total_value = (
        pf_holdings["market_value"]
        .sum()
    )

    if total_value <= 0:
        continue

    pf_holdings["weight"] = (
        pf_holdings["market_value"]
        / total_value
    )

    # -----------------------------------------
    # Common securities
    # -----------------------------------------

    common_assets = [
        s for s in pf_holdings["security_id"]
        if s in mu_assets.index
    ]

    if len(common_assets) == 0:
        continue

    weights = (
        pf_holdings
        .set_index("security_id")
        .loc[common_assets, "weight"]
        .values
    )

    asset_mu = (
        mu_assets
        .loc[common_assets]
        .values
    )

    asset_cov = (
        cov_assets
        .loc[common_assets, common_assets]
        .values
    )

    # -----------------------------------------
    # Portfolio statistics
    # -----------------------------------------

    portfolio_mu = np.dot(
        weights,
        asset_mu
    )

    portfolio_sigma = np.sqrt(
        weights.T
        @ asset_cov
        @ weights
    )

    # -----------------------------------------
    # Goals
    # -----------------------------------------

    portfolio_goals = goals[
        goals["portfolio_id"] == portfolio_id
    ]

    for _, goal in portfolio_goals.iterrows():

        current_value = float(
            goal["current_amount"]
        )

        target_amount = float(
            goal["target_amount"]
        )

        years_remaining = max(
            goal["target_date"].year
            - CURRENT_YEAR,
            1
        )

        future_values = []

        # =====================================
        # MONTE CARLO
        # =====================================

        for _ in range(N_SIMULATIONS):

            value = current_value

            for _ in range(years_remaining):

                annual_return = np.random.normal(
                    portfolio_mu,
                    portfolio_sigma
                )

                value *= (
                    1 + annual_return
                )

            future_values.append(value)

        future_values = np.array(
            future_values
        )

        success_probability = (
            future_values >= target_amount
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

            "portfolio_mu":
                round(
                    portfolio_mu,
                    4
                ),

            "portfolio_sigma":
                round(
                    portfolio_sigma,
                    4
                ),

            "success_probability":
                round(
                    success_probability * 100,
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
    "goal_forecasts_v3.csv",
    index=False
)

print()
print("Forecasts Generated:",
      len(forecast_df))

print()

print(
    forecast_df[
        [
            "goal_name",
            "success_probability"
        ]
    ].head(20)
)

print()

print(
    forecast_df[
        "success_probability"
    ].describe()
)