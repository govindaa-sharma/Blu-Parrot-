import pandas as pd
import numpy as np
import uuid

# =====================================================
# LOAD DATA
# =====================================================

market_prices = pd.read_csv(
    "market_prices.csv"
)

securities = pd.read_csv(
    "securities.csv"
)

# =====================================================
# FIND BOND SECURITY IDS
# =====================================================

gov_bond_id = securities.loc[
    securities["symbol"] == "INDGOVBOND10Y",
    "security_id"
].iloc[0]

corp_bond_id = securities.loc[
    securities["symbol"] == "CORPBOND",
    "security_id"
].iloc[0]

# =====================================================
# DATE RANGE
# =====================================================

dates = pd.date_range(
    start="2016-01-01",
    end=pd.Timestamp.today(),
    freq="B"
)

# =====================================================
# GOVERNMENT BOND
# =====================================================

gov_price = 100.0

gov_rows = []

for d in dates:

    daily_return = np.random.normal(
        loc=0.07 / 252,
        scale=0.02 / np.sqrt(252)
    )

    gov_price *= (1 + daily_return)

    gov_rows.append({
        "price_id": str(uuid.uuid4()),
        "security_id": gov_bond_id,
        "date": d.strftime("%Y-%m-%d"),
        "open": round(gov_price, 2),
        "high": round(gov_price * 1.002, 2),
        "low": round(gov_price * 0.998, 2),
        "close": round(gov_price, 2),
        "volume": 10000
    })

# =====================================================
# CORPORATE BOND
# =====================================================

corp_price = 100.0

corp_rows = []

for d in dates:

    daily_return = np.random.normal(
        loc=0.085 / 252,
        scale=0.04 / np.sqrt(252)
    )

    corp_price *= (1 + daily_return)

    corp_rows.append({
        "price_id": str(uuid.uuid4()),
        "security_id": corp_bond_id,
        "date": d.strftime("%Y-%m-%d"),
        "open": round(corp_price, 2),
        "high": round(corp_price * 1.003, 2),
        "low": round(corp_price * 0.997, 2),
        "close": round(corp_price, 2),
        "volume": 8000
    })

# =====================================================
# APPEND
# =====================================================

bond_prices = pd.DataFrame(
    gov_rows + corp_rows
)

market_prices = pd.concat(
    [market_prices, bond_prices],
    ignore_index=True
)

market_prices["date"] = pd.to_datetime(
    market_prices["date"]
)

market_prices = market_prices.sort_values(
    ["security_id", "date"]
)

market_prices.to_csv(
    "market_prices.csv",
    index=False
)

print(
    f"Added {len(bond_prices)} bond price rows"
)

print(
    f"Total market prices = {len(market_prices)}"
)