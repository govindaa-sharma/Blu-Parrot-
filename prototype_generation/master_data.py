import pandas as pd
import uuid
from datetime import datetime

# =========================================================
# CONFIG
# =========================================================

USER_NAME = "Govinda Sharma"

# =========================================================
# USERS
# =========================================================

user_id = str(uuid.uuid4())

users = [
    {
        "user_id": user_id,
        "full_name": USER_NAME,
        "email": "govinda.sharma@bluparrot.com",
        "phone": "+91-9876543210",
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
]

df_users = pd.DataFrame(users)

# =========================================================
# PORTFOLIOS
# =========================================================

portfolio_id = str(uuid.uuid4())

portfolios = [
    {
        "portfolio_id": portfolio_id,
        "user_id": user_id,
        "portfolio_name": "Professional Portfolio Overview",
        "base_currency": "INR",
        "created_at": datetime.now()
    }
]

df_portfolios = pd.DataFrame(portfolios)

# =========================================================
# SECURITIES
# =========================================================

securities = [

    # -----------------------------
    # Indian Equity
    # -----------------------------
    ("RELIANCE.NS", "Reliance Industries", "Equity", "Energy"),
    ("HDFCBANK.NS", "HDFC Bank", "Equity", "Financial Services"),
    ("ICICIBANK.NS", "ICICI Bank", "Equity", "Financial Services"),
    ("TCS.NS", "TCS", "Equity", "Technology"),
    ("INFY.NS", "Infosys", "Equity", "Technology"),
    ("ITC.NS", "ITC", "Equity", "Consumer"),
    ("HINDUNILVR.NS", "Hindustan Unilever", "Equity", "Consumer"),
    ("SBIN.NS", "State Bank of India", "Equity", "Financial Services"),
    ("BAJFINANCE.NS", "Bajaj Finance", "Equity", "Financial Services"),
    ("ASIANPAINT.NS", "Asian Paints", "Equity", "Industrials"),

    # -----------------------------
    # US Exposure
    # -----------------------------
    ("AAPL", "Apple", "Equity", "Technology"),
    ("MSFT", "Microsoft", "Equity", "Technology"),
    ("NVDA", "NVIDIA", "Equity", "Technology"),
    ("AMZN", "Amazon", "Equity", "Consumer"),

    # -----------------------------
    # ETF / Gold
    # -----------------------------
    ("GOLDBEES.NS", "Gold ETF", "Alternative", "Gold"),
    ("NIFTYBEES.NS", "Nifty ETF", "Equity", "ETF"),

    # -----------------------------
    # Debt
    # -----------------------------
    ("INDGOVBOND10Y", "Indian Govt Bond 10Y", "Debt", "Government"),
    ("CORPBOND", "Corporate Bond", "Debt", "Corporate Debt"),

    # -----------------------------
    # Cash
    # -----------------------------
    ("CASH.INR", "Cash Balance", "Cash", "Cash")
]

security_rows = []

for symbol, name, asset_class, sector in securities:

    security_rows.append(
        {
            "security_id": str(uuid.uuid4()),
            "symbol": symbol,
            "security_name": name,
            "asset_class": asset_class,
            "sector": sector,
            "country": "India" if symbol.endswith(".NS") else "United States",
            "exchange": "NSE"
        }
    )

df_securities = pd.DataFrame(security_rows)

# =========================================================
# BENCHMARKS
# =========================================================

benchmarks = [
    {
        "benchmark_id": str(uuid.uuid4()),
        "benchmark_name": "NIFTY 50",
        "benchmark_symbol": "^NSEI",
        "country": "India",
        "created_at": datetime.now()
    }
]

df_benchmarks = pd.DataFrame(benchmarks)

# =========================================================
# SAVE
# =========================================================

df_users.to_csv("users.csv", index=False)
df_portfolios.to_csv("portfolios.csv", index=False)
df_securities.to_csv("securities.csv", index=False)
df_benchmarks.to_csv("benchmarks.csv", index=False)

print("Batch 1 Completed Successfully")