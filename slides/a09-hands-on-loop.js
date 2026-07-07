/**
 * Slide 09 — Hands-on 1: Build the Loop
 */
export default {
  id: "hands-on-loop",
  title: "Hands-on: Build the Agentic Loop",
  subtitle: "Using the Gemini Interactions API",
  layout: "demo",
  notes: "Switch to notebook. Build: model config → tool declaration → message loop → finish_reason routing. ~25 min.",
  content: {
    description: "We'll build the core agent loop from scratch: initialize Gemini with tools, send a user message, route on finish_reason, execute tools, and loop until the model says stop.",
  },
};
