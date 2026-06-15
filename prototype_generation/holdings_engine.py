import pandas as pd
import uuid

# =====================================================
# LOAD DATA
# =====================================================

transactions = pd.read_csv("transactions.csv")

# =====================================================
# SORT BY DATE
# =====================================================

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"]
)

transactions = transactions.sort_values(
    "transaction_date"
)

# =====================================================
# HOLDINGS CALCULATION
# =====================================================

positions = {}

for _, txn in transactions.iterrows():

    key = (
        txn["portfolio_id"],
        txn["security_id"]
    )

    txn_type = txn["transaction_type"]
    qty = float(txn["quantity"])
    price = float(txn["price"])

    # -----------------------------------
    # Initialize
    # -----------------------------------

    if key not in positions:

        positions[key] = {
            "quantity": 0.0,
            "cost_basis": 0.0
        }

    pos = positions[key]

    # -----------------------------------
    # BUY
    # -----------------------------------

    if txn_type == "BUY":

        pos["cost_basis"] += qty * price
        pos["quantity"] += qty

    # -----------------------------------
    # SELL
    # -----------------------------------

    elif txn_type == "SELL":

        if pos["quantity"] <= 0:
            continue

        avg_cost = (
            pos["cost_basis"]
            / pos["quantity"]
        )

        pos["quantity"] -= qty

        if pos["quantity"] < 0:
            pos["quantity"] = 0

        pos["cost_basis"] -= (
            qty * avg_cost
        )

        if pos["cost_basis"] < 0:
            pos["cost_basis"] = 0

# =====================================================
# BUILD HOLDINGS TABLE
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

    average_cost = round(
        pos["cost_basis"]
        / quantity,
        2
    )

    holding_rows.append({
        "holding_id": str(uuid.uuid4()),
        "portfolio_id": portfolio_id,
        "security_id": security_id,
        "quantity": quantity,
        "average_cost": average_cost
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

print(
    f"Generated {len(holdings_df)} holdings"
)