/**
 * Slide Renderer
 *
 * Converts slide data objects into HTML strings.
 * Each layout type has its own rendering function.
 */

let _mermaidId = 0;

/**
 * Escape HTML entities
 */
function esc(s) {
    if (!s) return "";
    return String(s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

/**
 * Render a Mermaid diagram block.
 */
function renderMermaid(code) {
    const id = "mermaid-" + ++_mermaidId;
    return `<div class="mermaid-diagram" id="${id}"><pre class="mermaid">${esc(code)}</pre></div>`;
}

/**
 * Minimal syntax highlighting for code blocks.
 * Highlights keywords, strings, comments, numbers.
 */
function highlightCode(code, lang = "") {
    const escaped = esc(code);

    // Common keywords across languages
    const keywords = [
        "import",
        "export",
        "from",
        "const",
        "let",
        "var",
        "function",
        "return",
        "class",
        "extends",
        "async",
        "await",
        "if",
        "else",
        "for",
        "while",
        "do",
        "switch",
        "case",
        "break",
        "continue",
        "try",
        "catch",
        "throw",
        "new",
        "this",
        "super",
        "true",
        "false",
        "null",
        "undefined",
        "def",
        "self",
        "None",
        "True",
        "False",
        "and",
        "or",
        "not",
        "in",
        "is",
        "lambda",
        "yield",
        "raise",
        "with",
        "as",
        "pass",
        "finally",
        "except",
    ];

    let html = escaped;

    // Highlight strings (single and double quoted)
    html = html.replace(
        /(["'`])(?:(?!\1).)*?\1/g,
        (m) => `<span class="hljs-string">${m}</span>`,
    );

    // Highlight comments (// and #)
    html = html.replace(
        /(\/\/.*$|#.*$)/gm,
        (m) => `<span class="hljs-comment">${m}</span>`,
    );

    // Highlight keywords
    const kwPattern = new RegExp(`\\b(${keywords.join("|")})\\b`, "g");
    html = html.replace(
        kwPattern,
        (m) => `<span class="hljs-keyword">${m}</span>`,
    );

    // Highlight numbers
    html = html.replace(
        /\b(\d+\.?\d*)\b/g,
        (m) => `<span class="hljs-number">${m}</span>`,
    );

    // Highlight function calls (word followed by parenthesis)
    html = html.replace(/\b([a-zA-Z_]\w*)(\()/g, (_, name, paren) => {
        if (keywords.includes(name)) return `${name}${paren}`;
        return `<span class="hljs-function">${name}</span>${paren}`;
    });

    return html;
}

/**
 * Recursively process template string interpolations.
 * Supports {{variable}} syntax referencing content object properties.
 */
function tpl(template, data = {}) {
    if (typeof template !== "string") return template;
    return template.replace(/\{\{(\w+)\}\}/g, (_, key) => {
        return data[key] !== undefined ? esc(String(data[key])) : `{{${key}}}`;
    });
}

/**
 * Render an architecture diagram from a definition.
 *
 * Definition format:
 * {
 *   type: "architecture",
 *   nodes: [{ id, label, style, x, y, w, h }],
 *   edges: [{ from, to, label }],
 *   width, height
 * }
 */
function renderArchDiagram(def) {
    const { nodes = [], edges = [], width = 800, height = 300 } = def;
    const margin = 20;

    let svg = `<svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg">`;

    // Arrow marker definition
    svg += `
    <defs>
      <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="10" refY="3.5" orient="auto">
        <polygon points="0 0, 10 3.5, 0 7" fill="#4285F4" />
      </marker>
    </defs>`;

    // Draw edges
    for (const edge of edges) {
        const from = nodes.find((n) => n.id === edge.from);
        const to = nodes.find((n) => n.id === edge.to);
        if (!from || !to) continue;
        const x1 = (from.x || 0) + (from.w || 120) / 2;
        const y1 = (from.y || 0) + (from.h || 48) / 2;
        const x2 = (to.x || 0) + (to.w || 120) / 2;
        const y2 = (to.y || 0) + (to.h || 48) / 2;
        svg += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" marker-end="url(#arrowhead)" />`;
        if (edge.label) {
            const mx = (x1 + x2) / 2;
            const my = (y1 + y2) / 2 - 8;
            svg += `<text x="${mx}" y="${my}" text-anchor="middle" font-size="11" fill="#a0a0a0">${esc(edge.label)}</text>`;
        }
    }

    // Draw nodes
    for (const node of nodes) {
        const x = node.x || 0;
        const y = node.y || 0;
        const w = node.w || 120;
        const h = node.h || 48;
        const cls = node.style === "accent" ? ' class="accent"' : "";
        svg += `<rect x="${x}" y="${y}" width="${w}" height="${h}"${cls} />`;
        svg += `<text x="${x + w / 2}" y="${y + h / 2}" text-anchor="middle" dominant-baseline="central">${esc(node.label)}</text>`;
    }

    svg += "</svg>";
    return svg;
}

/**
 * Render a flowchart from a definition.
 */
function renderFlowchart(def) {
    return renderArchDiagram(def); // Same rendering, different semantics
}

/**
 * Render a sequence diagram.
 */
function renderSequenceDiagram(def) {
    const { steps = [] } = def;
    let html = '<div class="seq-diagram">';

    for (const step of steps) {
        const fromClass = step.fromType === "agent" ? " seq-actor--agent" : "";
        const toClass = step.toType === "agent" ? " seq-actor--agent" : "";
        html += `
      <div class="seq-row">
        <span class="seq-actor${fromClass}">${esc(step.from)}</span>
        <span class="seq-arrow">→</span>
        <span class="seq-label">${esc(step.label || "")}</span>
        <span class="seq-arrow">→</span>
        <span class="seq-actor${toClass}">${esc(step.to)}</span>
      </div>`;
    }

    html += "</div>";
    return html;
}

/**
 * Render a timeline.
 */
function renderTimeline(items = []) {
    let html = '<div class="timeline">';
    for (const item of items) {
        html += `
      <div class="timeline-item">
        <div class="timeline-title">${esc(item.title)}</div>
        <div class="timeline-desc">${esc(item.desc || "")}</div>
      </div>`;
    }
    html += "</div>";
    return html;
}

/**
 * Render a code block.
 */
function renderCodeBlock(def) {
    const { code, lang = "", filename = "" } = def;
    const highlighted = highlightCode(code, lang);
    const headerHtml = filename
        ? `<div class="code-header"><span>${esc(filename)}</span><span>${esc(lang)}</span></div>`
        : "";

    return `
    <div class="code-block">
      ${headerHtml}
      <div class="code-body">
        <pre><code>${highlighted}</code></pre>
      </div>
    </div>`;
}

/**
 * Main render function: converts a slide object into an HTML section element.
 */
function renderSlide(slide) {
    const { id, title, subtitle, layout, content = {}, notes } = slide;
    let inner = "";

    switch (layout) {
        // ---- Title Slide ----
        case "title":
            inner = `
        <div style="text-align:center;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:var(--space-6);">
          ${content.tag ? `<span class="tag">${esc(content.tag)}</span>` : ""}
          <h1>${title}</h1>
          ${subtitle ? `<h3 style="font-size:var(--text-2xl);color:var(--color-text-secondary);font-weight:400;">${esc(subtitle)}</h3>` : ""}
          ${content.author ? `<p style="color:var(--color-text-muted);">${esc(content.author)}</p>` : ""}
          ${content.affiliation ? `<p style="color:var(--color-text-muted);font-size:var(--text-base);">${esc(content.affiliation)}</p>` : ""}
          ${content.event ? `<p class="text-muted" style="font-size:var(--text-base);">${esc(content.event)}</p>` : ""}
        </div>`;
            break;

        // ---- Two-Column ----
        case "two-column":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        <div class="two-col">
          <div>
            ${content.left || ""}
          </div>
          <div>
            ${content.right || ""}
          </div>
        </div>`;
            break;

        // ---- Comparison ----
        case "comparison":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        <table class="comparison-table">
          <thead>
            <tr>
              ${(content.headers || []).map((h) => `<th>${esc(h)}</th>`).join("")}
            </tr>
          </thead>
          <tbody>
            ${(content.rows || [])
                .map(
                    (row) => `
              <tr>
                ${row
                    .map((cell, i) => {
                        let cls = "";
                        if (
                            content.highlightCol !== undefined &&
                            i === content.highlightCol
                        )
                            cls = " new-way";
                        return `<td class="${cls}">${cell}</td>`;
                    })
                    .join("")}
              </tr>
            `,
                )
                .join("")}
          </tbody>
        </table>`;
            break;

        // ---- Architecture Diagram ----
        case "architecture":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        <div class="arch-diagram">
          ${content.diagram ? renderArchDiagram(content.diagram) : content.html || ""}
        </div>`;
            break;

        // ---- Flowchart ----
        case "flowchart":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        <div class="flow-container">
          ${content.diagram ? renderFlowchart(content.diagram) : content.html || ""}
        </div>`;
            break;

        // ---- Sequence Diagram ----
        case "sequence":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        ${content.steps ? renderSequenceDiagram(content) : content.html || ""}`;
            break;

        // ---- Timeline ----
        case "timeline":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        ${content.items ? renderTimeline(content.items) : content.html || ""}`;
            break;

        // ---- Code ----
        case "code":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        ${renderCodeBlock(content)}`;
            break;

        // ---- Quote ----
        case "quote":
            inner = `
        <div class="quote-slide">
          ${title ? `<h2>${title}</h2>` : ""}
          <blockquote>${content.quote || ""}</blockquote>
          ${content.attribution ? `<p class="attribution">— ${esc(content.attribution)}</p>` : ""}
        </div>`;
            break;

        // ---- Question ----
        case "question":
            inner = `
        <div style="display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:var(--space-6);">
          <div style="font-size:4rem;color:var(--color-accent);">?</div>
          <h2>${title}</h2>
          ${subtitle ? `<p style="font-size:var(--text-xl);color:var(--color-text-secondary);">${esc(subtitle)}</p>` : ""}
        </div>`;
            break;

        // ---- Demo ----
        case "demo":
            inner = `
        <div class="demo-slide">
          <div class="demo-box">
            <div class="demo-icon">💻</div>
            <h2 class="demo-title">${title}</h2>
            ${subtitle ? `<div class="demo-subtitle">${esc(subtitle)}</div>` : ""}
            ${content.description ? `<p style="color:var(--color-text-secondary);max-width:600px;text-align:center;">${esc(content.description)}</p>` : ""}
          </div>
        </div>`;
            break;

        // ---- Discussion ----
        case "discussion":
            inner = `
        <div class="discussion-slide" style="width:100%;">
          <div class="question-icon">💬</div>
          <h2>${title}</h2>
          ${
              content.questions
                  ? `
            <ul class="questions">
              ${content.questions.map((q) => `<li>${esc(q)}</li>`).join("")}
            </ul>
          `
                  : ""
          }
          ${subtitle ? `<p style="color:var(--color-text-muted);margin-top:var(--space-4);">${esc(subtitle)}</p>` : ""}
        </div>`;
            break;

        // ---- Summary ----
        case "summary":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        <div class="summary-grid${Number(content.columns) === 1 ? " summary-grid--single" : ""}">
          ${(content.points || [])
              .map(
                  (p, i) => `
            <div class="summary-item">
              <span class="num">${String(i + 1).padStart(2, "0")}</span>
              <span class="text">${p}</span>
            </div>
          `,
              )
              .join("")}
        </div>`;
            break;

        // ---- Pipeline ----
        case "pipeline": {
            const rows = content.rows || [content.steps || []];
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        <div class="pipeline-stack">`;
            rows.forEach((steps, ri) => {
                inner += `<div class="pipeline-row">${ri > 0 ? '<span class="pipeline-down">↓</span>' : ""}<div class="pipeline">`;
                steps.forEach((step, i) => {
                    inner += `
            <div class="pipe-step">
              <div class="box ${step.accent ? "box--accent" : ""}">
                ${step.icon ? `<span>${esc(step.icon)}</span>` : ""}
                <span>${esc(step.label)}</span>
              </div>
              ${i < steps.length - 1 ? '<span class="arrow">→</span>' : ""}
            </div>`;
                });
                inner += `</div></div>`;
            });
            inner += `</div>`;
            break;
        }

        // ---- Three-Column ----
        case "three-column":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        <div class="three-col">
          ${(content.columns || [])
              .map(
                  (col) => `
            <div class="card">
              ${col.icon ? `<div style="font-size:2rem;margin-bottom:var(--space-3);">${esc(col.icon)}</div>` : ""}
              <h3 style="font-size:var(--text-lg);margin-bottom:var(--space-2);color:var(--color-text-primary);">${esc(col.title || "")}</h3>
              <p style="font-size:var(--text-sm);color:var(--color-text-secondary);">${col.text || ""}</p>
            </div>
          `,
              )
              .join("")}
        </div>`;
            break;

        // ---- Cards (2-column) ----
        case "cards":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        <div class="cards-grid${Number(content.columns) === 1 ? " cards-grid--single" : ""}">
          ${(content.cards || [])
              .map(
                  (card) => `
            <div class="card card--inline">
              ${card.icon ? `<span class="card-icon">${esc(card.icon)}</span>` : ""}
              <span class="card-title">${esc(card.title || "")}</span>
              ${card.text ? `<span class="card-text">${esc(card.text)}</span>` : ""}
            </div>
          `,
              )
              .join("")}
        </div>`;
            break;

        // ---- Mermaid Diagram ----
        case "mermaid":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        ${content.mermaid ? renderMermaid(content.mermaid) : ""}`;
            break;

        // ---- Image ----
        case "image":
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        <div class="slide-image">
          <img src="${esc(content.src)}" alt="${esc(content.alt || title)}" style="max-width:100%;max-height:55vh;object-fit:contain;" />
          ${content.caption ? `<p class="image-caption">${esc(content.caption)}</p>` : ""}
        </div>`;
            break;

        // ---- Default (simple content) ----
        default:
            inner = `
        ${title ? `<h2>${title}</h2>` : ""}
        ${subtitle ? `<p class="text-muted">${esc(subtitle)}</p>` : ""}
        ${content.html || "<p>Slide content</p>"}`;
            break;
    }

    return { html: inner, notes: notes || "", id };
}

export { renderSlide, highlightCode, esc, renderMermaid };
