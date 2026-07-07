/**
 * Slide 04 — The Agent Loop (Sequence)
 */
export default {
    id: "agent-loop-flow",
    title: "The Agent Loop",
    subtitle: "Keep running until the model says stop",
    layout: "mermaid",
    notes: "Compact sequence diagram. One tool cycle shown. The loop repeats until finish_reason is 'stop'.",
    content: {
        mermaid: `sequenceDiagram
    participant U as 👤 User
    participant A as 🤖 Agent
    participant M as 🧠 Model
    participant T as 🔧 Tool

    U->>A: Send message
    A->>M: Relay with system-prompt + tools + history
    loop Until stop
        M-->>A: tool_calls
        A->>T: Execute tool
        T-->>A: Result
        A->>M: Send result
    end
    M-->>A: stop
    A->>U: Final answer`,
    },
};
