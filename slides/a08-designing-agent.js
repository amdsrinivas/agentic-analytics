/**
 * Slide 08 — Designing an Analytics Agent
 */
export default {
    id: "designing-agent",
    title: "Designing an Analytics Agent",
    subtitle: "User asks. Agent reasons. Tools compute. Data stays put.",
    layout: "image",
    notes: "Walk through the architecture. The agent runtime is the bridge between the user and the data. The model never touches raw data — it only sees tool results. This is the security boundary.",
    content: {
        src: "assets/agentic-analytics-design.png",
        alt: "Agentic Analytics Architecture",
    },
};
