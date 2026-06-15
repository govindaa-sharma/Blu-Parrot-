import pandas as pd
import yfinance as yf
import uuid

# =====================================================
# CONFIG
# =====================================================

START_DATE = "2016-01-01"

# =====================================================
# LOAD MASTER DATA
# =====================================================

df_securities = pd.read_csv("securities.csv")
df_benchmarks = pd.read_csv("benchmarks.csv")

# =====================================================
# REMOVE NON-MARKET ASSETS
# =====================================================

excluded_symbols = [
    "CASH.INR",
    "INDGOVBOND10Y",
    "CORPBOND"
]

df_market_assets = df_securities[
    ~df_securities["symbol"].isin(excluded_symbols)
]

# =====================================================
# MARKET PRICES
# =====================================================

market_price_rows = []

print("Downloading market data...")

for _, security in df_market_assets.iterrows():

    symbol = security["symbol"]
    security_id = security["security_id"]

    print(f"Downloading {symbol}")

    try:

        df = yf.download(
            symbol,
            start=START_DATE,
            progress=False,
            auto_adjust=False
        )

        if len(df) == 0:
            print(f"No data found for {symbol}")
            continue

        # -----------------------------------------------
        # FIX MULTIINDEX COLUMNS
        # -----------------------------------------------
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df.reset_index()

        for _, row in df.iterrows():

            market_price_rows.append({
                "price_id": str(uuid.uuid4()),
                "security_id": security_id,
                "date": row["Date"].strftime("%Y-%m-%d"),
                "open": round(float(row["Open"]), 2),
                "high": round(float(row["High"]), 2),
                "low": round(float(row["Low"]), 2),
                "close": round(float(row["Close"]), 2),
                "volume": int(row["Volume"])
            })

    except Exception as e:
        print(f"Failed for {symbol}: {e}")

# =====================================================
# SAVE MARKET PRICES
# =====================================================

df_market_prices = pd.DataFrame(market_price_rows)

df_market_prices.to_csv(
    "market_prices.csv",
    index=False
)

print(
    f"Saved {len(df_market_prices)} market price rows"
)

# =====================================================
# BENCHMARK PRICES
# =====================================================

print("Downloading NIFTY 50 benchmark...")

benchmark_id = df_benchmarks.iloc[0]["benchmark_id"]

benchmark_rows = []

df_benchmark = yf.download(
    "^NSEI",
    start=START_DATE,
    progress=False,
    auto_adjust=False
)

# -----------------------------------------------
# FIX MULTIINDEX COLUMNS
# -----------------------------------------------
if isinstance(df_benchmark.columns, pd.MultiIndex):
    df_benchmark.columns = df_benchmark.columns.get_level_values(0)

df_benchmark = df_benchmark.reset_index()

for _, row in df_benchmark.iterrows():

    benchmark_rows.append({
        "benchmark_price_id": str(uuid.uuid4()),
        "benchmark_id": benchmark_id,
        "date": row["Date"].strftime("%Y-%m-%d"),
        "close_value": round(float(row["Close"]), 2)
    })

df_benchmark_prices = pd.DataFrame(
    benchmark_rows
)

df_benchmark_prices.to_csv(
    "benchmark_prices.csv",
    index=False
)

print(
    f"Saved {len(df_benchmark_prices)} benchmark rows"
)

print("\nBatch 2 Completed Successfully!")