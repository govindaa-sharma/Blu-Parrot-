import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
)

from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier

# =====================================================
# LOAD DATA
# =====================================================

df = pd.read_csv("goal_training_dataset.csv")

# =====================================================
# FEATURE ENGINEERING
# =====================================================

df["goal_gap"] = (
    df["target_amount"]
    - df["current_value"]
)

df["goal_gap_pct"] = (
    df["goal_gap"]
    / df["current_value"]
)

# =====================================================
# FEATURES
# =====================================================

features = [

    "current_value",
    "target_amount",
    "target_multiple",

    "goal_gap",
    "goal_gap_pct",

    "years_remaining",

    "annual_return",
    "volatility",
]

X = df[features]

y = df["goal_achieved"]

# =====================================================
# TRAIN TEST SPLIT
# =====================================================

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=42,

    stratify=y
)

print("\nTrain Size:", len(X_train))
print("Test Size :", len(X_test))

# =====================================================
# BASELINE MODEL
# =====================================================

print("\n==============================")
print("LOGISTIC REGRESSION")
print("==============================")

lr = LogisticRegression(
    max_iter=5000
)

lr.fit(
    X_train,
    y_train
)

lr_pred = lr.predict(X_test)

lr_prob = lr.predict_proba(X_test)[:, 1]

print(
    "Accuracy:",
    round(
        accuracy_score(
            y_test,
            lr_pred
        ),
        4
    )
)

print(
    "Precision:",
    round(
        precision_score(
            y_test,
            lr_pred
        ),
        4
    )
)

print(
    "Recall:",
    round(
        recall_score(
            y_test,
            lr_pred
        ),
        4
    )
)

print(
    "F1:",
    round(
        f1_score(
            y_test,
            lr_pred
        ),
        4
    )
)

print(
    "ROC-AUC:",
    round(
        roc_auc_score(
            y_test,
            lr_prob
        ),
        4
    )
)

# =====================================================
# XGBOOST
# =====================================================

print("\n==============================")
print("XGBOOST")
print("==============================")

xgb = XGBClassifier(

    n_estimators=300,

    max_depth=5,

    learning_rate=0.05,

    subsample=0.8,

    colsample_bytree=0.8,

    eval_metric="logloss",

    random_state=42
)

xgb.fit(
    X_train,
    y_train
)

xgb_pred = xgb.predict(
    X_test
)

xgb_prob = xgb.predict_proba(
    X_test
)[:, 1]

print(
    "Accuracy:",
    round(
        accuracy_score(
            y_test,
            xgb_pred
        ),
        4
    )
)

print(
    "Precision:",
    round(
        precision_score(
            y_test,
            xgb_pred
        ),
        4
    )
)

print(
    "Recall:",
    round(
        recall_score(
            y_test,
            xgb_pred
        ),
        4
    )
)

print(
    "F1:",
    round(
        f1_score(
            y_test,
            xgb_pred
        ),
        4
    )
)

print(
    "ROC-AUC:",
    round(
        roc_auc_score(
            y_test,
            xgb_prob
        ),
        4
    )
)

# =====================================================
# FEATURE IMPORTANCE
# =====================================================

importance_df = pd.DataFrame({

    "feature": features,

    "importance":
        xgb.feature_importances_
})

importance_df = importance_df.sort_values(

    "importance",

    ascending=False
)

print("\n==============================")
print("FEATURE IMPORTANCE")
print("==============================")

print(importance_df)

# =====================================================
# DETAILED REPORT
# =====================================================

print("\n==============================")
print("CLASSIFICATION REPORT")
print("==============================")

print(
    classification_report(
        y_test,
        xgb_pred
    )
)

import joblib

joblib.dump(
    xgb,
    "xgboost_goal_model.pkl"
)

print(
    "Model saved as xgboost_goal_model.pkl"
)
