"""
tools/cross_segment.py — Cross-segmentation tools.
Multi-dimensional analysis for answering "why" questions.
Answers patterns that single-dimension tools cannot: e.g.,
"Do customers in Bahia get delayed because their sellers are in São Paulo?"
"""

import math

import pandas as pd

from . import data


# ── compute_cross_segmentation ─────────────────────────────────────────
def compute_cross_segmentation(
    row_dimension, col_dimension, metrics=None, start=None, end=None
):
    """Two-dimensional pivot: rows x cols, computing metrics in each cell.

    Example: rows="state" (customer), cols="seller_state" →
    A matrix showing how SP customers experience deliveries from SP vs RJ vs BA sellers.
    """
    if metrics is None:
        metrics = ["on_time_pct", "avg_delivery_days", "order_count"]

    df = data.filter_period(data.analytics, start, end)
    row_col = data.DIMENSIONS.get(row_dimension, row_dimension)
    col_col = data.DIMENSIONS.get(col_dimension, col_dimension)

    # Compute per-cell metrics
    rows_list = []
    for (rv, cv), group in df.groupby([row_col, col_col]):
        cell = {row_dimension: rv, col_dimension: cv}
        for m in metrics:
            metric_col, metric_fn = data.METRICS[m]
            try:
                cell[m] = metric_fn(group[metric_col])
            except (KeyError, TypeError):
                cell[m] = None
        rows_list.append(cell)

    return {
        "row_dimension": row_dimension,
        "col_dimension": col_dimension,
        "metrics": metrics,
        "data": rows_list,
    }


# ── compute_distance ───────────────────────────────────────────────────
# We don't have actual lat/lng for every order (geolocation is per zip prefix),
# so we estimate cross-state distance using state-level centroids.
# This is a rough proxy for logistics complexity.

# Approximate centroids for Brazilian states (lat, lng)
_STATE_CENTROIDS = {
    "AC": (-8.77, -70.55),
    "AL": (-9.71, -36.82),
    "AP": (0.03, -51.05),
    "AM": (-3.07, -60.02),
    "BA": (-12.96, -38.51),
    "CE": (-3.72, -38.53),
    "DF": (-15.79, -47.88),
    "ES": (-19.19, -40.33),
    "GO": (-16.64, -49.25),
    "MA": (-2.55, -44.30),
    "MT": (-15.60, -56.10),
    "MS": (-20.44, -54.64),
    "MG": (-19.91, -43.93),
    "PA": (-1.45, -48.50),
    "PB": (-7.12, -34.88),
    "PR": (-25.42, -49.26),
    "PE": (-8.05, -34.88),
    "PI": (-5.09, -42.80),
    "RJ": (-22.90, -43.20),
    "RN": (-5.79, -35.20),
    "RS": (-30.03, -51.22),
    "RO": (-8.76, -63.90),
    "RR": (2.82, -60.67),
    "SC": (-27.59, -48.54),
    "SP": (-23.55, -46.63),
    "SE": (-10.91, -37.07),
    "TO": (-10.18, -48.33),
}


def _haversine_km(lat1, lng1, lat2, lng2):
    """Haversine distance in km between two lat/lng points."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlng / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def compute_distance(start=None, end=None):
    """Estimate avg distance (km) between customer and seller states per order.

    Uses state-level centroids as a rough proxy. Returns overall avg distance
    and breakdown by customer state.
    """
    df = data.filter_period(data.analytics, start, end)
    df_valid = df[df["customer_state"].notna() & df["seller_state"].notna()]

    def row_distance(r):
        cust = r["customer_state"].upper()
        sell = r["seller_state"].upper()
        if cust in _STATE_CENTROIDS and sell in _STATE_CENTROIDS:
            return _haversine_km(*_STATE_CENTROIDS[cust], *_STATE_CENTROIDS[sell])
        return None

    df_valid = df_valid.copy()
    df_valid["est_distance_km"] = df_valid.apply(row_distance, axis=1)
    overall_avg = round(df_valid["est_distance_km"].mean(), 1)

    # Breakdown by customer state
    by_state = (
        df_valid.groupby("customer_state")
        .agg(
            avg_distance_km=("est_distance_km", lambda s: round(s.mean(), 1)),
            order_count=("order_id", "nunique"),
            on_time_pct=("on_time", lambda s: round(s.mean() * 100, 1)),
        )
        .reset_index()
    )

    # Correlation: distance vs on_time
    corr = df_valid["est_distance_km"].corr(df_valid["on_time"])
    corr = round(corr, 4) if not pd.isna(corr) else None

    return {
        "overall_avg_distance_km": overall_avg,
        "correlation_distance_vs_on_time": corr,
        "by_state": by_state.to_dict(orient="records"),
    }


# ── breakdown_contribution ─────────────────────────────────────────────
def breakdown_contribution(metric, dimensions=None, start=None, end=None):
    """Estimate how much each dimension contributes to variance in a metric.

    Uses ANOVA-style decomposition: for each dimension, computes the variance
    of group means relative to the overall mean. Returns contribution percentages.
    """
    if dimensions is None:
        dimensions = ["state", "category", "payment_type", "seller_state"]

    df = data.filter_period(data.analytics, start, end)
    metric_col, _ = data.METRICS.get(metric, (None, None))
    if metric_col is None:
        return {"error": f"Unknown metric '{metric}'."}

    overall_mean = df[metric_col].mean()
    overall_var = df[metric_col].var()
    if overall_var == 0 or pd.isna(overall_var):
        return {"error": "No variance to decompose."}

    contributions = []
    for dim in dimensions:
        col = data.DIMENSIONS.get(dim, dim)
        group_means = df.groupby(col)[metric_col].mean()
        group_sizes = df.groupby(col).size()
        # Between-group variance
        between_var = sum(
            (n / len(df)) * (mu - overall_mean) ** 2
            for (_, mu), (_, n) in zip(group_means.items(), group_sizes.items())
        )
        pct = round(between_var / overall_var * 100, 1)
        contributions.append({"dimension": dim, "contribution_pct": pct})

    # Sort by contribution
    contributions.sort(key=lambda x: x["contribution_pct"], reverse=True)

    return {
        "metric": metric,
        "overall_mean": round(overall_mean, 2),
        "contributions": contributions,
    }


# ── detect_pattern ─────────────────────────────────────────────────────
def detect_pattern(metric, dimensions=None, top_n=10, start=None, end=None):
    """Find specific (dimension combination, value) pairs with abnormal metric values.

    Scans 2-way combinations of dimensions and flags segments where the metric
    deviates significantly from the overall mean. Returns top anomalies.
    """
    if dimensions is None:
        dimensions = ["state", "category", "payment_type"]

    df = data.filter_period(data.analytics, start, end)
    metric_col, _ = data.METRICS.get(metric, (None, None))
    if metric_col is None:
        return {"error": f"Unknown metric '{metric}'."}

    overall_mean = df[metric_col].mean()
    anomalies = []

    # Test all pairs of dimensions
    for i, d1 in enumerate(dimensions):
        for d2 in dimensions[i + 1 :]:
            c1 = data.DIMENSIONS.get(d1, d1)
            c2 = data.DIMENSIONS.get(d2, d2)
            grouped = df.groupby([c1, c2])[metric_col].agg(["mean", "count"])
            grouped = grouped[grouped["count"] >= 10]  # Min 10 orders

            for (v1, v2), row in grouped.iterrows():
                z = (row["mean"] - overall_mean) / (df[metric_col].std() or 1)
                if abs(z) >= 1.5:
                    anomalies.append(
                        {
                            "dimensions": {d1: str(v1), d2: str(v2)},
                            "metric_value": round(row["mean"], 2),
                            "order_count": int(row["count"]),
                            "z_score": round(z, 2),
                        }
                    )

    # Sort by absolute z-score
    anomalies.sort(key=lambda x: abs(x["z_score"]), reverse=True)
    return {
        "metric": metric,
        "overall_mean": round(overall_mean, 2),
        "anomalies_found": len(anomalies),
        "top_patterns": anomalies[:top_n],
    }


# ── Tool registry ──────────────────────────────────────────────────────
tools = {
    "compute_cross_segmentation": {
        "fn": compute_cross_segmentation,
        "declaration": {
            "type": "function",
            "name": "compute_cross_segmentation",
            "description": "Two-dimensional pivot table. Groups by row_dimension and col_dimension, computing metrics in each cell. IMPORTANT: parameter names are exactly 'row_dimension' and 'col_dimension'. Example: row_dimension='category', col_dimension='year' gives category-wise breakdowns over time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "row_dimension": {
                        "type": "string",
                        "description": "REQUIRED. Dimension for table rows. Valid values: 'state', 'category', 'year', 'payment_type', 'seller_state', 'month', 'city'. Use 'category' for product category breakdown.",
                    },
                    "col_dimension": {
                        "type": "string",
                        "description": "REQUIRED. Dimension for table columns. Valid values: 'state', 'category', 'year', 'payment_type', 'seller_state', 'month', 'city'. Use 'year' to compare across time periods.",
                    },
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Metrics to compute per cell. Default: ['on_time_pct', 'avg_delivery_days', 'order_count'].",
                    },
                    "start": {"type": "string", "description": "Optional start date."},
                    "end": {"type": "string", "description": "Optional end date."},
                },
                "required": ["row_dimension", "col_dimension"],
            },
        },
    },
    "compute_distance": {
        "fn": compute_distance,
        "declaration": {
            "type": "function",
            "name": "compute_distance",
            "description": "Estimate average distance (km) between customer and seller locations using state centroids. Computes correlation between distance and on-time delivery.",
            "parameters": {
                "type": "object",
                "properties": {
                    "start": {"type": "string", "description": "Optional start date."},
                    "end": {"type": "string", "description": "Optional end date."},
                },
                "required": [],
            },
        },
    },
    "breakdown_contribution": {
        "fn": breakdown_contribution,
        "declaration": {
            "type": "function",
            "name": "breakdown_contribution",
            "description": "Decompose the variance of a metric across dimensions. Returns the percentage of variance explained by each dimension (ANOVA-style). Answers 'What drives delays — geography, category, or payment?'",
            "parameters": {
                "type": "object",
                "properties": {
                    "metric": {
                        "type": "string",
                        "description": "Metric to decompose (e.g., 'avg_delivery_days', 'on_time_pct').",
                    },
                    "dimensions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Dimensions to test. Default: ['state', 'category', 'payment_type', 'seller_state'].",
                    },
                    "start": {"type": "string", "description": "Optional start date."},
                    "end": {"type": "string", "description": "Optional end date."},
                },
                "required": ["metric"],
            },
        },
    },
    "detect_pattern": {
        "fn": detect_pattern,
        "declaration": {
            "type": "function",
            "name": "detect_pattern",
            "description": "Scan all 2-way dimension combinations to find segments with abnormally high or low metric values. Returns top anomalies sorted by Z-score. Use when the user asks 'are there any unusual patterns?'",
            "parameters": {
                "type": "object",
                "properties": {
                    "metric": {
                        "type": "string",
                        "description": "Metric to scan for patterns (e.g., 'avg_delivery_days', 'avg_review').",
                    },
                    "dimensions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Dimensions to scan. Default: ['state', 'category', 'payment_type'].",
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "Number of top anomalies to return. Default: 10.",
                    },
                    "start": {"type": "string", "description": "Optional start date."},
                    "end": {"type": "string", "description": "Optional end date."},
                },
                "required": ["metric"],
            },
        },
    },
}
