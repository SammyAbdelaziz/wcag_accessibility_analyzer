from pathlib import Path
import markdown

TEMPLATE = """<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"UTF-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />
  <title>WCAG Analyzer Security Architecture v1.0.1</title>
  <style>
    :root {
      --bg: #f7f4ef;
      --card: #ffffff;
      --text: #242424;
      --muted: #5c5c5c;
      --accent: #b11f4b;
      --line: #dedede;
    }
    body {
      margin: 0;
      font-family: "Segoe UI", Aptos, Calibri, sans-serif;
      background: linear-gradient(180deg, #fcfbf8, var(--bg));
      color: var(--text);
      line-height: 1.6;
    }
    .page {
      width: min(1100px, calc(100vw - 2rem));
      margin: 0 auto;
      padding: 1.25rem 0 3rem;
    }
    .hero {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 1.25rem;
      box-shadow: 0 10px 24px rgba(0,0,0,0.08);
      margin-bottom: 1rem;
    }
    h1, h2, h3 { line-height: 1.2; }
    h1 { margin: 0 0 0.5rem 0; }
    h2 { margin-top: 1.5rem; border-top: 1px solid var(--line); padding-top: 1rem; }
    p, li { color: var(--muted); }
    code { background: #f3f3f3; border: 1px solid #e3e3e3; border-radius: 4px; padding: 0.1rem 0.3rem; }
    pre {
      background: #f8f8f8;
      border: 1px solid #e3e3e3;
      border-radius: 8px;
      padding: 0.8rem;
      overflow: auto;
      white-space: pre-wrap;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 0.8rem 0;
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      display: block;
      overflow-x: auto;
    }
    th, td { border-bottom: 1px solid var(--line); padding: 0.6rem; text-align: left; }
    th { background: #f6f6f6; color: var(--text); }
    .stamp {
      display: inline-block;
      font-size: 0.85rem;
      color: var(--accent);
      background: rgba(177,31,75,0.1);
      border: 1px solid rgba(177,31,75,0.25);
      border-radius: 999px;
      padding: 0.2rem 0.6rem;
      margin-bottom: 0.5rem;
      font-weight: 700;
    }
    .erd-title {
      margin-top: 0;
      margin-bottom: 0.4rem;
    }
    .erd-note {
      margin-top: 0;
      margin-bottom: 0.9rem;
      color: var(--muted);
    }
    .erd-wrap {
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 0.6rem;
      overflow-x: auto;
      background: #fcfcfc;
    }
    .erd-svg {
      width: 100%;
      min-width: 900px;
      height: auto;
      display: block;
    }
    .erd-box {
      fill: #ffffff;
      stroke: #b9b9b9;
      stroke-width: 1.5;
      rx: 12;
      ry: 12;
    }
    .erd-head {
      fill: #f6f6f6;
      stroke: #d9d9d9;
      stroke-width: 1;
      rx: 12;
      ry: 12;
    }
    .erd-label {
      font: 700 13px "Segoe UI", Aptos, Calibri, sans-serif;
      fill: #242424;
    }
    .erd-field {
      font: 12px Consolas, "Courier New", monospace;
      fill: #3c3c3c;
    }
    .erd-link {
      stroke: #6f6f6f;
      stroke-width: 1.8;
      fill: none;
      marker-end: url(#arrow);
    }
    .erd-link-text {
      font: 11px "Segoe UI", Aptos, Calibri, sans-serif;
      fill: #5c5c5c;
    }
  </style>
</head>
<body>
  <div class=\"page\">
    <div class=\"hero\">
      <div class=\"stamp\">Security Architecture Review</div>
      <h1>WCAG Analyzer Security Architecture (Current Release)</h1>
      <p>This updated version captures the currently shipped architecture, controls, and operational hardening for security-team review.</p>
    </div>
    <section class=\"hero\">
      <h2 class=\"erd-title\">Entity Relationship Diagram (ERD)</h2>
      <p class=\"erd-note\">Logical data/control model for the evaluation footprint, including caller, API boundary, analysis execution, findings output, and operations telemetry.</p>
      <div class=\"erd-wrap\">
        <svg class=\"erd-svg\" viewBox=\"0 0 1120 540\" role=\"img\" aria-label=\"WCAG Analyzer ERD\">
          <defs>
            <marker id=\"arrow\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"4\" orient=\"auto\">
              <path d=\"M0,0 L8,4 L0,8 z\" fill=\"#6f6f6f\" />
            </marker>
          </defs>

          <rect class=\"erd-box\" x=\"30\" y=\"30\" width=\"240\" height=\"150\" />
          <rect class=\"erd-head\" x=\"30\" y=\"30\" width=\"240\" height=\"34\" />
          <text class=\"erd-label\" x=\"44\" y=\"52\">CallerContext</text>
          <text class=\"erd-field\" x=\"44\" y=\"84\">PK caller_context_id</text>
          <text class=\"erd-field\" x=\"44\" y=\"104\">tenant_id</text>
          <text class=\"erd-field\" x=\"44\" y=\"124\">channel (Copilot/Flow/API)</text>
          <text class=\"erd-field\" x=\"44\" y=\"144\">authenticated_principal</text>

          <rect class=\"erd-box\" x=\"320\" y=\"30\" width=\"260\" height=\"170\" />
          <rect class=\"erd-head\" x=\"320\" y=\"30\" width=\"260\" height=\"34\" />
          <text class=\"erd-label\" x=\"334\" y=\"52\">AnalyzeRequest</text>
          <text class=\"erd-field\" x=\"334\" y=\"84\">PK request_id</text>
          <text class=\"erd-field\" x=\"334\" y=\"104\">FK caller_context_id</text>
          <text class=\"erd-field\" x=\"334\" y=\"124\">filename</text>
          <text class=\"erd-field\" x=\"334\" y=\"144\">file_type</text>
          <text class=\"erd-field\" x=\"334\" y=\"164\">sha256 / size_bytes</text>

          <rect class=\"erd-box\" x=\"630\" y=\"30\" width=\"260\" height=\"170\" />
          <rect class=\"erd-head\" x=\"630\" y=\"30\" width=\"260\" height=\"34\" />
          <text class=\"erd-label\" x=\"644\" y=\"52\">AnalysisRun</text>
          <text class=\"erd-field\" x=\"644\" y=\"84\">PK run_id</text>
          <text class=\"erd-field\" x=\"644\" y=\"104\">FK request_id</text>
          <text class=\"erd-field\" x=\"644\" y=\"124\">engine_version</text>
          <text class=\"erd-field\" x=\"644\" y=\"144\">ocr_mode / render_mode</text>
          <text class=\"erd-field\" x=\"644\" y=\"164\">completed_at / duration_ms</text>

          <rect class=\"erd-box\" x=\"920\" y=\"30\" width=\"170\" height=\"170\" />
          <rect class=\"erd-head\" x=\"920\" y=\"30\" width=\"170\" height=\"34\" />
          <text class=\"erd-label\" x=\"934\" y=\"52\">Finding</text>
          <text class=\"erd-field\" x=\"934\" y=\"84\">PK finding_id</text>
          <text class=\"erd-field\" x=\"934\" y=\"104\">FK run_id</text>
          <text class=\"erd-field\" x=\"934\" y=\"124\">wcag_criterion</text>
          <text class=\"erd-field\" x=\"934\" y=\"144\">confidence/severity</text>
          <text class=\"erd-field\" x=\"934\" y=\"164\">evidence_snippet</text>

          <rect class=\"erd-box\" x=\"320\" y=\"260\" width=\"260\" height=\"170\" />
          <rect class=\"erd-head\" x=\"320\" y=\"260\" width=\"260\" height=\"34\" />
          <text class=\"erd-label\" x=\"334\" y=\"282\">SecurityControlEvent</text>
          <text class=\"erd-field\" x=\"334\" y=\"314\">PK control_event_id</text>
          <text class=\"erd-field\" x=\"334\" y=\"334\">FK request_id</text>
          <text class=\"erd-field\" x=\"334\" y=\"354\">control_type (XXE/Zip/SSRF)</text>
          <text class=\"erd-field\" x=\"334\" y=\"374\">action (allow/block)</text>
          <text class=\"erd-field\" x=\"334\" y=\"394\">reason_code</text>

          <rect class=\"erd-box\" x=\"630\" y=\"260\" width=\"260\" height=\"170\" />
          <rect class=\"erd-head\" x=\"630\" y=\"260\" width=\"260\" height=\"34\" />
          <text class=\"erd-label\" x=\"644\" y=\"282\">OpsTelemetry</text>
          <text class=\"erd-field\" x=\"644\" y=\"314\">PK telemetry_id</text>
          <text class=\"erd-field\" x=\"644\" y=\"334\">FK run_id</text>
          <text class=\"erd-field\" x=\"644\" y=\"354\">status_code</text>
          <text class=\"erd-field\" x=\"644\" y=\"374\">resource_usage</text>
          <text class=\"erd-field\" x=\"644\" y=\"394\">trace_id</text>

          <path class=\"erd-link\" d=\"M270 96 L320 96\" />
          <text class=\"erd-link-text\" x=\"283\" y=\"86\">1 to many</text>

          <path class=\"erd-link\" d=\"M580 110 L630 110\" />
          <text class=\"erd-link-text\" x=\"593\" y=\"100\">1 to 1</text>

          <path class=\"erd-link\" d=\"M890 110 L920 110\" />
          <text class=\"erd-link-text\" x=\"884\" y=\"100\">1 to many</text>

          <path class=\"erd-link\" d=\"M450 200 L450 260\" />
          <text class=\"erd-link-text\" x=\"458\" y=\"236\">1 to many</text>

          <path class=\"erd-link\" d=\"M760 200 L760 260\" />
          <text class=\"erd-link-text\" x=\"768\" y=\"236\">1 to many</text>

          <path class=\"erd-link\" d=\"M580 346 L630 346\" />
          <text class=\"erd-link-text\" x=\"593\" y=\"336\">correlated by trace</text>
        </svg>
      </div>
    </section>
    <article class=\"hero\">__CONTENT__</article>
  </div>
</body>
</html>
"""


def main() -> None:
    root = Path(__file__).resolve().parent
    md_path = root / "WCAG_ANALYZER_SECURITY_ARCHITECTURE_v1_0_1.md"
    out_versioned = root / "WCAG_ANALYZER_SECURITY_ARCHITECTURE_v1_0_1.html"
    out_canonical = root / "WCAG_ANALYZER_SECURITY_ARCHITECTURE.html"

    md_text = md_path.read_text(encoding="utf-8")
    html_body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "sane_lists"])
    html = TEMPLATE.replace("__CONTENT__", html_body)

    out_versioned.write_text(html, encoding="utf-8")
    out_canonical.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
