import pandas as pd
import uuid

# =====================================================
# LOAD DATA
# =====================================================

transactions = pd.read_csv("transactions.csv")
market_prices = pd.read_csv("market_prices.csv")

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"]
)

market_prices["date"] = pd.to_datetime(
    market_prices["date"]
)

portfolio_id = transactions.iloc[0]["portfolio_id"]

# =====================================================
# DATE RANGE
# =====================================================

all_dates = pd.date_range(
    start="2016-01-01",
    end=pd.Timestamp.today(),
    freq="D"
)

# =====================================================
# HELPER
# =====================================================

def get_latest_price(
    security_id,
    snapshot_date
):

    subset = market_prices[
        (market_prices["security_id"] == security_id)
        &
        (market_prices["date"] <= snapshot_date)
    ]

    if len(subset) == 0:
        return None

    return float(
        subset.sort_values("date")
        .iloc[-1]["close"]
    )

# =====================================================
# SNAPSHOT GENERATION
# =====================================================

snapshot_rows = []

for current_date in all_dates:

    txn_upto_date = transactions[
        transactions["transaction_date"]
        <= current_date
    ]

    if len(txn_upto_date) == 0:
        continue

    positions = {}

    invested_value = 0

    # ----------------------------------------
    # Rebuild Holdings
    # ----------------------------------------

    for _, txn in txn_upto_date.iterrows():

        sec_id = txn["security_id"]

        qty = float(txn["quantity"])
        price = float(txn["price"])

        txn_type = txn["transaction_type"]

        invested_value += (
            qty * price
            if txn_type == "BUY"
            else 0
        )

        if sec_id not in positions:
            positions[sec_id] = 0

        if txn_type == "BUY":
            positions[sec_id] += qty

        elif txn_type == "SELL":
            positions[sec_id] -= qty

    # ----------------------------------------
    # Portfolio Value
    # ----------------------------------------

    portfolio_value = 0

    for sec_id, qty in positions.items():

        if qty <= 0:
            continue

        price = get_latest_price(
            sec_id,
            current_date
        )

        if price is None:
            continue

        portfolio_value += qty * price

    cash_value = 0

    total_gain = (
        portfolio_value
        - invested_value
    )

    snapshot_rows.append({
        "snapshot_id": str(uuid.uuid4()),
        "portfolio_id": portfolio_id,
        "snapshot_date": current_date.date(),
        "portfolio_value": round(
            portfolio_value,
            2
        ),
        "invested_value": round(
            invested_value,
            2
        ),
        "cash_value": round(
            cash_value,
            2
        ),
        "total_gain": round(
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

print(
    f"Generated {len(snapshots_df)} snapshots"
)

print(
    f"Latest Portfolio Value = "
    f"{snapshots_df.iloc[-1]['portfolio_value']:,.2f}"
)