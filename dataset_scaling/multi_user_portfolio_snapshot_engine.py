import pandas as pd
import uuid

# =====================================================
# LOAD DATA
# =====================================================

transactions = pd.read_csv(
    "transactions.csv"
)

market_prices = pd.read_csv(
    "market_prices.csv"
)

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"]
)

market_prices["date"] = pd.to_datetime(
    market_prices["date"]
)

# =====================================================
# PRICE CACHE
# =====================================================

print("Building price cache...")

price_cache = {}

for _, row in market_prices.iterrows():

    key = (
        row["security_id"],
        row["date"].date()
    )

    price_cache[key] = float(
        row["close"]
    )

print(
    f"Cached {len(price_cache):,} prices"
)

# =====================================================
# PRICE HELPER
# =====================================================

def get_latest_price(
    security_id,
    snapshot_date
):

    price = price_cache.get(
        (
            security_id,
            snapshot_date.date()
        )
    )

    if price:
        return price

    subset = market_prices[
        (
            market_prices["security_id"]
            ==
            security_id
        )
        &
        (
            market_prices["date"]
            <= snapshot_date
        )
    ]

    if len(subset) == 0:
        return None

    return float(
        subset
        .sort_values("date")
        .iloc[-1]["close"]
    )

# =====================================================
# DATE RANGE
# =====================================================

all_dates = pd.date_range(
    start="2016-01-01",
    end="2026-06-01",
    freq="D"
)

# =====================================================
# PORTFOLIOS
# =====================================================

portfolio_ids = (
    transactions["portfolio_id"]
    .unique()
)

snapshot_rows = []

# =====================================================
# PROCESS EACH PORTFOLIO
# =====================================================

for idx, portfolio_id in enumerate(
    portfolio_ids
):

    print(
        f"{idx+1}/100"
    )

    portfolio_txns = transactions[
        transactions["portfolio_id"]
        ==
        portfolio_id
    ].copy()

    portfolio_txns = portfolio_txns.sort_values(
        "transaction_date"
    )

    positions = {}

    invested_value = 0

    txn_idx = 0

    txn_list = (
        portfolio_txns
        .to_dict("records")
    )

    # -----------------------------------
    # Walk Through Time
    # -----------------------------------

    for current_date in all_dates:

        while (
            txn_idx < len(txn_list)
            and
            txn_list[txn_idx][
                "transaction_date"
            ]
            <= current_date
        ):

            txn = txn_list[txn_idx]

            sec_id = txn[
                "security_id"
            ]

            qty = float(
                txn["quantity"]
            )

            price = float(
                txn["price"]
            )

            txn_type = txn[
                "transaction_type"
            ]

            if sec_id not in positions:
                positions[sec_id] = 0

            if txn_type == "BUY":

                positions[sec_id] += qty

                invested_value += (
                    qty * price
                )

            else:

                positions[sec_id] -= qty

            txn_idx += 1

        if len(positions) == 0:
            continue

        portfolio_value = 0

        for sec_id, qty in positions.items():

            if qty <= 0:
                continue

            latest_price = (
                get_latest_price(
                    sec_id,
                    current_date
                )
            )

            if latest_price is None:
                continue

            portfolio_value += (
                qty *
                latest_price
            )

        total_gain = (
            portfolio_value
            - invested_value
        )

        snapshot_rows.append({

            "snapshot_id":
                str(uuid.uuid4()),

            "portfolio_id":
                portfolio_id,

            "snapshot_date":
                current_date.date(),

            "portfolio_value":
                round(
                    portfolio_value,
                    2
                ),

            "invested_value":
                round(
                    invested_value,
                    2
                ),

            "cash_value":
                0,

            "total_gain":
                round(
                    total_gain,
                    2
                )
        })

# =====================================================
# SAVE
# =====================================================

snapshots_df = pd.DataFrame(
    snapshot_rows
)

snapshots_df.to_csv(
    "portfolio_snapshots.csv",
    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print(
    f"\nSnapshots Generated: "
    f"{len(snapshots_df):,}"
)

print(
    f"Portfolios: "
    f"{snapshots_df['portfolio_id'].nunique()}"
)