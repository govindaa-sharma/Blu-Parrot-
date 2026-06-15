import pandas as pd
import uuid
from datetime import datetime

# =====================================================
# LOAD DATA
# =====================================================

holdings = pd.read_csv("holdings.csv")
securities = pd.read_csv("securities.csv")
transactions = pd.read_csv("transactions.csv")

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"]
)

# =====================================================
# SECURITY INFO
# =====================================================

security_lookup = (
    securities
    .set_index("security_id")
    .to_dict("index")
)

# =====================================================
# DIVIDEND YIELDS
# =====================================================

DIVIDEND_YIELDS = {
    "RELIANCE.NS": 0.004,
    "HDFCBANK.NS": 0.01,
    "ICICIBANK.NS": 0.007,
    "TCS.NS": 0.035,
    "INFY.NS": 0.03,
    "ITC.NS": 0.04,
    "HINDUNILVR.NS": 0.015,
    "SBIN.NS": 0.02,
    "BAJFINANCE.NS": 0.003,
    "ASIANPAINT.NS": 0.01
}

# =====================================================
# DIVIDENDS
# =====================================================

dividend_rows = []

for _, row in holdings.iterrows():

    sec_id = row["security_id"]

    info = security_lookup.get(sec_id)

    if not info:
        continue

    symbol = info["symbol"]

    if symbol not in DIVIDEND_YIELDS:
        continue

    annual_yield = DIVIDEND_YIELDS[symbol]

    avg_cost = row["average_cost"]

    qty = row["quantity"]

    annual_dividend = (
        qty *
        avg_cost *
        annual_yield
    )

    quarterly = annual_dividend / 4

    for month in [3, 6, 9, 12]:

        dividend_rows.append({

            "dividend_id":
                str(uuid.uuid4()),

            "portfolio_id":
                row["portfolio_id"],

            "security_id":
                sec_id,

            "ex_date":
                f"2025-{month:02d}-01",

            "payment_date":
                f"2025-{month:02d}-15",

            "dividend_per_share":
                round(
                    quarterly / qty,
                    4
                ),

            "shares_held":
                qty,

            "total_dividend":
                round(
                    quarterly,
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

debt_symbols = [
    "INDGOVBOND10Y",
    "CORPBOND"
]

for _, row in holdings.iterrows():

    sec_id = row["security_id"]

    info = security_lookup.get(sec_id)

    if not info:
        continue

    symbol = info["symbol"]

    if symbol not in debt_symbols:
        continue

    qty = row["quantity"]

    principal = (
        qty *
        row["average_cost"]
    )

    rate = 0.07

    if symbol == "CORPBOND":
        rate = 0.085

    annual_interest = (
        principal * rate
    )

    for quarter in [3, 6, 9, 12]:

        cashflow_rows.append({

            "cashflow_id":
                str(uuid.uuid4()),

            "portfolio_id":
                row["portfolio_id"],

            "security_id":
                sec_id,

            "payment_date":
                f"2025-{quarter:02d}-15",

            "interest_rate":
                rate,

            "principal_amount":
                round(principal, 2),

            "interest_received":
                round(
                    annual_interest / 4,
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

tax_rows = []

for portfolio_id in holdings[
    "portfolio_id"
].unique():

    sells = transactions[
        (transactions["portfolio_id"] == portfolio_id)
        &
        (transactions["transaction_type"] == "SELL")
    ]

    stcg = (
        sells["quantity"]
        * sells["price"]
    ).sum() * 0.05

    ltcg = (
        sells["quantity"]
        * sells["price"]
    ).sum() * 0.10

    tax = (
        stcg * 0.20
        +
        ltcg * 0.125
    )

    tax_rows.append({

        "tax_record_id":
            str(uuid.uuid4()),

        "portfolio_id":
            portfolio_id,

        "financial_year":
            "2025-26",

        "stcg":
            round(stcg, 2),

        "ltcg":
            round(ltcg, 2),

        "tax_payable":
            round(tax, 2),

        "calculated_at":
            datetime.now()
    })

tax_records = pd.DataFrame(
    tax_rows
)

tax_records.to_csv(
    "tax_records.csv",
    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print(
    "Dividends:",
    len(dividends)
)

print(
    "Cashflows:",
    len(cashflows)
)

print(
    "Tax Records:",
    len(tax_records)
)

print(
    "Portfolios:",
    tax_records["portfolio_id"]
    .nunique()
)