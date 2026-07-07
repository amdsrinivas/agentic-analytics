/**
 * Slide 19 — Computation Tools
 */
export default {
    id: "computation-tools",
    title: "Computation Tools",
    subtitle: "Agents reason. Tools compute. Never the other way.",
    layout: "cards",
    notes: "Each computation tool is a deterministic function with typed inputs and structured outputs. The agent interprets results — it never touches the math.",
    content: {
        cards: [
            {
                icon: "📈",
                title: "compute_trend",
                text: "Time-series aggregation (daily/weekly/monthly) on any metric. Agent spots patterns.",
            },
            {
                icon: "📊",
                title: "compute_segmentation",
                text: "Group by any dimension (state, category, payment_type) with multiple metrics. Sorted, ready to read.",
            },
            {
                icon: "🔗",
                title: "compute_correlation",
                text: "Pearson r + p-value between any two metrics. Agent decides if it matters.",
            },
            {
                icon: "⚠️",
                title: "detect_anomalies",
                text: "Z-score based anomaly detection on time-series. Returns flagged periods with deviation magnitude.",
            },
            {
                icon: "🔄",
                title: "compute_funnel",
                text: "Order conversion: purchased → approved → shipped → delivered. Drop-off at each stage.",
            },
            {
                icon: "👥",
                title: "compute_rfm",
                text: "Recency-Frequency-Monetary segmentation. Classifies customers into Champions, Loyal, At Risk, Lost.",
            },
            {
                icon: "🚚",
                title: "compute_delivery_sla",
                text: "On-time % and avg delivery days, optionally sliced by any dimension.",
            },
            {
                icon: "⚖️",
                title: "compare_segments + rank",
                text: "Head-to-head segment comparison with delta %. Top-N / bottom-N ranking on any metric.",
            },
        ],
        columns: 1,
    },
};
