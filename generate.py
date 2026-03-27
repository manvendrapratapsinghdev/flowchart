#!/usr/bin/env python3
"""
generate.py — Mermaid Graph TB → HTML Generator
================================================
Always reads from `input.mmd` in the same directory as this script and
produces a self-contained, styled HTML file with:
  • Rendered flow diagram via Mermaid.js v10 (CDN)
  • "Download as PNG" and "Download as SVG" buttons
  • Clean, professional layout

Usage
-----
  python generate.py [options]

Options
-------
  -o, --output FILE     Output HTML file path (default: output.html)
  -t, --title TEXT      Diagram title shown in the page header
  -s, --subtitle TEXT   Subtitle / description line shown below the title
  --no-download         Omit the download buttons

Examples
--------
  python generate.py
  python generate.py -o docs/flow.html -t "API Flow"
  python generate.py -t "Pipeline" -s "Production v2.1"
"""

import argparse
import os
import re
import sys
from pathlib import Path
from datetime import date

# ---------------------------------------------------------------------------
# HTML template — {TITLE}, {SUBTITLE}, {MERMAID_CODE}, {DOWNLOAD_BTN}
# ---------------------------------------------------------------------------

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{TITLE}</title>
  <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
  <style>
    :root {{
      --primary: #001F5C;
      --accent:  #E63946;
      --bg:      #F4F6FB;
      --card:    #FFFFFF;
      --border:  #D0D7E8;
      --text:    #1A1A2E;
      --muted:   #5A6A8A;
    }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
    }}
    header {{
      background: linear-gradient(135deg, #001F5C 0%, #002d80 100%);
      color: white;
      padding: 36px 40px 28px;
      border-bottom: 4px solid #E63946;
    }}
    header h1 {{
      font-size: 26px;
      font-weight: 800;
      letter-spacing: -0.4px;
    }}
    header p {{
      margin-top: 6px;
      font-size: 13px;
      opacity: 0.75;
      font-weight: 300;
    }}
    main {{
      max-width: 1300px;
      margin: 40px auto;
      padding: 0 24px 80px;
    }}
    .card {{
      background: #fff;
      border-radius: 14px;
      border: 1px solid #D0D7E8;
      box-shadow: 0 4px 24px rgba(0,31,92,0.08);
      overflow: hidden;
    }}
    .card-header {{
      padding: 20px 28px 16px;
      border-bottom: 1px solid #D0D7E8;
      display: flex;
      align-items: flex-start;
      gap: 16px;
    }}
    .badge {{
      background: #001F5C;
      color: white;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 1.2px;
      text-transform: uppercase;
      padding: 5px 14px;
      border-radius: 20px;
      white-space: nowrap;
      margin-top: 3px;
      flex-shrink: 0;
    }}
    .card-header h2 {{
      font-size: 18px;
      font-weight: 700;
      color: #001F5C;
      margin-bottom: 4px;
    }}
    .card-header p {{
      font-size: 13px;
      color: #5A6A8A;
      line-height: 1.5;
    }}
    .diagram-wrap {{
      padding: 40px 24px;
      display: flex;
      justify-content: center;
      overflow-x: auto;
      min-height: 200px;
    }}
    .mermaid {{ min-width: 400px; }}
    .toolbar {{
      padding: 14px 28px;
      border-top: 1px solid #D0D7E8;
      display: flex;
      justify-content: flex-end;
      align-items: center;
      gap: 12px;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 22px;
      background: #001F5C;
      color: white;
      font-size: 13px;
      font-weight: 600;
      border: none;
      border-radius: 8px;
      cursor: pointer;
      transition: background 0.2s, transform 0.15s, box-shadow 0.15s;
      text-decoration: none;
    }}
    .btn:hover {{
      background: #002d80;
      transform: translateY(-1px);
      box-shadow: 0 4px 14px rgba(0,31,92,0.28);
    }}
    .btn:active {{ transform: translateY(0); box-shadow: none; }}
    .btn svg {{ flex-shrink: 0; }}
    .btn-secondary {{
      background: #F4F6FB;
      color: #001F5C;
      border: 1.5px solid #C5CEE8;
    }}
    .btn-secondary:hover {{
      background: #E8EDF7;
      box-shadow: 0 4px 14px rgba(0,31,92,0.12);
    }}
    .status {{
      font-size: 12px;
      color: #5A6A8A;
      min-width: 120px;
      text-align: right;
    }}
    footer {{
      text-align: center;
      padding: 20px;
      font-size: 12px;
      color: #8A9ABB;
      border-top: 1px solid #E4E9F2;
      margin-top: 40px;
    }}
  </style>
</head>
<body>

<header>
  <h1>{TITLE}</h1>
  <p>{SUBTITLE}</p>
</header>

<main>
  <div class="card">
    <div class="card-header">
      <span class="badge">Flow</span>
      <div>
        <h2>{TITLE}</h2>
        <p>{SUBTITLE}</p>
      </div>
    </div>

    <div class="diagram-wrap">
      <div class="mermaid" id="theDiagram">
{MERMAID_CODE}
      </div>
    </div>

{DOWNLOAD_BTN}
  </div>
</main>

<footer>Generated {TODAY} &middot; Mermaid.js v10 &middot; flowchart</footer>

<script>
  mermaid.initialize({{
    startOnLoad: true,
    theme: "base",
    themeVariables: {{
      primaryColor:       "#EEF2FF",
      primaryTextColor:   "#1A1A2E",
      primaryBorderColor: "#C5CEE8",
      lineColor:          "#5A6A8A",
      secondaryColor:     "#F3E5F5",
      tertiaryColor:      "#FFF8E1",
      fontSize:           "14px"
    }},
    flowchart: {{ curve: "basis", padding: 20 }}
  }});

  function downloadPNG() {{
    const btn    = document.getElementById("dlBtn");
    const status = document.getElementById("dlStatus");
    const svg    = document.querySelector("#theDiagram svg");

    if (!svg) {{
      if (status) status.textContent = "Diagram not ready — please wait.";
      return;
    }}

    if (btn)    btn.disabled = true;
    if (status) status.textContent = "Preparing…";

    const scale  = 6;
    const bbox   = svg.getBoundingClientRect();
    const w      = Math.ceil(bbox.width);
    const h      = Math.ceil(bbox.height);

    const clone = svg.cloneNode(true);
    clone.setAttribute("xmlns",       "http://www.w3.org/2000/svg");
    clone.setAttribute("xmlns:xlink", "http://www.w3.org/1999/xlink");
    clone.setAttribute("width",  w);
    clone.setAttribute("height", h);

    // Inline computed styles so canvas renders colours correctly
    const srcEls = svg.querySelectorAll("*");
    const dstEls = clone.querySelectorAll("*");
    const CSS_PROPS = [
      "fill","stroke","stroke-width","stroke-dasharray",
      "font-family","font-size","font-weight","font-style",
      "opacity","color"
    ];
    srcEls.forEach((src, i) => {{
      try {{
        const cs = window.getComputedStyle(src);
        let style = "";
        CSS_PROPS.forEach(p => {{
          const v = cs.getPropertyValue(p);
          if (v) style += `${{p}}:${{v}};`;
        }});
        if (style) dstEls[i].setAttribute("style", style);
      }} catch(e) {{}}
    }});

    // White background
    const bg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
    bg.setAttribute("width",  w);
    bg.setAttribute("height", h);
    bg.setAttribute("fill",   "#ffffff");
    clone.insertBefore(bg, clone.firstChild);

    const svgStr     = new XMLSerializer().serializeToString(clone);
    const svgDataUrl = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svgStr);

    const img = new Image();
    img.onload = () => {{
      const canvas = document.createElement("canvas");
      canvas.width  = w * scale;
      canvas.height = h * scale;
      const ctx = canvas.getContext("2d");
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = "high";
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.scale(scale, scale);
      ctx.drawImage(img, 0, 0, w, h);

      const a = document.createElement("a");
      a.download = "{FILENAME}.png";
      a.href     = canvas.toDataURL("image/png");
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);

      if (btn)    {{ btn.disabled = false; }}
      if (status) status.textContent = "Downloaded!";
      setTimeout(() => {{ if (status) status.textContent = ""; }}, 3000);
    }};
    img.onerror = () => {{
      if (btn)    btn.disabled = false;
      if (status) status.textContent = "Error — try a different browser.";
    }};
    img.src = svgDataUrl;
  }}

  function downloadSVG() {{
    const btn    = document.getElementById("dlSvgBtn");
    const status = document.getElementById("dlStatus");
    const svg    = document.querySelector("#theDiagram svg");

    if (!svg) {{
      if (status) status.textContent = "Diagram not ready — please wait.";
      return;
    }}

    const clone = svg.cloneNode(true);
    clone.setAttribute("xmlns",       "http://www.w3.org/2000/svg");
    clone.setAttribute("xmlns:xlink", "http://www.w3.org/1999/xlink");

    // Inline computed styles
    const srcEls = svg.querySelectorAll("*");
    const dstEls = clone.querySelectorAll("*");
    const CSS_PROPS = [
      "fill","stroke","stroke-width","stroke-dasharray",
      "font-family","font-size","font-weight","font-style",
      "opacity","color"
    ];
    srcEls.forEach((src, i) => {{
      try {{
        const cs = window.getComputedStyle(src);
        let style = "";
        CSS_PROPS.forEach(p => {{
          const v = cs.getPropertyValue(p);
          if (v) style += `${{p}}:${{v}};`;
        }});
        if (style) dstEls[i].setAttribute("style", style);
      }} catch(e) {{}}
    }});

    // White background rect
    const bbox = svg.getBoundingClientRect();
    const bg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
    bg.setAttribute("width",  Math.ceil(bbox.width));
    bg.setAttribute("height", Math.ceil(bbox.height));
    bg.setAttribute("fill",   "#ffffff");
    clone.insertBefore(bg, clone.firstChild);

    const svgStr  = new XMLSerializer().serializeToString(clone);
    const blob    = new Blob([svgStr], {{type: "image/svg+xml;charset=utf-8"}});
    const url     = URL.createObjectURL(blob);
    const a       = document.createElement("a");
    a.download    = "{FILENAME}.svg";
    a.href        = url;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    if (status) status.textContent = "Downloaded!";
    setTimeout(() => {{ if (status) status.textContent = ""; }}, 3000);
  }}
</script>

</body>
</html>
"""

DOWNLOAD_BTN_HTML = """\
    <div class="toolbar">
      <span class="status" id="dlStatus"></span>
      <button class="btn btn-secondary" id="dlSvgBtn" onclick="downloadSVG()">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none"
             stroke="currentColor" stroke-width="2.2"
             stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
          <polyline points="7 10 12 15 17 10"/>
          <line x1="12" y1="15" x2="12" y2="3"/>
        </svg>
        Download as SVG
      </button>
      <button class="btn" id="dlBtn" onclick="downloadPNG()">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none"
             stroke="currentColor" stroke-width="2.2"
             stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
          <polyline points="7 10 12 15 17 10"/>
          <line x1="12" y1="15" x2="12" y2="3"/>
        </svg>
        Download as PNG
      </button>
    </div>"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def read_mermaid(path: Path) -> str:
    """Return the raw Mermaid code from the input file.

    Supports two formats:
      1. Plain .mmd / .txt — entire file is the Mermaid definition.
      2. Markdown .md — extracts the first ```mermaid … ``` code block.
    """
    text = path.read_text(encoding="utf-8")

    if path.suffix.lower() == ".md":
        # Try to find a fenced mermaid block
        match = re.search(r"```mermaid\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        # Fall back: return everything (user may have pasted bare code in .md)

    return text.strip()


def indent_code(code: str, spaces: int = 8) -> str:
    """Indent each line of Mermaid code for embedding in HTML."""
    pad = " " * spaces
    return "\n".join(pad + line if line.strip() else line for line in code.splitlines())


def derive_title(path: Path) -> str:
    """Convert filename → readable title, e.g. askht-api → Askht Api."""
    stem = path.stem.replace("-", " ").replace("_", " ")
    return stem.title()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

# Fixed input file — always lives next to this script
INPUT_FILE = Path(__file__).parent / "input.mmd"


def main():
    parser = argparse.ArgumentParser(
        description="Convert input.mmd into a styled HTML diagram.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("-o", "--output", type=str, default=None,
                        help="Output HTML file path (default: output.html)")
    parser.add_argument("-t", "--title", type=str, default=None,
                        help="Diagram title (default: derived from filename)")
    parser.add_argument("-s", "--subtitle", type=str, default=None,
                        help="Subtitle / description line")
    parser.add_argument("--no-download", action="store_true",
                        help="Omit the download buttons")
    args = parser.parse_args()

    # --- Input file (always input.mmd) ---
    input_path = INPUT_FILE
    if not input_path.exists():
        print(f"[ERROR] input.mmd not found at: {input_path}", file=sys.stderr)
        print("        Create an input.mmd file next to generate.py and try again.",
              file=sys.stderr)
        sys.exit(1)

    # --- Output path ---
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = Path(__file__).parent / "output.html"

    # --- Read Mermaid code ---
    mermaid_code = read_mermaid(input_path)
    if not mermaid_code:
        print("[ERROR] No Mermaid code found in input file.", file=sys.stderr)
        sys.exit(1)

    # Validate it looks like a Mermaid flowchart/graph definition.
    if not re.search(r"(?:graph|flowchart)\s+(TB|TD|LR|RL|BT)", mermaid_code, re.IGNORECASE):
      print("[WARN] Input doesn't contain a recognised 'graph' or 'flowchart' directive. "
          "Proceeding anyway.", file=sys.stderr)

    # --- Title & subtitle ---
    title    = args.title    or derive_title(input_path)
    subtitle = args.subtitle or f"Generated from {input_path.name} · {date.today().strftime('%d %b %Y')}"
    filename = output_path.stem  # used as PNG download filename

    # --- Render ---
    download_section = "" if args.no_download else DOWNLOAD_BTN_HTML

    html = HTML_TEMPLATE.format(
        TITLE        = title,
        SUBTITLE     = subtitle,
        MERMAID_CODE = indent_code(mermaid_code, spaces=8),
        DOWNLOAD_BTN = download_section,
        TODAY        = date.today().strftime("%d %b %Y"),
        FILENAME     = filename,
    )

    # --- Write ---
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")

    print(f"[OK] {input_path.name}  →  {output_path}")
    print(f"     Title   : {title}")
    print(f"     Output  : {output_path.resolve()}")
    print(f"     Download: {'disabled' if args.no_download else 'PNG button included'}")


if __name__ == "__main__":
    main()
