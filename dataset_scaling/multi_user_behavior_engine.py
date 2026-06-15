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

market_prices["date"] = pd.to_datetime(
    market_prices["date"]
)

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
    "AMZN"
]

gold_symbols = [
    "GOLDBEES.NS"
]

debt_symbols = [
    "INDGOVBOND10Y",
    "CORPBOND"
]

# =====================================================
# SECURITY LOOKUP
# =====================================================

symbol_to_security = dict(
    zip(
        securities["symbol"],
        securities["security_id"]
    )
)

# =====================================================
# PRICE CACHE
# =====================================================

market_prices["date_only"] = (
    market_prices["date"].dt.date
)

price_cache = {}

for _, row in market_prices.iterrows():

    key = (
        row["security_id"],
        row["date_only"]
    )

    price_cache[key] = float(
        row["close"]
    )

# =====================================================
# PRICE HELPER
# =====================================================

def get_price(
    security_id,
    target_date
):

    target_date = target_date.date()

    price = price_cache.get(
        (
            security_id,
            target_date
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
            <=
            pd.Timestamp(target_date)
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
# PERSONAS
# =====================================================

PERSONA_CONFIG = {

    "Conservative": {
        "sip_min": 8000,
        "sip_max": 20000,
        "india": 0.30,
        "us": 0.05,
        "gold": 0.15,
        "debt": 0.50,
        "sell_prob": 0.03
    },

    "Balanced": {
        "sip_min": 15000,
        "sip_max": 40000,
        "india": 0.50,
        "us": 0.10,
        "gold": 0.10,
        "debt": 0.30,
        "sell_prob": 0.05
    },

    "Growth": {
        "sip_min": 25000,
        "sip_max": 60000,
        "india": 0.60,
        "us": 0.15,
        "gold": 0.10,
        "debt": 0.15,
        "sell_prob": 0.08
    },

    "Aggressive": {
        "sip_min": 40000,
        "sip_max": 100000,
        "india": 0.65,
        "us": 0.25,
        "gold": 0.05,
        "debt": 0.05,
        "sell_prob": 0.12
    },

    "Wealth Builder": {
        "sip_min": 75000,
        "sip_max": 200000,
        "india": 0.60,
        "us": 0.20,
        "gold": 0.10,
        "debt": 0.10,
        "sell_prob": 0.10
    }
}

# =====================================================
# DATE RANGE
# =====================================================

months = pd.date_range(
    start="2016-01-01",
    end="2026-06-01",
    freq="MS"
)

# =====================================================
# GENERATION
# =====================================================

transactions = []

for idx, portfolio in portfolios.iterrows():

    portfolio_id = portfolio["portfolio_id"]

    portfolio_name = portfolio[
        "portfolio_name"
    ]

    if "Conservative" in portfolio_name:
        persona = "Conservative"

    elif "Balanced" in portfolio_name:
        persona = "Balanced"

    elif "Growth" in portfolio_name:
        persona = "Growth"

    elif "Aggressive" in portfolio_name:
        persona = "Aggressive"

    else:
        persona = "Wealth Builder"

    cfg = PERSONA_CONFIG[
        persona
    ]

    sip_amount = random.randint(
        cfg["sip_min"],
        cfg["sip_max"]
    )

    positions = {}

    print(
        f"{idx+1}/100 "
        f"{persona}"
    )

    for dt in months:

        # ==================================
        # Step-up SIP
        # ==================================

        if (
            dt.month == 1
            and dt.year > 2016
        ):
            sip_amount *= 1.08

        india_amt = (
            sip_amount *
            cfg["india"]
        )

        us_amt = (
            sip_amount *
            cfg["us"]
        )

        gold_amt = (
            sip_amount *
            cfg["gold"]
        )

        debt_amt = (
            sip_amount *
            cfg["debt"]
        )

        allocations = [

            (
                random.choice(
                    india_symbols
                ),
                india_amt
            ),

            (
                random.choice(
                    us_symbols
                ),
                us_amt
            ),

            (
                random.choice(
                    gold_symbols
                ),
                gold_amt
            ),

            (
                random.choice(
                    debt_symbols
                ),
                debt_amt
            )
        ]

        # ==================================
        # SIP BUYS
        # ==================================

        for symbol, amount in allocations:

            security_id = (
                symbol_to_security[
                    symbol
                ]
            )

            price = get_price(
                security_id,
                dt
            )

            if (
                price is None
                or price <= 0
            ):
                continue

            qty = round(
                amount / price,
                4
            )

            transactions.append({

                "transaction_id":
                    str(uuid.uuid4()),

                "portfolio_id":
                    portfolio_id,

                "security_id":
                    security_id,

                "transaction_type":
                    "BUY",

                "quantity":
                    qty,

                "price":
                    round(price, 2),

                "fees":
                    round(
                        amount * 0.001,
                        2
                    ),

                "tax":
                    0,

                "transaction_date":
                    dt.date()
            })

            positions[
                security_id
            ] = (
                positions.get(
                    security_id,
                    0
                )
                + qty
            )

        # ==================================
        # ANNUAL BONUS
        # ==================================

        if (
            dt.month == 6
            and persona in [
                "Growth",
                "Aggressive",
                "Wealth Builder"
            ]
        ):

            bonus = random.randint(
                50000,
                500000
            )

            symbol = random.choice(
                india_symbols
            )

            security_id = (
                symbol_to_security[
                    symbol
                ]
            )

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

                    "transaction_id":
                        str(uuid.uuid4()),

                    "portfolio_id":
                        portfolio_id,

                    "security_id":
                        security_id,

                    "transaction_type":
                        "BUY",

                    "quantity":
                        qty,

                    "price":
                        round(price, 2),

                    "fees":
                        round(
                            bonus * 0.001,
                            2
                        ),

                    "tax":
                        0,

                    "transaction_date":
                        dt.date()
                })

                positions[
                    security_id
                ] = (
                    positions.get(
                        security_id,
                        0
                    )
                    + qty
                )

        # ==================================
        # COVID DIP BUY
        # ==================================

        if (
            dt.year == 2020
            and dt.month in [3, 4]
        ):

            dip = random.randint(
                100000,
                300000
            )

            symbol = random.choice(
                india_symbols
            )

            security_id = (
                symbol_to_security[
                    symbol
                ]
            )

            price = get_price(
                security_id,
                dt
            )

            if price:

                qty = round(
                    dip / price,
                    4
                )

                transactions.append({

                    "transaction_id":
                        str(uuid.uuid4()),

                    "portfolio_id":
                        portfolio_id,

                    "security_id":
                        security_id,

                    "transaction_type":
                        "BUY",

                    "quantity":
                        qty,

                    "price":
                        round(price, 2),

                    "fees":
                        round(
                            dip * 0.001,
                            2
                        ),

                    "tax":
                        0,

                    "transaction_date":
                        dt.date()
                })

                positions[
                    security_id
                ] = (
                    positions.get(
                        security_id,
                        0
                    )
                    + qty
                )

        # ==================================
        # OCCASIONAL SELL
        # ==================================

        if (
            len(positions) > 5
            and
            random.random()
            <
            cfg["sell_prob"]
        ):

            sec_id = random.choice(
                list(
                    positions.keys()
                )
            )

            owned_qty = positions[
                sec_id
            ]

            if owned_qty > 1:

                sell_qty = round(
                    owned_qty *
                    random.uniform(
                        0.10,
                        0.30
                    ),
                    4
                )

                price = get_price(
                    sec_id,
                    dt
                )

                if price:

                    transactions.append({

                        "transaction_id":
                            str(uuid.uuid4()),

                        "portfolio_id":
                            portfolio_id,

                        "security_id":
                            sec_id,

                        "transaction_type":
                            "SELL",

                        "quantity":
                            sell_qty,

                        "price":
                            round(price, 2),

                        "fees":
                            round(
                                sell_qty
                                * price
                                * 0.001,
                                2
                            ),

                        "tax":
                            round(
                                sell_qty
                                * price
                                * 0.01,
                                2
                            ),

                        "transaction_date":
                            dt.date()
                    })

                    positions[
                        sec_id
                    ] -= sell_qty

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

print("\nDone")

print(
    f"Transactions: "
    f"{len(transactions_df):,}"
)