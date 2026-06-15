import pandas as pd
import uuid

# =====================================================
# LOAD DATA
# =====================================================

holdings = pd.read_csv("holdings.csv")
transactions = pd.read_csv("transactions.csv")
securities = pd.read_csv("securities.csv")

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"]
)

symbol_lookup = dict(
    zip(
        securities["security_id"],
        securities["symbol"]
    )
)

# =====================================================
# DIVIDEND YIELDS
# =====================================================

dividend_yields = {
    "ITC.NS": 0.035,
    "HDFCBANK.NS": 0.01,
    "RELIANCE.NS": 0.005,
    "INFY.NS": 0.02,
    "TCS.NS": 0.015
}

default_dividend = 0.01

# =====================================================
# DIVIDENDS
# =====================================================

dividend_rows = []

for _, row in holdings.iterrows():

    security_id = row["security_id"]
    portfolio_id = row["portfolio_id"]

    shares = float(
        row["quantity"]
    )

    avg_cost = float(
        row["average_cost"]
    )

    symbol = symbol_lookup.get(
        security_id,
        ""
    )

    yield_rate = dividend_yields.get(
        symbol,
        default_dividend
    )

    annual_dividend = (
        shares
        * avg_cost
        * yield_rate
    )

    dividend_per_share = (
        annual_dividend
        / shares
        if shares > 0
        else 0
    )

    for month in [3, 7, 11]:

        total_dividend = (
            annual_dividend / 3
        )

        dividend_rows.append({
            "dividend_id": str(uuid.uuid4()),
            "portfolio_id": portfolio_id,
            "security_id": security_id,
            "ex_date": f"2025-{month:02d}-01",
            "payment_date": f"2025-{month:02d}-15",
            "dividend_per_share": round(
                dividend_per_share / 3,
                4
            ),
            "shares_held": round(
                shares,
                4
            ),
            "total_dividend": round(
                total_dividend,
                2
            )
        })

dividends = pd.DataFrame(
    dividend_rows
)

dividends.to_csv(
    "dividends.csv",
    index=False
)

# =====================================================
# FIXED INCOME CASHFLOWS
# =====================================================

cashflow_rows = []

bond_rates = {
    "INDGOVBOND10Y": 0.07,
    "CORPBOND": 0.085
}

for _, row in holdings.iterrows():

    security_id = row["security_id"]

    symbol = symbol_lookup.get(
        security_id,
        ""
    )

    if symbol not in bond_rates:
        continue

    principal = (
        row["quantity"]
        * row["average_cost"]
    )

    rate = bond_rates[symbol]

    quarterly_interest = (
        principal * rate / 4
    )

    for month in [3, 6, 9, 12]:

        cashflow_rows.append({
            "cashflow_id": str(uuid.uuid4()),
            "portfolio_id": row["portfolio_id"],
            "security_id": security_id,
            "payment_date": f"2025-{month:02d}-30",
            "interest_rate": rate,
            "principal_amount": round(
                principal,
                2
            ),
            "interest_received": round(
                quarterly_interest,
                2
            )
        })

cashflows = pd.DataFrame(
    cashflow_rows
)

cashflows.to_csv(
    "fixed_income_cashflows.csv",
    index=False
)

# =====================================================
# TAX RECORDS
# =====================================================

sell_txns = transactions[
    transactions["transaction_type"]
    == "SELL"
]

stcg = 0
ltcg = 0

for _, txn in sell_txns.iterrows():

    proceeds = (
        txn["quantity"]
        * txn["price"]
    )

    if proceeds < 50000:
        stcg += proceeds * 0.15
    else:
        ltcg += proceeds * 0.10

tax_payable = stcg + ltcg

portfolio_id = holdings.iloc[0][
    "portfolio_id"
]

tax_df = pd.DataFrame([
    {
        "tax_record_id": str(uuid.uuid4()),
        "portfolio_id": portfolio_id,
        "financial_year": "2025-26",
        "stcg": round(stcg, 2),
        "ltcg": round(ltcg, 2),
        "tax_payable": round(
            tax_payable,
            2
        ),
        "calculated_at": pd.Timestamp.now()
    }
])

tax_df.to_csv(
    "tax_records.csv",
    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print(
    f"Dividends Generated: {len(dividends)}"
)

print(
    f"Cashflows Generated: {len(cashflows)}"
)

print(
    f"Tax Records Generated: {len(tax_df)}"
)

print(
    f"Annual Dividend Income: ₹{dividends['total_dividend'].sum():,.2f}"
)

print(
    f"Annual Interest Income: ₹{cashflows['interest_received'].sum():,.2f}"
)

print(
    f"Estimated Tax: ₹{tax_payable:,.2f}"
)