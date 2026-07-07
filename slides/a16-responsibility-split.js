/**
 * Slide 16 — Responsibility Split
 */
export default {
    id: "responsibility-split",
    title: "Clear Distribution of Responsibilities",
    subtitle: '"You do not compute. You reason."',
    layout: "cards",
    notes: "This is the system prompt's first rule. The model reasons about questions, chooses tools, interprets results. Tools run deterministic computations. Never let the model do math. Never let tools make decisions.",
    content: {
        cards: [
            {
                icon: "🧠",
                title: "Model: Reasoning",
                text: "What is the user asking? Which tools are needed? What does the result mean for the business?",
            },
            {
                icon: "⚙️",
                title: "Tools: Computation",
                text: "Run queries, calculate correlations, detect anomalies. Deterministic, verifiable, typed. Same input = same output.",
            },
            {
                icon: "🚫",
                title: "Model never computes",
                text: "No math, no SQL, no data transformations. That's what tools are for. The model only interprets.",
            },
            {
                icon: "🚫",
                title: "Tools never decide",
                text: "Tools return structured results. They don't interpret significance. The model owns the insight.",
            },
        ],
    },
};
