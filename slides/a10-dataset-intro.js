/**
 * Slide 10 — Dataset Introduction
 */
export default {
    id: "dataset-intro",
    title: "The Olist E-Commerce Dataset",
    subtitle: "~100K orders. 9 tables. Brazilian marketplace.",
    layout: "two-column",
    notes: "Introduce the dataset. Emphasize: this is real-world messy data. Nulls, missing categories, inconsistent timestamps. Perfect for demonstrating why agents + tools beat manual pipelines.",
    content: {
        left: `<div style="display:flex;flex-direction:column;gap:var(--space-4);">
  <h3 style="color:var(--color-text-primary);margin:0;">Dataset Overview</h3>
  <table style="font-size:var(--text-sm);border-collapse:collapse;width:100%;">
    <tr style="border-bottom:1px solid var(--color-border);"><td style="padding:4px 8px;color:var(--color-accent);">Source</td><td style="padding:4px 8px;">Kaggle — Brazilian E-Commerce</td></tr>
    <tr style="border-bottom:1px solid var(--color-border);"><td style="padding:4px 8px;color:var(--color-accent);">Period</td><td style="padding:4px 8px;">Oct 2016 — Sep 2018</td></tr>
    <tr style="border-bottom:1px solid var(--color-border);"><td style="padding:4px 8px;color:var(--color-accent);">Orders</td><td style="padding:4px 8px;">96,478 (delivered only)</td></tr>
    <tr style="border-bottom:1px solid var(--color-border);"><td style="padding:4px 8px;color:var(--color-accent);">Customers</td><td style="padding:4px 8px;">96K across 27 states</td></tr>
    <tr style="border-bottom:1px solid var(--color-border);"><td style="padding:4px 8px;color:var(--color-accent);">Products</td><td style="padding:4px 8px;">32K in 71 categories</td></tr>
    <tr><td style="padding:4px 8px;color:var(--color-accent);">Sellers</td><td style="padding:4px 8px;">3K across Brazil</td></tr>
  </table>
  <p style="font-size:var(--text-sm);color:var(--color-text-muted);margin:0;">Cleaned version: 7 CSV files, timestamps normalized, 610 products with missing categories dropped.</p>
  <h3 style="color:var(--color-text-primary);margin:0;">The Goal</h3>
  <ul style="font-size:var(--text-sm);margin:0;padding-left:1.2em;">
    <li> What questions would <em>you</em> ask this dataset?</li>
  </ul>
</div>`,
        right: `<div style="display:flex;flex-direction:column;gap:var(--space-4);">
  <h3 style="color:var(--color-text-primary);margin:0;">Data Model</h3>
  <img src="assets/dataset.png" alt="Olist data model — orders at center linked to customers, items, products, sellers, payments, reviews" style="max-width:100%;max-height:45vh;object-fit:contain;" />

</div>`,
    },
};
