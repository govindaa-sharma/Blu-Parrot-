import pandas as pd
import uuid
import random
from datetime import datetime, timedelta

# =====================================================
# CONFIG
# =====================================================

TOTAL_USERS = 100

PERSONAS = (
    ["Conservative"] * 20 +
    ["Balanced"] * 30 +
    ["Growth"] * 25 +
    ["Aggressive"] * 15 +
    ["Wealth Builder"] * 10
)

random.shuffle(PERSONAS)

# =====================================================
# SAMPLE NAMES
# =====================================================

first_names = [
    "Rahul","Amit","Vikram","Arjun","Karan",
    "Priya","Neha","Ananya","Sneha","Pooja",
    "Rohit","Abhishek","Aditya","Saurav","Riya",
    "Nikhil","Aman","Shreya","Ishita","Ankit"
]

last_names = [
    "Sharma","Verma","Gupta","Agarwal","Patel",
    "Singh","Roy","Chatterjee","Das","Mehta",
    "Kapoor","Joshi","Malhotra","Bose","Mukherjee"
]

# =====================================================
# GENERATE USERS
# =====================================================

users = []
portfolios = []

for i in range(TOTAL_USERS):

    user_id = str(uuid.uuid4())

    portfolio_id = str(uuid.uuid4())

    first = random.choice(first_names)

    last = random.choice(last_names)

    full_name = f"{first} {last}"

    email = (
        first.lower()
        + "."
        + last.lower()
        + str(i)
        + "@example.com"
    )

    phone = (
        "9"
        + "".join(
            str(random.randint(0, 9))
            for _ in range(9)
        )
    )

    created_at = (
        datetime.now()
        - timedelta(
            days=random.randint(
                500,
                3000
            )
        )
    )

    users.append({

        "user_id": user_id,

        "full_name": full_name,

        "email": email,

        "phone": phone,

        "created_at": created_at,

        "updated_at": datetime.now()
    })

    portfolios.append({

        "portfolio_id": portfolio_id,

        "user_id": user_id,

        "portfolio_name":
            f"{PERSONAS[i]} Portfolio",

        "base_currency": "INR",

        "created_at": created_at
    })

# =====================================================
# SAVE
# =====================================================

users_df = pd.DataFrame(users)

portfolios_df = pd.DataFrame(portfolios)

users_df.to_csv(
    "users.csv",
    index=False
)

portfolios_df.to_csv(
    "portfolios.csv",
    index=False
)

# =====================================================
# SUMMARY
# =====================================================

print(
    f"Users Generated: {len(users_df)}"
)

print(
    f"Portfolios Generated: {len(portfolios_df)}"
)

print("\nPersona Distribution:")

for p in sorted(set(PERSONAS)):

    print(
        p,
        PERSONAS.count(p)
    )