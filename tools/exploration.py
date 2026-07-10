"""
tools/exploration.py — Exploration tools.
Describe data without returning raw rows. All results are summaries.
"""

import pandas as pd

from . import data


# ── describe_dataset ───────────────────────────────────────────────────
def describe_dataset(start=None, end=None):
    """Return schema summary: row counts, date range, unique counts."""
    df = data.filter_period(data.analytics, start, end)
    return {
        "total_order_items": len(df),
        "total_orders": df["order_id"].nunique(),
        "unique_customers": df["customer_unique_id"].nunique(),
        "unique_products": df["product_id"].nunique(),
        "unique_sellers": df["seller_id"].nunique(),
        "categories": df["product_category_name_english"].nunique(),
        "states": df["customer_state"].nunique(),
        "cities": df["customer_city"].nunique(),
        "date_range_start": str(df[data.DATE_COL].min().date()),
        "date_range_end": str(df[data.DATE_COL].max().date()),
        "avg_review_score": round(float(df["review_score"].mean()), 2),
        "total_revenue": round(float(df["total_item_value"].sum()), 2),
    }


# ── describe_column ────────────────────────────────────────────────────
def describe_column(column, start=None, end=None):
    """Describe a single column: dtype, null%, top values with frequencies."""
    df = data.filter_period(data.analytics, start, end)
    if column not in df.columns:
        return {"error": f"Column '{column}' not found. Available: {list(df.columns)}"}

    col = df[column]
    total = len(col)
    null_count = int(col.isna().sum())
    result = {
        "column": column,
        "dtype": str(col.dtype),
        "total_rows": total,
        "null_count": null_count,
        "null_pct": round(null_count / total * 100, 2),
        "unique_count": col.nunique(),
    }

    # Top 5 values with frequencies
    if col.dtype in ("object", "category", "int64", "float64"):
        top = col.value_counts().head(5)
        result["top_values"] = {str(k): int(v) for k, v in top.items()}

    # Numeric stats
    if pd.api.types.is_numeric_dtype(col):
        result["min"] = round(float(col.min()), 2) if col.notna().any() else None
        result["max"] = round(float(col.max()), 2) if col.notna().any() else None
        result["mean"] = round(float(col.mean()), 2) if col.notna().any() else None
        result["median"] = round(float(col.median()), 2) if col.notna().any() else None

    return result


# ── describe_category ──────────────────────────────────────────────────
def describe_category(category, start=None, end=None):
    """Return aggregate stats for a specific product category (English name)."""
    df = data.filter_period(data.analytics, start, end)
    cat_df = df[df["product_category_name_english"].str.lower() == category.lower()]
    if cat_df.empty:
        return {
            "error": f"Category '{category}' not found. Try `list_dimensions` for options."
        }

    return {
        "category": category,
        "order_count": cat_df["order_id"].nunique(),
        "total_revenue": round(float(cat_df["total_item_value"].sum()), 2),
        "avg_order_value": round(float(cat_df["total_item_value"].mean()), 2),
        "avg_review_score": round(float(cat_df["review_score"].mean()), 2),
        "unique_customers": cat_df["customer_unique_id"].nunique(),
        "unique_sellers": cat_df["seller_id"].nunique(),
        "top_states": cat_df["customer_state"].value_counts().head(5).to_dict(),
    }


# ── describe_customer_segment ──────────────────────────────────────────
def describe_customer_segment(state=None, city=None, start=None, end=None):
    """Return aggregate stats for a customer segment (state or city)."""
    df = data.filter_period(data.analytics, start, end)
    if state and city:
        seg = df[
            (df["customer_state"].str.upper() == state.upper())
            & (df["customer_city"].str.lower() == city.lower())
        ]
        label = f"{city}, {state}"
    elif state:
        seg = df[df["customer_state"].str.upper() == state.upper()]
        label = state.upper()
    elif city:
        seg = df[df["customer_city"].str.lower() == city.lower()]
        label = city
    else:
        return {"error": "Provide `state` or `city` or both."}

    if seg.empty:
        return {"error": f"No data for '{label}'."}

    return {
        "segment": label,
        "customer_count": seg["customer_unique_id"].nunique(),
        "order_count": seg["order_id"].nunique(),
        "total_revenue": round(float(seg["total_item_value"].sum()), 2),
        "avg_order_value": round(float(seg["total_item_value"].mean()), 2),
        "avg_review_score": round(float(seg["review_score"].mean()), 2),
        "avg_delivery_days": round(float(seg["delivery_days"].mean()), 2),
        "on_time_pct": round(float(seg["on_time"].mean()) * 100, 1),
        "top_categories": (
            seg["product_category_name_english"].value_counts().head(5).to_dict()
        ),
        "top_payment_types": (seg["payment_type"].value_counts().head(3).to_dict()),
    }


# ── describe_seller ────────────────────────────────────────────────────
def describe_seller(seller_id=None, start=None, end=None):
    """Return aggregate stats for a specific seller."""
    df = data.filter_period(data.analytics, start, end)
    if seller_id:
        seller_df = df[df["seller_id"] == seller_id]
    else:
        return {"error": "Provide a `seller_id`."}

    if seller_df.empty:
        return {"error": f"Seller '{seller_id}' not found."}

    seller_info = seller_df.iloc[0]
    return {
        "seller_id": seller_id,
        "seller_city": seller_info.get("seller_city", "N/A"),
        "seller_state": seller_info.get("seller_state", "N/A"),
        "total_orders": seller_df["order_id"].nunique(),
        "total_revenue": round(float(seller_df["total_item_value"].sum()), 2),
        "avg_price": round(float(seller_df["price"].mean()), 2),
        "avg_freight": round(float(seller_df["freight_value"].mean()), 2),
        "avg_review_score": round(float(seller_df["review_score"].mean()), 2),
        "avg_delivery_days": round(float(seller_df["delivery_days"].mean()), 2),
        "on_time_pct": round(float(seller_df["on_time"].mean()) * 100, 1),
        "top_categories": (
            seller_df["product_category_name_english"].value_counts().head(5).to_dict()
        ),
    }


# ── list_dimensions ─────────────────────────────────────────────────────
def list_dimensions():
    """Return all available dimensions for segmentation and examples."""
    result = {}
    for name, col in data.DIMENSIONS.items():
        col_data = data.analytics[col]
        result[name] = {
            "column": col,
            "unique_values": col_data.nunique(),
            "examples": [str(v) for v in col_data.dropna().unique()[:5]],
        }
    return result


# ── list_metrics ───────────────────────────────────────────────────────
def list_metrics():
    """Return all computable metrics with descriptions."""
    return {
        name: {"column": col, "description": _metric_descriptions.get(name, "")}
        for name, (col, _) in data.METRICS.items()
    }


_metric_descriptions = {
    "revenue": "Total revenue (price + freight) summed across all items",
    "order_count": "Number of unique orders",
    "avg_order_value": "Average total value per order item",
    "avg_review": "Average review score (1-5)",
    "on_time_pct": "Percentage of orders delivered on or before estimated date",
    "avg_delivery_days": "Average days from purchase to delivery",
    "avg_freight": "Average freight cost per item",
    "avg_price": "Average item price",
    "customer_count": "Number of unique customers",
    "seller_count": "Number of unique sellers",
    "avg_installments": "Average number of payment installments",
}


# ── sample_questions ───────────────────────────────────────────────────
def sample_questions():
    """Return example questions the agent can answer."""
    return [
        "How many orders were placed in 2017?",
        "What is the average review score by product category?",
        "Which state generates the most revenue?",
        "Compare São Paulo vs Rio de Janeiro on delivery performance",
        "Is there a correlation between item price and review score?",
        "What percentage of orders are delayed, and why?",
        "Which sellers have the fastest delivery times?",
        "Show me the monthly revenue trend for 2018",
        "What is the delivery funnel — how many orders reach each stage?",
        "Which product categories are growing fastest?",
    ]


# ── Tool registry ──────────────────────────────────────────────────────
tools = {
    "describe_dataset": {
        "fn": describe_dataset,
        "declaration": {
            "type": "function",
            "name": "describe_dataset",
            "description": "Return a schema-level summary of the Olist e-commerce dataset: row counts, date range, unique customers/sellers/products, total revenue, and average review score.",
            "parameters": {
                "type": "object",
                "properties": {
                    "start": {
                        "type": "string",
                        "description": "Optional start date (YYYY-MM-DD) to filter orders.",
                    },
                    "end": {
                        "type": "string",
                        "description": "Optional end date (YYYY-MM-DD) to filter orders.",
                    },
                },
                "required": [],
            },
        },
    },
    "describe_column": {
        "fn": describe_column,
        "declaration": {
            "type": "function",
            "name": "describe_column",
            "description": "Describe a single column: data type, null percentage, unique count, top 5 values, and numeric stats (min/max/mean/median) if applicable.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": "Name of the column to describe.",
                    },
                    "start": {
                        "type": "string",
                        "description": "Optional start date (YYYY-MM-DD).",
                    },
                    "end": {
                        "type": "string",
                        "description": "Optional end date (YYYY-MM-DD).",
                    },
                },
                "required": ["column"],
            },
        },
    },
    "describe_category": {
        "fn": describe_category,
        "declaration": {
            "type": "function",
            "name": "describe_category",
            "description": "Return aggregate stats for a product category (English name): order count, revenue, avg review, top states, unique customers and sellers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Product category name in English (e.g., 'health_beauty', 'electronics').",
                    },
                    "start": {
                        "type": "string",
                        "description": "Optional start date (YYYY-MM-DD).",
                    },
                    "end": {
                        "type": "string",
                        "description": "Optional end date (YYYY-MM-DD).",
                    },
                },
                "required": ["category"],
            },
        },
    },
    "describe_customer_segment": {
        "fn": describe_customer_segment,
        "declaration": {
            "type": "function",
            "name": "describe_customer_segment",
            "description": "Return aggregate stats for customers in a specific state or city: order count, revenue, avg review, delivery performance, top categories and payment types.",
            "parameters": {
                "type": "object",
                "properties": {
                    "state": {
                        "type": "string",
                        "description": "Two-letter Brazilian state code (e.g., 'SP', 'RJ').",
                    },
                    "city": {
                        "type": "string",
                        "description": "City name (optional — used with or without state).",
                    },
                    "start": {
                        "type": "string",
                        "description": "Optional start date (YYYY-MM-DD).",
                    },
                    "end": {
                        "type": "string",
                        "description": "Optional end date (YYYY-MM-DD).",
                    },
                },
                "required": [],
            },
        },
    },
    "describe_seller": {
        "fn": describe_seller,
        "declaration": {
            "type": "function",
            "name": "describe_seller",
            "description": "Return aggregate stats for a specific seller: location, order count, revenue, avg price/freight, review score, delivery performance, and top categories sold.",
            "parameters": {
                "type": "object",
                "properties": {
                    "seller_id": {
                        "type": "string",
                        "description": "The seller's unique ID.",
                    },
                    "start": {
                        "type": "string",
                        "description": "Optional start date (YYYY-MM-DD).",
                    },
                    "end": {
                        "type": "string",
                        "description": "Optional end date (YYYY-MM-DD).",
                    },
                },
                "required": ["seller_id"],
            },
        },
    },
    "list_dimensions": {
        "fn": list_dimensions,
        "declaration": {
            "type": "function",
            "name": "list_dimensions",
            "description": "Return all available dimensions (columns to segment by) with unique value counts and examples.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    "list_metrics": {
        "fn": list_metrics,
        "declaration": {
            "type": "function",
            "name": "list_metrics",
            "description": "Return all computable metrics with their descriptions — the building blocks for analytics queries.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    "sample_questions": {
        "fn": sample_questions,
        "declaration": {
            "type": "function",
            "name": "sample_questions",
            "description": "Return 10 example analytics questions the agent can answer using available tools, to help the user get started.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
}
