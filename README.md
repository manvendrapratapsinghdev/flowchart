# Mermaid Graph Generator

Converts a Mermaid `graph TB` definition file into a self-contained, styled HTML diagram with a **Download as PNG** button.

No build step. No dependencies. Pure Python 3 standard library + browser-side Mermaid.js CDN.

---

## Project Structure

```
mermaid-graph-gen/
├── generate.py          ← main script
├── README.md
└── examples/
    └── askht-api.mmd    ← example input
```

---

## Input File Formats

| Extension | How it is read |
|-----------|---------------|
| `.mmd`    | Entire file is treated as raw Mermaid code |
| `.txt`    | Entire file is treated as raw Mermaid code |
| `.md`     | Extracts the first ` ```mermaid … ``` ` fenced block; falls back to raw text |

Your input only needs to contain a valid Mermaid graph definition starting with `graph TB` (or `TD`, `LR`, etc.).

---

## Usage

### Basic — output next to input file

```bash
python generate.py examples/askht-api.mmd
# → examples/askht-api.html
```

### Custom output path

```bash
python generate.py examples/askht-api.mmd -o docs/api-flow.html
```

### Custom title and subtitle

```bash
python generate.py flow.mmd -t "AskHT API Pipeline" -s "Production · v2.1 · March 2026"
```

### All options

```bash
python generate.py <input> [options]

Options:
  -o, --output FILE     Output HTML file path
  -t, --title TEXT      Diagram title (default: derived from filename)
  -s, --subtitle TEXT   Subtitle shown below the title
  --no-download         Omit the Download PNG button
```

---

## Quick Start

```bash
# Run the included example
python generate.py examples/askht-api.mmd -t "AskHT API Pipeline" -s "Hybrid Search · AWS Bedrock · Redis"

# Open the result
open examples/askht-api.html      # macOS
xdg-open examples/askht-api.html  # Linux
start examples/askht-api.html     # Windows
```

---

## Input Example (`examples/askht-api.mmd`)

```
graph TB
    Start["POST /api/v1/article/search"] --> RateLimit["Rate Limiter Check"]
    RateLimit -->|"OK"| Controller["SearchController.search()"]
    ...
    style Start fill:#e1f5ff
    style Response fill:#c8e6c9
```

Inline `style` rules, `classDef`, and all standard Mermaid flowchart syntax are supported — they are passed through unchanged to Mermaid.js.

---

## Output

A single `.html` file containing:

- **Styled header** with title and subtitle
- **Mermaid diagram** rendered in the browser via CDN (no internet connection required after first load — see note below)
- **Download as PNG** button — exports at 3× resolution with correct colours

> **Note:** The page loads Mermaid.js from `cdn.jsdelivr.net`. For fully offline use, download the script locally and update the `<script src>` tag in `HTML_TEMPLATE` inside `generate.py`.

---

## Requirements

- Python 3.7+
- No third-party packages
- A modern browser to view the output (Chrome, Firefox, Safari, Edge)
