# Olist Analytics Agent

> 📽️ [View the companion presentation](https://amdsrinivas.github.io/agentic-analytics)

A deterministic analytics agent that answers business questions about the
Olist Brazilian e-commerce marketplace (~100K orders, 2016–2018) using the
Gemini Interactions API.

**The agent reasons. Tools compute. Data stays put.**

## Quick Start

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
cp sample-env .env              # then edit .env with your Google API key
python agent.py
```

```
Enter your message: How many orders were placed in 2017?
Enter your message: Why are deliveries slow in Bahia?
Enter your message: Compare customer satisfaction between 2016 and 2017
```

## Project Structure

```
.
├── agent.py              # Main agent loop (REPL)
├── dataset/              # Cleaned CSVs (7 files)
│   └── product_category_name_translation.csv  # drop this file here
├── tools/                # Deterministic analytics functions
│   ├── data.py           # Shared data access layer
│   ├── exploration.py    # describe_dataset, describe_column, etc.
│   ├── computation.py    # compute_trend, compare_segments, etc.
│   ├── cross_segment.py  # cross-segmentation & pattern detection
│   └── system_prompt.py  # Agent identity & behavior rules
├── requirements.txt
├── sample-env            # Copy to .env and add your key
└── README.md
```

## How It Works

```
User question → Gemini reasons → selects tools → tools compute → Gemini interprets → answer
                    ↑_______________________________________________________________↓
                                      loops until done
```

The model *never computes*. Every calculation is delegated to a deterministic
Python function. The model's job is reasoning and synthesis.

## Tools (21)

| Category | Tools |
|----------|-------|
| Discovery | `describe_dataset`, `describe_column`, `describe_category`, `describe_customer_segment`, `describe_seller`, `list_dimensions`, `list_metrics`, `sample_questions` |
| Computation | `compute_trend`, `compute_segmentation`, `compute_correlation`, `detect_anomalies`, `compute_funnel`, `compute_rfm`, `compute_delivery_sla`, `compare_segments`, `rank` |
| Cross-segment | `compute_cross_segmentation`, `compute_distance`, `breakdown_contribution`, `detect_pattern` |

## Design Principles

- **Single responsibility** — each tool does one analytical operation
- **No raw rows** — tools return structured summaries, never raw data
- **Declarative contracts** — every tool has a Gemini function declaration
- **Deterministic computation** — pandas runs the math, not the model
- **Open for extension** — new tools slot in without touching the agent loop

## Requirements

- Python 3.10+
- Google AI API key ([get one here](https://aistudio.google.com/apikey))
- Dependencies: `google-genai`, `pandas`, `python-dotenv`
