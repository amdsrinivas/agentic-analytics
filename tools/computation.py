"""
tools/computation.py — Computation tools.
Deterministic analytics. Every tool returns structured results.
The agent reasons about the output; it never touches raw data.
"""

import math

import pandas as pd

from . import data


def _agg_df(df, dimension, metrics_list):
    """Group `df` by `dimension` and compute a list of metrics.
    Returns a list of dicts: [{dimension: val, metric_a: val, metric_b: val}, ...]
    """
    col = data.DIMENSIONS.get(dimension, dimension)
    aggs = {}
    for m in metrics_list:
        col_name, agg_fn = data.METRICS[m]
        aggs[m] = (col_name, agg_fn)
    result = df.groupby(col).agg(**{k: v for k, v in aggs.items()}).reset_index()
    # Fill NaN from empty groups
    result = result.where(pd.notnull(result), None)
    return result.to_dict(orient="records")


# ── compute_trend ──────────────────────────────────────────────────────
def compute_trend(metric, period="monthly", start=None, end=None):
    """Return time-series of `metric` aggregated by `period`."""
    df = data.filter_period(data.analytics, start, end)
    metric_col, metric_fn = data.METRICS.get(metric, (None, None))
    if metric_col is None:
        return {"error": f"Unknown metric '{metric}'. Use `list_metrics` for options."}

    period_col_map = {
        "daily": data.DATE_COL,
        "weekly": data.DATE_COL,
        "monthly": "order_month",
        "yearly": "order_year",
    }
    group_col = period_col_map.get(period, "order_month")

    if period in ("daily", "weekly"):
        grouped = df.set_index(data.DATE_COL).resample(
            "W" if period == "weekly" else "D"
        )
        result = grouped[metric_col].apply(metric_fn).reset_index()
        result.columns = ["period", metric]
    else:
        result = df.groupby(group_col).agg(val=(metric_col, metric_fn)).reset_index()
        result.columns = ["period", metric]

    result[metric] = result[metric].round(2)
    return {
        "metric": metric,
        "period": period,
        "data": [
            {"period": str(r["period"]), metric: r[metric]}
            for _, r in result.iterrows()
        ],
    }


# ── compute_segmentation ───────────────────────────────────────────────
def compute_segmentation(dimension, metrics=None, start=None, end=None):
    """Group by `dimension` and compute metrics. Returns sorted list."""
    if metrics is None:
        metrics = ["revenue", "order_count", "avg_review"]
    df = data.filter_period(data.analytics, start, end)
    rows = _agg_df(df, dimension, metrics)
    # Sort by first metric descending
    first_metric = metrics[0]
    rows.sort(key=lambda r: r.get(first_metric) or 0, reverse=True)
    return {
        "dimension": dimension,
        "metrics": metrics,
        "data": rows,
    }


# ── compute_correlation ────────────────────────────────────────────────
def compute_correlation(metric_x, metric_y, start=None, end=None):
    """Pearson correlation between two numeric columns."""
    df = data.filter_period(data.analytics, start, end)

    col_x, _ = data.METRICS.get(metric_x, (None, None))
    col_y, _ = data.METRICS.get(metric_y, (None, None))

    if col_x is None:
        return {"error": f"Unknown metric '{metric_x}'."}
    if col_y is None:
        return {"error": f"Unknown metric '{metric_y}'."}

    valid = df[[col_x, col_y]].dropna()
    n = len(valid)
    if n < 3:
        return {"error": "Not enough data points for correlation."}

    r = valid[col_x].corr(valid[col_y])
    # Approximate p-value via t-distribution
    if abs(r) < 1.0:
        t_stat = r * math.sqrt((n - 2) / (1 - r * r))
        # Rough two-tailed p-value using normal approximation
        p_val = 2 * (1 - _normal_cdf(abs(t_stat)))
    else:
        p_val = 0.0

    strength = "strong" if abs(r) > 0.7 else "moderate" if abs(r) > 0.4 else "weak"
    direction = "positive" if r > 0 else "negative"

    return {
        "metric_x": metric_x,
        "metric_y": metric_y,
        "n": n,
        "correlation": round(r, 4),
        "p_value": round(p_val, 6),
        "interpretation": f"A {strength} {direction} correlation (r={r:.3f}, p={p_val:.4f}).",
    }


def _normal_cdf(x):
    """Standard normal CDF approximation."""
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# ── detect_anomalies ───────────────────────────────────────────────────
def detect_anomalies(metric, period="monthly", threshold=2.0, start=None, end=None):
    """Detect anomalous periods using Z-score on a time-series metric."""
    trend = compute_trend(metric, period, start, end)
    if "error" in trend:
        return trend

    values = [d[metric] for d in trend["data"]]
    if len(values) < 4:
        return {"error": "Not enough data points for anomaly detection."}

    mean_v = sum(values) / len(values)
    std_v = math.sqrt(sum((v - mean_v) ** 2 for v in values) / len(values))
    if std_v == 0:
        return {"metric": metric, "anomalies": [], "message": "No variance in data."}

    anomalies = []
    for d in trend["data"]:
        z = (d[metric] - mean_v) / std_v
        if abs(z) >= threshold:
            anomalies.append(
                {
                    "period": d["period"],
                    "value": d[metric],
                    "z_score": round(z, 2),
                    "direction": "above" if z > 0 else "below",
                }
            )

    return {
        "metric": metric,
        "period": period,
        "mean": round(mean_v, 2),
        "std_dev": round(std_v, 2),
        "threshold_z": threshold,
        "anomaly_count": len(anomalies),
        "anomalies": anomalies,
    }


# ── compute_funnel ─────────────────────────────────────────────────────
def compute_funnel(start=None, end=None):
    """Order conversion funnel: purchased → approved → carrier → delivered."""
    orders_df = data.orders.merge(data.customers, on="customer_id", how="left")
    orders_df = data.filter_period(orders_df, start, end)

    total = len(orders_df)
    approved = orders_df["order_approved_at"].notna().sum()
    shipped = orders_df["order_delivered_carrier_date"].notna().sum()
    delivered = orders_df["order_delivered_customer_date"].notna().sum()

    def pct(n):
        return round(n / total * 100, 1) if total else 0

    return {
        "stages": [
            {"stage": "purchased", "count": total, "pct": 100.0, "drop_off_pct": 0.0},
            {
                "stage": "approved",
                "count": approved,
                "pct": pct(approved),
                "drop_off_pct": round((total - approved) / total * 100, 1),
            },
            {
                "stage": "shipped_to_carrier",
                "count": shipped,
                "pct": pct(shipped),
                "drop_off_pct": round((approved - shipped) / total * 100, 1),
            },
            {
                "stage": "delivered",
                "count": delivered,
                "pct": pct(delivered),
                "drop_off_pct": round((shipped - delivered) / total * 100, 1),
            },
        ],
    }


# ── compute_rfm ────────────────────────────────────────────────────────
def compute_rfm(start=None, end=None):
    """Recency-Frequency-Monetary segmentation of customers."""
    df = data.filter_period(data.analytics, start, end)

    now = df[data.DATE_COL].max()
    rfm = (
        df.groupby("customer_unique_id")
        .agg(
            recency=("order_purchase_timestamp", lambda s: (now - s.max()).days),
            frequency=("order_id", "nunique"),
            monetary=("total_item_value", "sum"),
        )
        .reset_index()
    )

    # Score each dimension 1-4 (quartiles)
    for col in ["recency", "frequency", "monetary"]:
        ascending = col == "recency"  # lower recency = better
        rfm[f"{col}_score"] = pd.qcut(
            rfm[col], 4, labels=[1, 2, 3, 4], duplicates="drop"
        ).astype(int)
        if ascending:
            rfm[f"{col}_score"] = 5 - rfm[f"{col}_score"]

    rfm["rfm_score"] = (
        rfm["recency_score"] + rfm["frequency_score"] + rfm["monetary_score"]
    )

    def segment(score):
        if score >= 10:
            return "Champions"
        if score >= 8:
            return "Loyal"
        if score >= 6:
            return "At Risk"
        if score >= 4:
            return "Needs Attention"
        return "Lost"

    rfm["segment"] = rfm["rfm_score"].apply(segment)
    summary = (
        rfm.groupby("segment")
        .agg(
            customer_count=("customer_unique_id", "nunique"),
            avg_recency=("recency", lambda s: round(s.mean(), 1)),
            avg_frequency=("frequency", lambda s: round(s.mean(), 1)),
            avg_monetary=("monetary", lambda s: round(s.mean(), 2)),
        )
        .reset_index()
    )

    return {
        "total_customers_analyzed": len(rfm),
        "segments": summary.to_dict(orient="records"),
    }


# ── compute_delivery_sla ───────────────────────────────────────────────
def compute_delivery_sla(dimension=None, start=None, end=None):
    """Delivery SLA analysis: on-time %, avg delay, by optional dimension."""
    df = data.filter_period(data.analytics, start, end)

    if dimension:
        col = data.DIMENSIONS.get(dimension, dimension)
        grouped = (
            df.groupby(col)
            .agg(
                on_time_pct=("on_time", lambda s: round(s.mean() * 100, 1)),
                avg_delivery_days=("delivery_days", lambda s: round(s.mean(), 1)),
                order_count=("order_id", "nunique"),
            )
            .reset_index()
        )
        data_list = grouped.to_dict(orient="records")
    else:
        data_list = [
            {
                "on_time_pct": round(df["on_time"].mean() * 100, 1),
                "avg_delivery_days": round(df["delivery_days"].mean(), 1),
                "order_count": df["order_id"].nunique(),
            }
        ]

    return {
        "dimension": dimension or "overall",
        "data": data_list,
    }


# ── compare_segments ───────────────────────────────────────────────────
def compare_segments(
    dimension, segment_a, segment_b, metrics=None, start=None, end=None
):
    """Head-to-head comparison of two segments on a dimension."""
    if metrics is None:
        metrics = [
            "revenue",
            "order_count",
            "avg_review",
            "on_time_pct",
            "avg_delivery_days",
        ]

    # Coerce to string — model may pass integers for year/numeric dimensions
    segment_a = str(segment_a)
    segment_b = str(segment_b)

    # Guard: model may pass a single string instead of an array
    if isinstance(metrics, str):
        metrics = [metrics]

    col = data.DIMENSIONS.get(dimension, dimension)

    # Get full segmentation first
    seg_result = compute_segmentation(dimension, metrics, start, end)
    if "error" in seg_result:
        return seg_result

    all_data = {
        str(
            r[col]
            if col in r
            else r.get("customer_state", r.get("product_category_name_english", ""))
        ).lower(): r
        for r in seg_result["data"]
    }

    a_data = all_data.get(segment_a.lower())
    b_data = all_data.get(segment_b.lower())

    if not a_data:
        return {"error": f"Segment '{segment_a}' not found in dimension '{dimension}'."}
    if not b_data:
        return {"error": f"Segment '{segment_b}' not found in dimension '{dimension}'."}

    comparison = {}
    deltas = {}
    for m in metrics:
        a_val = a_data.get(m, 0) or 0
        b_val = b_data.get(m, 0) or 0
        comparison[m] = {segment_a: a_val, segment_b: b_val}
        if (
            isinstance(a_val, (int, float))
            and isinstance(b_val, (int, float))
            and b_val != 0
        ):
            deltas[m] = round((a_val - b_val) / b_val * 100, 1)

    return {
        "dimension": dimension,
        "segments": comparison,
        "delta_pct": deltas,
        "winner": _pick_winner(deltas, metrics[0]),
    }


def _pick_winner(deltas, primary_metric):
    if not deltas:
        return "tie"
    pm = deltas.get(primary_metric, 0)
    if pm > 0:
        return "a"
    if pm < 0:
        return "b"
    return "tie"


# ── rank ─────────────────────────────────────────────────────────────────
def rank(dimension, metric, top_n=10, ascending=False, start=None, end=None):
    """Rank entities on a dimension by a metric. Returns top-N or bottom-N."""
    seg = compute_segmentation(dimension, [metric], start, end)
    if "error" in seg:
        return seg

    # seg["data"] is already sorted descending — reverse if ascending
    if ascending:
        seg["data"].reverse()

    return {
        "dimension": dimension,
        "metric": metric,
        "top_n": top_n,
        "ascending": ascending,
        "data": seg["data"][:top_n],
    }


# ── Tool registry ──────────────────────────────────────────────────────
tools = {
    "compute_trend": {
        "fn": compute_trend,
        "declaration": {
            "type": "function",
            "name": "compute_trend",
            "description": "Return a time-series of a metric aggregated by period (daily, weekly, monthly, yearly).",
            "parameters": {
                "type": "object",
                "properties": {
                    "metric": {
                        "type": "string",
                        "description": "Metric name from list_metrics (e.g., 'revenue', 'order_count', 'avg_review').",
                    },
                    "period": {
                        "type": "string",
                        "description": "Aggregation period: 'daily', 'weekly', 'monthly', or 'yearly'. Default: 'monthly'.",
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
                "required": ["metric"],
            },
        },
    },
    "compute_segmentation": {
        "fn": compute_segmentation,
        "declaration": {
            "type": "function",
            "name": "compute_segmentation",
            "description": "Group orders by a dimension (state, category, payment_type, etc.) and compute aggregate metrics. Sorted by the first metric descending.",
            "parameters": {
                "type": "object",
                "properties": {
                    "dimension": {
                        "type": "string",
                        "description": "Dimension to group by: 'state', 'category', 'payment_type', 'seller_state', 'month', etc.",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of metric names. Default: ['revenue', 'order_count', 'avg_review'].",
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
                "required": ["dimension"],
            },
        },
    },
    "compute_correlation": {
        "fn": compute_correlation,
        "declaration": {
            "type": "function",
            "name": "compute_correlation",
            "description": "Compute Pearson correlation between two numeric metrics. Returns coefficient, p-value, and interpretation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "metric_x": {
                        "type": "string",
                        "description": "First metric (e.g., 'avg_price', 'avg_review').",
                    },
                    "metric_y": {
                        "type": "string",
                        "description": "Second metric (e.g., 'avg_delivery_days', 'avg_freight').",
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
                "required": ["metric_x", "metric_y"],
            },
        },
    },
    "detect_anomalies": {
        "fn": detect_anomalies,
        "declaration": {
            "type": "function",
            "name": "detect_anomalies",
            "description": "Detect anomalous periods in a time-series metric using Z-score. Periods with |Z| >= threshold are flagged.",
            "parameters": {
                "type": "object",
                "properties": {
                    "metric": {
                        "type": "string",
                        "description": "Metric to analyze (e.g., 'revenue', 'order_count').",
                    },
                    "period": {
                        "type": "string",
                        "description": "Aggregation period: 'daily', 'weekly', 'monthly'. Default: 'monthly'.",
                    },
                    "threshold": {
                        "type": "number",
                        "description": "Z-score threshold for anomaly detection. Default: 2.0.",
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
                "required": ["metric"],
            },
        },
    },
    "compute_funnel": {
        "fn": compute_funnel,
        "declaration": {
            "type": "function",
            "name": "compute_funnel",
            "description": "Return the order conversion funnel: purchased → approved → shipped to carrier → delivered. Shows counts and drop-off percentages at each stage.",
            "parameters": {
                "type": "object",
                "properties": {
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
    "compute_rfm": {
        "fn": compute_rfm,
        "declaration": {
            "type": "function",
            "name": "compute_rfm",
            "description": "RFM (Recency, Frequency, Monetary) customer segmentation. Classifies customers into Champions, Loyal, At Risk, Needs Attention, and Lost segments.",
            "parameters": {
                "type": "object",
                "properties": {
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
    "compute_delivery_sla": {
        "fn": compute_delivery_sla,
        "declaration": {
            "type": "function",
            "name": "compute_delivery_sla",
            "description": "Delivery SLA analysis: on-time delivery percentage and average delivery days, optionally grouped by a dimension (state, category, seller_state, etc.).",
            "parameters": {
                "type": "object",
                "properties": {
                    "dimension": {
                        "type": "string",
                        "description": "Optional dimension to group by. If omitted, returns overall stats.",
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
    "compare_segments": {
        "fn": compare_segments,
        "declaration": {
            "type": "function",
            "name": "compare_segments",
            "description": "Head-to-head comparison of two segment values on a dimension. For example, dimension='year', segment_a='2016', segment_b='2017' compares avg_review across years. Also works for states, categories, payment types.",
            "parameters": {
                "type": "object",
                "properties": {
                    "dimension": {
                        "type": "string",
                        "description": "Dimension to compare across. Use 'year' for year-over-year, 'state' for state comparison, 'category' for categories, 'payment_type' for payment methods.",
                    },
                    "segment_a": {
                        "type": "string",
                        "description": "First segment value to compare (e.g., '2016', 'SP', 'health_beauty').",
                    },
                    "segment_b": {
                        "type": "string",
                        "description": "Second segment value to compare (e.g., '2017', 'RJ', 'electronics').",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Metrics to compare side-by-side (e.g., ['avg_review', 'on_time_pct']). Default: revenue, order_count, avg_review, on_time_pct, avg_delivery_days.",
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
                "required": ["dimension", "segment_a", "segment_b"],
            },
        },
    },
    "rank": {
        "fn": rank,
        "declaration": {
            "type": "function",
            "name": "rank",
            "description": "Rank entities on a dimension by a metric. Returns top-N or bottom-N results. Use ascending=true for bottom performers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "dimension": {
                        "type": "string",
                        "description": "Dimension to rank (e.g., 'state', 'category', 'seller_state').",
                    },
                    "metric": {
                        "type": "string",
                        "description": "Metric to rank by (e.g., 'revenue', 'on_time_pct', 'avg_review').",
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "Number of results to return. Default: 10.",
                    },
                    "ascending": {
                        "type": "boolean",
                        "description": "True for bottom-N (worst performers). Default: false (top-N).",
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
                "required": ["dimension", "metric"],
            },
        },
    },
}
