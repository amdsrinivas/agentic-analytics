/**
 * Navigation Plugin for Reveal.js
 *
 * Adds custom keyboard shortcuts and slide counter overlay.
 * Works alongside Reveal.js's built-in navigation.
 */

const NavigationPlugin = () => {
    let slideJump = null;
    let revealRef = null;

    /**
     * Update the slide counter display
     */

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

            // Listen to slide changes
            reveal.on("slidechanged", () => {
                updateJumpSelect();
            });

            reveal.on("ready", () => {
                buildJumpOptions();
                updateJumpSelect();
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
