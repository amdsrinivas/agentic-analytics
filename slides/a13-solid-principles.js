/**
 * Slide 14 — SOLID Principles in Agentic Engineering
 */
export default {
    id: "solid-principles",
    title: "SOLID Principles for Agent Systems",
    subtitle: "The same patterns that scaled software now scale agents",
    layout: "cards",
    notes: "Walk through each. SRP: our tools already do this. OCP: adding a tool never changes the loop. LSP: swap tool implementations, same declaration. ISP: don't make monolithic tools. DIP: the agent depends on declarations, not implementations.",
    content: {
        columns: 1,
        cards: [
            {
                icon: "1️⃣",
                title: "SRP — Single Responsibility",
                text: "Each tool does exactly one analytical operation. The agent does exactly one thing: reason. describe_dataset describes. compute_correlation correlates. Never both.",
            },
            {
                icon: "2️⃣",
                title: "OCP — Open/Closed",
                text: "The tool registry is open for extension. New tools slot in without touching the agent loop or existing tools.",
            },
            {
                icon: "3️⃣",
                title: "LSP — Liskov Substitution",
                text: "Swap any tool implementation behind the same function declaration. The agent won't notice. Enables iteration.",
            },
            {
                icon: "4️⃣",
                title: "ISP — Interface Segregation",
                text: "Tools expose only relevant parameters. The model picks exactly what it needs without wading through irrelevant options.",
            },
            {
                icon: "5️⃣",
                title: "DIP — Dependency Inversion",
                text: "The agent depends on tool declarations (abstract contracts), never on implementations (Python code). The declaration is the abstraction.",
            },
        ],
    },
};
