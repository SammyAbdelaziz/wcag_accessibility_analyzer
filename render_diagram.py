"""
Render the WCAG analyzer process-flow diagram (Mermaid) to a high-DPI PNG
using Playwright + headless Chromium. The PNG is then embedded in the
Gilead overview DOCX and the HTML/PDF deliverable.

Output: assets/wcag_process_flow.png
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

MERMAID_HTML = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<style>
  html, body { margin: 0; padding: 0; background: #ffffff; font-family: 'Segoe UI', Arial, sans-serif; }
  #diagram { padding: 24px; display: inline-block; }
  .mermaid { font-size: 16px; }
</style>
</head>
<body>
<div id="diagram">
<div class="mermaid">
graph TB
    A["Client upload<br/>DOCX · PPTX · HTML · PDF · XLSX"]
    B["Copilot Studio<br/>or Power Automate<br/>(or any HTTP client)"]
    C["Container App<br/>(WCAG Analyzer)"]
    D["Layer 1<br/>Structural Analysis<br/>XML / DOM / object model"]
    E["Layer 2<br/>Rendering &amp; Contrast<br/>Theme + luminance"]
    F["Layer 3<br/>OCR (optional)<br/>LibreOffice + Tesseract<br/>auto / on / off"]
    G["FactSheet model<br/>Confirmed + Possible findings"]
    H["JSON response<br/>criterion · evidence ·<br/>remediation ref"]
    I["Triage / fix<br/>(human, agent, or pipeline)"]

    A -->|multipart/form-data| B
    B -->|POST /api/analyze| C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> B
    B --> I

    style A fill:#e8f4f8,stroke:#1f3a5f,stroke-width:1px
    style B fill:#dbeafe,stroke:#1f3a5f,stroke-width:1px
    style C fill:#1f3a5f,color:#ffffff,stroke:#1f3a5f,stroke-width:1px
    style D fill:#2e86ab,color:#ffffff,stroke:#1f3a5f,stroke-width:1px
    style E fill:#2e86ab,color:#ffffff,stroke:#1f3a5f,stroke-width:1px
    style F fill:#2e86ab,color:#ffffff,stroke:#1f3a5f,stroke-width:1px
    style G fill:#fef3c7,stroke:#1f3a5f,stroke-width:1px
    style H fill:#e8f4f8,stroke:#1f3a5f,stroke-width:1px
    style I fill:#dbeafe,stroke:#1f3a5f,stroke-width:1px
</div>
</div>
<script>
  mermaid.initialize({ startOnLoad: true, theme: 'default', flowchart: { useMaxWidth: false } });
</script>
</body>
</html>
"""


def render(out_path: str) -> None:
    Path(os.path.dirname(out_path)).mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(device_scale_factor=2, viewport={"width": 1400, "height": 1200})
        page = ctx.new_page()
        page.set_content(MERMAID_HTML, wait_until="networkidle")
        # Wait for mermaid to produce the SVG
        page.wait_for_selector("#diagram svg", timeout=15000)
        # Extra settle time for fonts
        page.wait_for_timeout(500)
        element = page.query_selector("#diagram")
        element.screenshot(path=out_path, omit_background=False)
        browser.close()
    print(f"Wrote: {out_path}")


if __name__ == "__main__":
    render("assets/wcag_process_flow.png")
