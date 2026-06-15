import pandas as pd
import numpy as np
import uuid
import random

# =====================================================
# LOAD DATA
# =====================================================

portfolios = pd.read_csv("portfolios.csv")
securities = pd.read_csv("securities.csv")
market_prices = pd.read_csv("market_prices.csv")

market_prices["date"] = pd.to_datetime(market_prices["date"])

portfolio_id = portfolios.iloc[0]["portfolio_id"]

# =====================================================
# SECURITY BUCKETS
# =====================================================

india_symbols = [
    "RELIANCE.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
    "TCS.NS",
    "INFY.NS",
    "ITC.NS",
    "HINDUNILVR.NS",
    "SBIN.NS",
    "BAJFINANCE.NS",
    "ASIANPAINT.NS",
]

us_symbols = [
    "AAPL",
    "MSFT",
    "NVDA",
    "AMZN",
]

gold_symbols = [
    "GOLDBEES.NS"
]

debt_symbols = [
    "INDGOVBOND10Y",
    "CORPBOND"
]

symbol_to_security = dict(
    zip(securities["symbol"], securities["security_id"])
)

# =====================================================
# DATE RANGE
# =====================================================

months = pd.date_range(
    start="2016-01-01",
    end=pd.Timestamp.today(),
    freq="MS"
)

# =====================================================
# HELPERS
# =====================================================

def get_price(security_id, target_date):

    subset = market_prices[
        market_prices["security_id"] == security_id
    ]

    subset = subset[
        subset["date"] <= target_date
    ]

    if len(subset) == 0:
        return None

    return float(
        subset.sort_values("date")
        .iloc[-1]["close"]
    )

# =====================================================
# GENERATION
# =====================================================

transactions = []

sip_amount = 15000

owned_positions = []

for dt in months:

    # ---------------------------------
    # Increase SIP every January
    # ---------------------------------

    if dt.month == 1 and dt.year > 2016:
        sip_amount *= 1.10

    # ---------------------------------
    # Allocation
    # ---------------------------------

    india_amt = sip_amount * 0.55
    us_amt = sip_amount * 0.05
    gold_amt = sip_amount * 0.10
    debt_amt = sip_amount * 0.30

    allocations = [
        ("INDIA", india_amt),
        ("US", us_amt),
        ("GOLD", gold_amt),
        ("DEBT", debt_amt)
    ]

    for bucket, amount in allocations:

        if bucket == "INDIA":
            symbol = random.choice(india_symbols)

        elif bucket == "US":
            symbol = random.choice(us_symbols)

        elif bucket == "GOLD":
            symbol = random.choice(gold_symbols)

        else:
            symbol = random.choice(debt_symbols)

        if symbol not in symbol_to_security:
            continue

        security_id = symbol_to_security[symbol]

        price = get_price(
            security_id,
            dt
        )

        if price is None or price <= 0:
            continue

        qty = round(amount / price, 4)

        transactions.append({
            "transaction_id": str(uuid.uuid4()),
            "portfolio_id": portfolio_id,
            "security_id": security_id,
            "transaction_type": "BUY",
            "quantity": qty,
            "price": round(price, 2),
            "fees": round(amount * 0.001, 2),
            "tax": 0,
            "transaction_date": dt.date()
        })

        owned_positions.append(
            (security_id, qty)
        )

    # ---------------------------------
    # Annual Bonus
    # ---------------------------------

    if dt.month == 6:

        bonus = random.randint(
            50000,
            250000
        )

        symbol = random.choice(india_symbols)

        security_id = symbol_to_security[symbol]

        price = get_price(
            security_id,
            dt
        )

        if price:

            qty = round(
                bonus / price,
                4
            )

            transactions.append({
                "transaction_id": str(uuid.uuid4()),
                "portfolio_id": portfolio_id,
                "security_id": security_id,
                "transaction_type": "BUY",
                "quantity": qty,
                "price": round(price, 2),
                "fees": round(bonus * 0.001, 2),
                "tax": 0,
                "transaction_date": dt.date()
            })

    # ---------------------------------
    # COVID Dip Buying
    # ---------------------------------

    if (
        dt.year == 2020
        and dt.month in [3, 4]
    ):

        covid_amount = random.randint(
            100000,
            300000
        )

        symbol = random.choice(
            india_symbols
        )

        security_id = symbol_to_security[symbol]

        price = get_price(
            security_id,
            dt
        )

        if price:

            qty = round(
                covid_amount / price,
                4
            )

            transactions.append({
                "transaction_id": str(uuid.uuid4()),
                "portfolio_id": portfolio_id,
                "security_id": security_id,
                "transaction_type": "BUY",
                "quantity": qty,
                "price": round(price, 2),
                "fees": round(covid_amount * 0.001, 2),
                "tax": 0,
                "transaction_date": dt.date()
            })

    # ---------------------------------
    # Occasional SELL
    # ---------------------------------

    if (
        len(owned_positions) > 20
        and random.random() < 0.08
    ):

        sec_id, owned_qty = random.choice(
            owned_positions
        )

        sell_qty = round(
            owned_qty * 0.25,
            4
        )

        price = get_price(
            sec_id,
            dt
        )

        if (
            price
            and sell_qty > 0
        ):

            transactions.append({
                "transaction_id": str(uuid.uuid4()),
                "portfolio_id": portfolio_id,
                "security_id": sec_id,
                "transaction_type": "SELL",
                "quantity": sell_qty,
                "price": round(price, 2),
                "fees": round(
                    sell_qty * price * 0.001,
                    2
                ),
                "tax": round(
                    sell_qty * price * 0.01,
                    2
                ),
                "transaction_date": dt.date()
            })

# =====================================================
# SAVE
# =====================================================

transactions_df = pd.DataFrame(
    transactions
)

transactions_df.to_csv(
    "transactions.csv",
    index=False
)

print(
    f"Generated {len(transactions_df)} transactions"
)