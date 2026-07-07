/**
 * Slide 12 — Text-to-SQL Pitfalls
 */
export default {
    id: "text-to-sql-pitfalls",
    title: "The Text-to-SQL Trap",
    subtitle:
        "Giving an agent raw database access is dangerous and most of the time useless.",
    layout: "cards",
    notes: "Quick. 5 min. Map each pitfall to our solution: typed tool declarations instead of raw SQL. The agent never writes a query — it calls a function.",
    content: {
        cards: [
            {
                icon: "💥",
                title: "Schema hallucination",
                text: "Model invents column names and table structures it has never seen.",
            },
            {
                icon: "🐌",
                title: "Performance disasters",
                text: "No LIMIT, no index awareness, Cartesian joins on 100K rows.",
            },
            {
                icon: "🔓",
                title: "Security nightmare",
                text: "Agent writing raw SQL = arbitrary data access with no guardrails.",
            },
            {
                icon: "🔁",
                title: "Non-deterministic results",
                text: "Same question 3×, three different SQL queries, three different answers.",
            },
            {
                icon: "🧠",
                title: "Our approach: tools, not queries",
                text: "Every analytical operation is a typed function. The agent calls tools. Tools run the computation.",
            },
        ],
        columns: 1,
    },
};
