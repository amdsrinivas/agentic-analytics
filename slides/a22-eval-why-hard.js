/**
 * Slide 22 — Evaluation: Why It's Hard
 */
export default {
    id: "eval-why-hard",
    title: "Evaluating Agents is Hard",
    subtitle:
        "Accuracy is the floor. Efficiency, trajectory, and consistency are the ceiling.",
    layout: "cards",
    notes: "An agent can be right for wrong reasons, or use 10x the resources needed. Our eval should measure: did it pick the right tools? Did it call them in the right order? Did it synthesize correctly?",
    content: {
        cards: [
            {
                icon: "🎯",
                title: "Output quality",
                text: "Is the final answer correct? Did the agent answer the actual question asked?",
            },
            {
                icon: "🛤️",
                title: "Trajectory quality",
                text: "Did it pick the right tools? Right order? Efficient path? Or did it wander?",
            },
            {
                icon: "💰",
                title: "Cost efficiency",
                text: "How many tokens? How many tool calls per question? Is it improving over iterations?",
            },
            {
                icon: "🔁",
                title: "Consistency",
                text: "Same question 10 times → same quality of answer? Same tool path? Or random walk?",
            },
        ],
    },
};
