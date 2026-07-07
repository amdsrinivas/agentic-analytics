/**
 * Slide 11 — Tool Planning (Interactive)
 */
export default {
    id: "tool-planning",
    title: "Tool Planning",
    subtitle: "What does an analytics agent need in its toolbox?",
    layout: "discussion",
    notes: "Facilitate. Let the audience call out tools. Guide them toward the four categories. Then reveal our catalog. The key insight: exploration vs computation — two fundamentally different tool types.",
    content: {
        questions: [],
        // After discussion, reveal this structure verbally or on next slide:
        // Exploration (8): describe_dataset, describe_column, describe_category,
        //   describe_customer_segment, describe_seller, list_dimensions,
        //   list_metrics, sample_questions
        // Computation (9): compute_trend, compute_segmentation, compute_correlation,
        //   detect_anomalies, compute_funnel, compute_rfm, compute_delivery_sla,
        //   compare_segments, rank
        // Semantic (3): resolve_metric, resolve_dimension, resolve_time_period
        // Cross-segment (4): compute_cross_segmentation, compute_distance,
        //   breakdown_contribution, detect_pattern
    },
};
