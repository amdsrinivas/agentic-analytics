/**
 * Application Entry Point
 *
 * Initializes Reveal.js, loads slides, attaches plugins,
 * and manages the presentation lifecycle.
 */

import slides from "./slides.js";
import { renderSlide } from "./renderer.js";
import NavigationPlugin from "./navigation.js";

async function init() {
    // Render all slides into DOM
    const slidesContainer = document.getElementById("slides-container");
    if (!slidesContainer) {
        console.error("No slides container found in DOM");
        return;
    }

    slides.forEach((slide) => {
        const { html, notes, id } = renderSlide(slide);
        const section = document.createElement("section");
        section.innerHTML = html;
        if (notes) {
            section.setAttribute("data-notes", notes);
        }
        if (id) {
            section.setAttribute("data-slide-id", id);
            // Support reveal.js fragment-based URL routing
            section.id = id;
        }
        slidesContainer.appendChild(section);
    });

    // Initialize plugins
    const nav = NavigationPlugin();

    // Initialize Reveal.js
    const deck = new Reveal({
        hash: true,
        history: true,
        center: false,
        transition: "slide",
        transitionSpeed: "default",
        backgroundTransition: "fade",
        controls: false,
        progress: true,
        slideNumber: false,
        keyboard: true,
        overview: true,
        touch: true,
        loop: false,
        rtl: false,
        fragments: true,
        embedded: false,
        help: true,
        showNotes: false,
        autoSlide: 0,
        autoSlideStoppable: true,
        mouseWheel: false,
        hideInactiveCursor: true,
        viewDistance: 3,
        width: 1280,
        height: 720,
        margin: 0.04,
        minScale: 0.2,
        maxScale: 2.0,
        plugins: [nav],
    });

    await deck.initialize();

    // Render Mermaid diagrams after Reveal is ready
    if (typeof mermaid !== "undefined") {
        await mermaid.run({ querySelector: ".mermaid" });
    }

    // Expose for debugging
    window.__deck = deck;

    console.log(
        `%c🎤 Agentic AI Keynote Ready %c| %c${slides.length} slides loaded`,
        "color: #4285F4; font-weight: bold;",
        "",
        "color: #a0a0a0;",
    );
}

// Boot when DOM is ready
if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
} else {
    init();
}
