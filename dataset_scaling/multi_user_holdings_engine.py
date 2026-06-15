import pandas as pd
import uuid

# =====================================================
# LOAD DATA
# =====================================================

transactions = pd.read_csv(
    "transactions.csv"
)

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"]
)

transactions = transactions.sort_values(
    [
        "portfolio_id",
        "transaction_date"
    ]
)

# =====================================================
# BUILD POSITIONS
# =====================================================

positions = {}

for _, txn in transactions.iterrows():

    portfolio_id = txn["portfolio_id"]
    security_id = txn["security_id"]

    key = (
        portfolio_id,
        security_id
    )

    txn_type = txn["transaction_type"]

    qty = float(txn["quantity"])
    price = float(txn["price"])

    if key not in positions:

        positions[key] = {
            "quantity": 0.0,
            "cost_basis": 0.0
        }

    pos = positions[key]

    # =====================================
    # BUY
    # =====================================

    if txn_type == "BUY":

        pos["quantity"] += qty

        pos["cost_basis"] += (
            qty * price
        )

    # =====================================
    # SELL
    # =====================================

    elif txn_type == "SELL":

        if pos["quantity"] <= 0:
            continue

        avg_cost = (
            pos["cost_basis"]
            / pos["quantity"]
        )

        sell_qty = min(
            qty,
            pos["quantity"]
        )

        pos["quantity"] -= sell_qty

        pos["cost_basis"] -= (
            sell_qty * avg_cost
        )

        if pos["quantity"] < 0:
            pos["quantity"] = 0

        if pos["cost_basis"] < 0:
            pos["cost_basis"] = 0

# =====================================================
# BUILD HOLDINGS
# =====================================================

holding_rows = []

for (
    portfolio_id,
    security_id
), pos in positions.items():

    quantity = round(
        pos["quantity"],
        4
    )

    if quantity <= 0:
        continue

    avg_cost = round(
        pos["cost_basis"]
        / quantity,
        2
    )

    holding_rows.append({

        "holding_id":
            str(uuid.uuid4()),

        "portfolio_id":
            portfolio_id,

        "security_id":
            security_id,

        "quantity":
            quantity,

        "average_cost":
            avg_cost
    })

# =====================================================
# SAVE
# =====================================================

holdings_df = pd.DataFrame(
    holding_rows
)

holdings_df.to_csv(
    "holdings.csv",
    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print(
    f"Holdings Generated: "
    f"{len(holdings_df):,}"
)

print(
    f"Unique Portfolios: "
    f"{holdings_df['portfolio_id'].nunique()}"
)