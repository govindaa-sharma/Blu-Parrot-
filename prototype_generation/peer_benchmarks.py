import pandas as pd
import uuid
from datetime import datetime

peer_df = pd.DataFrame([

    {
        "peer_record_id":
            str(uuid.uuid4()),

        "peer_group":
            "Aggressive Wealth Investors",

        "average_return":
            21.3,

        "top_quartile_return":
            28.7,

        "median_return":
            18.9,

        "reporting_date":
            datetime.now().date()
    }

])

peer_df.to_csv(
    "peer_benchmarks.csv",
    index=False
)

print(
    f"Generated {len(peer_df)} peer benchmark records"
)