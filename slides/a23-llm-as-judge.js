/**
 * Slide 23 — LLM as Judge
 */
export default {
    id: "llm-as-judge",
    title: "LLM-as-Judge & Feedback Loops",
    subtitle: "Let a second model score the agent's trajectory",
    layout: "cards",
    notes: "Two ideas. LLM-as-Judge: a separate model scores the full trace — tool choice, reasoning quality, output correctness. Feedback loops: eval results feed back into system prompt and tool design.",
    content: {
        cards: [
            {
                icon: "⚖️",
                title: "LLM as Judge",
                text: "A separate model scores the agent's trajectory: tool selection quality, reasoning steps, output correctness. Scales better than human eval.",
            },
            {
                icon: "🔄",
                title: "Feedback loops",
                text: "Eval results feed back into system prompt engineering and tool design. Every failure is a training example.",
            },
            {
                icon: "📊",
                title: "Golden question sets",
                text: "Curated 50+ questions with expected tool sequences and output ranges. Run on every prompt or tool change.",
            },
            {
                icon: "🚨",
                title: "Production monitoring",
                text: "Success rate below threshold? Token usage spiking? Alert. Treat evals like production observability.",
            },
        ],
    },
};
