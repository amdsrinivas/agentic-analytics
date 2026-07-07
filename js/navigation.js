/**
 * Navigation Plugin for Reveal.js
 *
 * Adds custom keyboard shortcuts and slide counter overlay.
 * Works alongside Reveal.js's built-in navigation.
 */

const NavigationPlugin = () => {
    let timerPlugin = null;
    let notesOverlay = null;
    let notesVisible = false;
    let slideJump = null;
    let revealRef = null;

    /**
     * Update the slide counter display
     */
    /**
     * Toggle presenter notes overlay.
     * Reveal.js has built-in speaker notes, but we add a simple overlay
     * for presenter notes shown directly on the slide.
     */
    function toggleNotes() {
        notesVisible = !notesVisible;
        if (notesOverlay) {
            notesOverlay.classList.toggle("visible", notesVisible);
        }
        updateNotesContent();
    }

    /**
     * Update notes overlay content to current slide's notes.
     */
    function updateNotesContent() {
        if (!notesOverlay || !notesVisible || !revealRef) return;

        // Reveal.js stores notes in data-notes attribute
        const currentSlide = revealRef.getCurrentSlide();
        if (currentSlide) {
            const notes = currentSlide.getAttribute("data-notes") || "";
            notesOverlay.querySelector(".notes-content").textContent = notes;
        }
    }

    return {
        id: "custom-navigation",

        init(reveal) {
            revealRef = reveal;

            // Create bottom navigation bar (prev + dropdown + next)
            const navBar = document.createElement("div");
            navBar.className = "slide-navbar";

            const prevBtn = document.createElement("button");
            prevBtn.className = "slide-nav-btn";
            prevBtn.innerHTML = "&#9664;";
            prevBtn.setAttribute("aria-label", "Previous slide");
            prevBtn.addEventListener(
                "click",
                () => revealRef && revealRef.prev(),
            );

            slideJump = document.createElement("select");
            slideJump.className = "slide-jump";
            slideJump.setAttribute("aria-label", "Jump to slide");

            const nextBtn = document.createElement("button");
            nextBtn.className = "slide-nav-btn";
            nextBtn.innerHTML = "&#9654;";
            nextBtn.setAttribute("aria-label", "Next slide");
            nextBtn.addEventListener(
                "click",
                () => revealRef && revealRef.next(),
            );

            navBar.appendChild(prevBtn);
            navBar.appendChild(slideJump);
            navBar.appendChild(nextBtn);
            document.body.appendChild(navBar);

            slideJump.addEventListener("change", () => {
                const idx = parseInt(slideJump.value, 10);
                if (!isNaN(idx) && revealRef) {
                    revealRef.slide(idx, 0, 0);
                }
            });

            // Prevent arrow keys from bubbling when dropdown is focused
            slideJump.addEventListener("keydown", (e) => {
                if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
                    e.stopPropagation();
                }
            });

            // Create presenter notes overlay
            notesOverlay = document.createElement("div");
            notesOverlay.className = "presenter-notes-overlay";
            notesOverlay.innerHTML = `
        <div class="notes-label">🎤 Presenter Notes</div>
        <div class="notes-content"></div>`;
            document.body.appendChild(notesOverlay);

            // Listen to slide changes
            reveal.on("slidechanged", () => {
                updateJumpSelect();
                updateNotesContent();
            });

            reveal.on("ready", () => {
                buildJumpOptions();
                updateJumpSelect();
            });

            // Keyboard shortcuts
            document.addEventListener("keydown", (e) => {
                // Toggle timer: T (show + start)
                if (e.key === "t" || e.key === "T") {
                    if (
                        document.activeElement &&
                        document.activeElement.tagName === "INPUT"
                    )
                        return;
                    if (timerPlugin) {
                        timerPlugin.toggle();
                    }
                }

                // Pause / Resume timer: Q
                if (e.key === "q" || e.key === "Q") {
                    if (
                        document.activeElement &&
                        document.activeElement.tagName === "INPUT"
                    )
                        return;
                    if (timerPlugin) {
                        timerPlugin.togglePlayPause();
                    }
                }

                // Reset timer: R
                if (e.key === "r" || e.key === "R") {
                    if (
                        document.activeElement &&
                        document.activeElement.tagName === "INPUT"
                    )
                        return;
                    if (timerPlugin) {
                        timerPlugin.reset();
                    }
                }

                // Toggle presenter notes: N
                if (e.key === "n" || e.key === "N") {
                    if (
                        document.activeElement &&
                        document.activeElement.tagName === "INPUT"
                    )
                        return;
                    toggleNotes();
                }
            });

            // Swipe support (touch)
            let touchStartX = 0;
            let touchStartY = 0;

            document.addEventListener(
                "touchstart",
                (e) => {
                    touchStartX = e.touches[0].clientX;
                    touchStartY = e.touches[0].clientY;
                },
                { passive: true },
            );

            document.addEventListener("touchend", (e) => {
                const dx = e.changedTouches[0].clientX - touchStartX;
                const dy = e.changedTouches[0].clientY - touchStartY;

                // Only trigger if horizontal swipe is dominant
                if (Math.abs(dx) > Math.abs(dy) && Math.abs(dx) > 50) {
                    if (dx < 0) {
                        reveal.next();
                    } else {
                        reveal.prev();
                    }
                }
            });
        },

        /** Register the timer plugin for keyboard integration */
        setTimer(plugin) {
            timerPlugin = plugin;
        },

        toggleNotes,
        updateJumpSelect,
    };

    /**
     * Update the jump dropdown to reflect current slide
     */
    function updateJumpSelect() {
        if (!slideJump || !revealRef) return;
        const indices = revealRef.getIndices();
        slideJump.value = indices.h;
    }

    /**
     * Build the jump dropdown options from all slide sections
     */
    function buildJumpOptions() {
        if (!slideJump || !revealRef) return;
        const slides = revealRef.getSlides();
        slideJump.innerHTML = "";
        slides.forEach((section, i) => {
            const h = section.querySelector("h1, h2");
            const title = h ? h.textContent.trim() : `Slide ${i + 1}`;
            // Truncate long titles
            const short = title.length > 45 ? title.slice(0, 42) + "…" : title;
            const opt = document.createElement("option");
            opt.value = i;
            opt.textContent = `${i + 1}. ${short}`;
            slideJump.appendChild(opt);
        });
    }
};

export default NavigationPlugin;
