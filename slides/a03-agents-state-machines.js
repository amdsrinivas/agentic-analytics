/**
 * Slide 03 — What is an Agent
 */
export default {
    id: "what-is-agent",
    title: "What is an Agent?",
    subtitle: "An orchestration engine between the user and the LLM",
    layout: "cards",
    notes: "Keep it simple. An agent is not magic — it's an orchestration layer. The LLM is the brain, tools are the senses and muscles, instructions are the schooling.",
    content: {
        cards: [
            {
                icon: "🧠",
                title: "Model",
                text: "The brain. An agent doesn't care who provides the intelligence — it just needs the next instruction.",
            },
            {
                icon: "📋",
                title: "System Prompt",
                text: "The schooling. Purpose, persona, do's and don'ts. How the model behaves.",
            },
            {
                icon: "🔧",
                title: "Tools",
                text: "Senses and muscles. Tools let the agent perceive the environment and act on it.",
            },
            {
                icon: "🔄",
                title: "The Loop",
                text: "Accept input → call model → execute tools → repeat. That's the entire agent.",
            },
        ],
    },
};
