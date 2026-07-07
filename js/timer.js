/**
 * Presenter Timer Plugin for Reveal.js
 *
 * Manual timer — you control start/stop.
 * - Press T to show + start
 * - Press P to pause / resume
 * - Press R to reset
 */

const TimerPlugin = () => {
    let startTime = null;
    let elapsedMs = 0;
    let running = false;
    let intervalId = null;
    let visible = false;

    const el = document.createElement("div");
    el.className = "presenter-timer";
    el.innerHTML = `<span class="timer-label">⏱ </span><span class="elapsed">00:00:00</span>`;
    el.setAttribute("aria-label", "Presenter timer");
    el.setAttribute("role", "timer");

    function pad(n) {
        return String(n).padStart(2, "0");
    }

    function format(ms) {
        const totalSec = Math.floor(ms / 1000);
        const h = Math.floor(totalSec / 3600);
        const m = Math.floor((totalSec % 3600) / 60);
        const s = totalSec % 60;
        return `${pad(h)}:${pad(m)}:${pad(s)}`;
    }

    function update() {
        if (!running || !startTime) return;
        const now = Date.now();
        elapsedMs = now - startTime;
        el.querySelector(".elapsed").textContent = format(elapsedMs);
    }

    function start() {
        if (running) return;
        startTime = Date.now() - elapsedMs;
        running = true;
        intervalId = setInterval(update, 200);
        el.classList.add("running");
        el.classList.remove("paused");
    }

    function pause() {
        if (!running) return;
        stop();
        el.classList.add("paused");
        el.classList.remove("running");
    }

    function stop() {
        running = false;
        if (intervalId) {
            clearInterval(intervalId);
            intervalId = null;
        }
    }

    function reset() {
        stop();
        elapsedMs = 0;
        startTime = null;
        el.querySelector(".elapsed").textContent = "00:00:00";
        el.classList.remove("running", "paused");
    }

    function toggle() {
        visible = !visible;
        el.classList.toggle("visible", visible);
        // Auto-start on first reveal
        if (visible && !running && elapsedMs === 0) {
            start();
        }
    }

    function togglePlayPause() {
        if (!visible) return;
        if (running) {
            pause();
        } else {
            start();
        }
    }

    function show() {
        visible = true;
        el.classList.add("visible");
    }

    function hide() {
        visible = false;
        el.classList.remove("visible");
    }

    return {
        id: "presenter-timer",

        init() {
            document.body.appendChild(el);
            // Manual timer — does NOT auto-start
        },

        getElapsed() {
            return format(elapsedMs);
        },

        getElapsedMs() {
            return elapsedMs;
        },

        isRunning() {
            return running;
        },

        start,
        pause,
        stop,
        reset,
        toggle,
        togglePlayPause,
        show,
        hide,

        destroy() {
            stop();
            el.remove();
        },
    };
};

export default TimerPlugin;
