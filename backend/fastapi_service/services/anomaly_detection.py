from datetime import date, timedelta
from uuid import uuid4

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sqlalchemy import text

from database import engine

# A user needs at least this many transactions before anomaly detection is
# meaningful; below this we skip fitting and return nothing.
MIN_TRANSACTIONS = 15
# Only consider reasonably recent history.
LOOKBACK_DAYS = 180
# Expected proportion of outliers (tunable). 0.1 reliably surfaces the most
# extreme charges in small datasets while staying conservative on larger ones.
CONTAMINATION = 0.1


def scan_user_transactions(user_id: int) -> list[dict]:
    """Fit an Isolation Forest over a user's transactions, flag outliers.

    Pulls the user's transactions (joined through accounts), scores them,
    writes new rows to anomaly_flags for outliers that are not already
    flagged, and returns the list of newly flagged transactions.
    """
    since = date.today() - timedelta(days=LOOKBACK_DAYS)
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT t.id::text AS id,
                       t.amount,
                       t.category,
                       t.merchant_name,
                       t.transaction_date
                FROM transactions t
                JOIN accounts a ON a.id = t.account_id
                WHERE a.user_id = :user_id
                  AND t.transaction_date >= :since
                """
            ),
            {"user_id": user_id, "since": since},
        ).mappings().all()

    if len(rows) < MIN_TRANSACTIONS:
        return []

    df = pd.DataFrame([dict(r) for r in rows])
    df["amount"] = df["amount"].astype(float)
    df["transaction_date"] = pd.to_datetime(df["transaction_date"])
    df["day_of_week"] = df["transaction_date"].dt.dayofweek
    df["category"] = df["category"].fillna("uncategorized")
    df["category_code"] = df["category"].astype("category").cat.codes

    # Feature matrix: amount, day-of-week, encoded category (scaled so amount
    # doesn't dominate purely by magnitude).
    features = df[["amount", "day_of_week", "category_code"]].to_numpy()
    features = StandardScaler().fit_transform(features)

    model = IsolationForest(contamination=CONTAMINATION, random_state=42)
    df["outlier"] = model.fit_predict(features)   # -1 = outlier, 1 = inlier
    df["score"] = model.score_samples(features)   # lower = more anomalous
    df["anomaly_score"] = -df["score"]            # flip so higher = more anomalous

    # Don't re-flag transactions that already have an anomaly flag.
    with engine.connect() as conn:
        existing = conn.execute(
            text("SELECT transaction_id::text AS tid FROM anomaly_flags")
        ).scalars().all()
    already_flagged = set(existing)

    category_means = df.groupby("category")["amount"].mean().to_dict()

    newly_flagged: list[dict] = []
    outliers = df[df["outlier"] == -1]
    with engine.begin() as conn:
        for _, row in outliers.iterrows():
            tid = row["id"]
            if tid in already_flagged:
                continue
            reason = _build_reason(row, category_means)
            score = float(row["anomaly_score"])
            conn.execute(
                text(
                    """
                    INSERT INTO anomaly_flags (id, transaction_id, anomaly_score, reason)
                    VALUES (CAST(:id AS uuid), CAST(:tid AS uuid), :score, :reason)
                    """
                ),
                {"id": str(uuid4()), "tid": tid, "score": score, "reason": reason},
            )
            newly_flagged.append(
                {
                    "transaction_id": tid,
                    "amount": float(row["amount"]),
                    "merchant_name": row.get("merchant_name"),
                    "category": row["category"],
                    "anomaly_score": score,
                    "reason": reason,
                }
            )
    return newly_flagged


def _build_reason(row, category_means: dict) -> str:
    category = row["category"]
    amount = float(row["amount"])
    mean = float(category_means.get(category, amount))
    if mean > 0 and amount > mean * 1.5:
        return (
            f"Amount ${amount:,.2f} is significantly higher than the usual "
            f"${mean:,.2f} for '{category}'."
        )
    return (
        f"Transaction of ${amount:,.2f} for '{category}' is an unusual pattern "
        f"compared to this user's spending history."
    )
