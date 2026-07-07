/**
 * Slide 18 — Semantic Layer: Exploration Tools
 */
export default {
    id: "semantic-exploration",
    title: "Exploration Tools",
    subtitle: "Data is never returned to the agent. Only described.",
    layout: "cards",
    notes: "Each exploration tool describes the shape of data — schemas, distributions, summaries. No raw rows ever enter the model's context. This is the safety boundary and the performance optimization.",
    content: {
        cards: [
            {
                icon: "📋",
                title: "describe_dataset",
                text: "Row counts, date range, unique customers/sellers/products, total revenue — the 30-second health check.",
            },
            {
                icon: "📊",
                title: "describe_column",
                text: "Data type, null %, top 5 values, min/max/mean/median. Agent understands data shape without seeing data.",
            },
            {
                icon: "🏷️",
                title: "describe_category",
                text: "Orders, revenue, avg review, top states per category. Drills down without exposing rows.",
            },
            {
                icon: "🗺️",
                title: "describe_customer_segment",
                text: "State or city-level: order count, revenue, delivery performance, top categories, payment types.",
            },
            {
                icon: "🏪",
                title: "describe_seller",
                text: "Per-seller: location, revenue, avg price/freight, review score, delivery SLA, top categories.",
            },
            {
                icon: "🔍",
                title: "list_dimensions + list_metrics",
                text: "Catalog of slicable dimensions and computable metrics. Agent discovers its own capabilities.",
            },
        ],
        columns: 1,
    },
};
