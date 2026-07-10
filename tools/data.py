"""
tools/data.py — Shared data access layer for all analytics tools.
Loads cleaned CSVs into pandas DataFrames once, merges into a single
denormalised analytics table, and provides helper query functions.

All tools import from here. No tool touches raw CSVs directly.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"

# ── Load all cleaned CSVs ──────────────────────────────────────────────
orders = pd.read_csv(DATASET / "orders_cleaned.csv")
customers = pd.read_csv(DATASET / "customers_cleaned.csv")
order_items = pd.read_csv(DATASET / "order_items_cleaned.csv")
order_payments = pd.read_csv(DATASET / "order_payments_cleaned.csv")
order_reviews = pd.read_csv(DATASET / "order_reviews_cleaned.csv")
products = pd.read_csv(DATASET / "products_cleaned.csv")
sellers = pd.read_csv(DATASET / "sellers_cleaned.csv")
translations = pd.read_csv(DATASET / "product_category_name_translation.csv")

# ── Parse timestamps ───────────────────────────────────────────────────
for col in [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]:
    orders[col] = pd.to_datetime(orders[col], errors="coerce")

order_reviews["review_creation_date"] = pd.to_datetime(
    order_reviews["review_creation_date"], errors="coerce"
)

# ── Merge into single denormalised analytics table ─────────────────────
analytics = (
    orders.merge(customers, on="customer_id", how="left")
    .merge(order_items, on="order_id", how="inner")
    .merge(products, on="product_id", how="left")
    .merge(translations, on="product_category_name", how="left")
    .merge(sellers, on="seller_id", how="left", suffixes=("_customer", "_seller"))
    .merge(order_reviews[["order_id", "review_score"]], on="order_id", how="left")
    .merge(
        order_payments.groupby("order_id")
        .agg(
            payment_type=("payment_type", "first"),
            payment_installments=("payment_installments", "first"),
            payment_total=("payment_value", "sum"),
        )
        .reset_index(),
        on="order_id",
        how="left",
    )
)

# ── Derived columns ────────────────────────────────────────────────────
analytics["delivery_days"] = (
    analytics["order_delivered_customer_date"] - analytics["order_purchase_timestamp"]
).dt.days

analytics["on_time"] = (
    analytics["order_delivered_customer_date"]
    <= analytics["order_estimated_delivery_date"]
).astype(int)

analytics["order_month"] = (
    analytics["order_purchase_timestamp"].dt.to_period("M").astype(str)
)
analytics["order_year"] = analytics["order_purchase_timestamp"].dt.year
analytics["total_item_value"] = analytics["price"] + analytics["freight_value"]

DATE_COL = "order_purchase_timestamp"


def filter_period(df, start=None, end=None):
    """Return rows where order_purchase_timestamp is within [start, end]."""
    mask = pd.Series(True, index=df.index)
    if start:
        mask &= df[DATE_COL] >= pd.Timestamp(start)
    if end:
        mask &= df[DATE_COL] <= pd.Timestamp(end)
    return df[mask]


# ── All slicable dimensions ────────────────────────────────────────────
DIMENSIONS = {
    "state": "customer_state",
    "city": "customer_city",
    "category": "product_category_name_english",
    "payment_type": "payment_type",
    "seller_state": "seller_state",
    "seller_city": "seller_city",
    "review_score": "review_score",
    "year": "order_year",
    "month": "order_month",
}


# ── All computable metrics ─────────────────────────────────────────────
def _safe_mean(s):
    return round(float(s.mean()), 2) if s.notna().any() else None


def _safe_sum(s):
    return round(float(s.sum()), 2)


METRICS = {
    "revenue": ("total_item_value", _safe_sum),
    "order_count": ("order_id", lambda s: s.nunique()),
    "avg_order_value": ("total_item_value", _safe_mean),
    "avg_review": ("review_score", _safe_mean),
    "on_time_pct": (
        "on_time",
        lambda s: round(float(s.mean()) * 100, 1) if s.notna().any() else None,
    ),
    "avg_delivery_days": ("delivery_days", _safe_mean),
    "avg_freight": ("freight_value", _safe_mean),
    "avg_price": ("price", _safe_mean),
    "customer_count": ("customer_unique_id", lambda s: s.nunique()),
    "seller_count": ("seller_id", lambda s: s.nunique()),
    "avg_installments": ("payment_installments", _safe_mean),
}

print(f"[data] Loaded: {len(analytics):,} rows, {len(analytics.columns)} columns")
