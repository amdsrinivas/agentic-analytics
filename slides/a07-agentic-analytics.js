/**
 * Slide 07 — The Bottleneck
 */
export default {
    id: "analytics-bottleneck",
    title: "The process does not change",
    subtitle: "But the solution space is bounded",
    layout: "cards",
    notes: "Walk through each card. Left side: what's stable. Right side: why it's still broken. The pipeline is the only variable, and it's entirely manual.",
    content: {
        cards: [
            {
                icon: "🗄️",
                title: "Data sources are fixed",
                text: "Same databases, same tables, same schemas. The infrastructure doesn't change.",
            },
            {
                icon: "🔧",
                title: "Pipeline must be rebuilt each time",
                text: "Every new business question triggers a new analyst cycle. No reuse. No automation.",
            },
            {
                icon: "📐",
                title: "Techniques are well-known",
                text: "Correlation, anomalies, regression, clustering — the math hasn't changed in decades.",
            },
            {
                icon: "📊",
                title: "Dashboards and validation are manual",
                text: "Each insight needs a new dashboard. Every dashboard needs a human to validate it.",
            },
        ],
    },
};
