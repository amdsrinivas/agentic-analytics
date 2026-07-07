/**
 * Slide 14 — SE: Predictability
 */
export default {
    id: "se-predictability",
    title: "Predictability : A production must",
    subtitle: "Deterministic where it matters. Creative where it counts.",
    layout: "cards",
    notes: "Agents are non-deterministic by nature. Constrain non-determinism to the reasoning layer only. Everything else — tools, validation, prompts — must be deterministic and versioned.",
    content: {
        cards: [
            {
                icon: "🔒",
                title: "Deterministic tools",
                text: "Same input → same output. Tools are pure functions. No side effects without audit trail.",
            },
            {
                icon: "📋",
                title: "Typed tool contracts",
                text: "Every tool has a JSON Schema declaration. Validation happens before calling and before returning.",
            },
            {
                icon: "📝",
                title: "Versioned system prompt",
                text: "The system prompt is a versioned artifact. Changes go through review, not ad-hoc edits in the console.",
            },
            {
                icon: "🧪",
                title: "Golden test sets",
                text: "Run agent against known questions. Assert on tool selection, output structure, and token usage.",
            },
        ],
    },
};
