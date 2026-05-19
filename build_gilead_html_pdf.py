"""
Build a clean HTML + PDF version of the Gilead Accessibility Ally overview.

- HTML embeds the rendered Mermaid diagram (PNG) and the capability matrix.
- Playwright (Chromium headless) prints HTML to PDF.

Output:
- Gilead_Accessibility_Ally_Overview_v3b.html
- Gilead_Accessibility_Ally_Overview_v3b.pdf
"""
import base64
import os
from datetime import date
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO_URL = "https://github.com/SammyAbdelaziz/wcag_accessibility_analyzer"
DIAGRAM_PATH = Path("assets/wcag_process_flow.png")
OUT_HTML = Path("Gilead_Accessibility_Ally_Overview_v3b.html")
OUT_PDF = Path("Gilead_Accessibility_Ally_Overview_v3b.pdf")


def b64_image(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Gilead Accessibility Ally — Phase 1 Overview</title>
<style>
  @page {{ size: Letter; margin: 0.7in 0.8in; }}
  body {{
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    color: #1f2937;
    font-size: 11pt;
    line-height: 1.45;
    margin: 0;
  }}
  h1.title {{
    color: #1f4e79;
    font-size: 26pt;
    text-align: center;
    margin: 0 0 6pt 0;
  }}
  p.subtitle {{
    text-align: center;
    font-style: italic;
    color: #4b5563;
    margin: 0 0 4pt 0;
    font-size: 10.5pt;
  }}
  h2 {{
    color: #1f4e79;
    font-size: 16pt;
    margin-top: 22pt;
    margin-bottom: 6pt;
    border-bottom: 1px solid #d4dde6;
    padding-bottom: 3pt;
  }}
  h3 {{
    color: #1f4e79;
    font-size: 13pt;
    margin-top: 14pt;
    margin-bottom: 4pt;
  }}
  ul, ol {{ margin: 4pt 0 8pt 22pt; padding: 0; }}
  li {{ margin-bottom: 3pt; }}
  ul ul {{ margin-top: 3pt; }}
  table {{
    border-collapse: collapse;
    width: 100%;
    margin: 8pt 0 14pt 0;
    font-size: 10pt;
  }}
  th {{
    background: #1f4e79;
    color: #ffffff;
    text-align: left;
    padding: 6pt 8pt;
    border: 1px solid #1f4e79;
  }}
  td {{
    border: 1px solid #d4dde6;
    padding: 5pt 8pt;
    vertical-align: top;
  }}
  td.center {{ text-align: center; }}
  tr:nth-child(even) td {{ background: #f7f9fc; }}
  .callout {{
    background: #eaf4fb;
    border-left: 3px solid #1f4e79;
    padding: 8pt 12pt;
    margin: 10pt 0;
    font-size: 10.5pt;
  }}
  .callout .label {{
    color: #1f4e79;
    font-weight: 700;
    margin-right: 6pt;
  }}
  .callout.warn {{ background: #fff7e0; border-left-color: #b97800; }}
  .callout.warn .label {{ color: #b97800; }}
  .figure {{
    text-align: center;
    margin: 12pt 0 6pt 0;
    page-break-inside: avoid;
  }}
  .figure img {{ max-width: 100%; height: auto; }}
  .figure .caption {{
    font-size: 9.5pt;
    color: #4b5563;
    font-style: italic;
    margin-top: 4pt;
  }}
  code {{ font-family: Consolas, 'Courier New', monospace; font-size: 10pt; }}
  a {{ color: #1f4e79; }}
  .footer {{
    margin-top: 28pt;
    padding-top: 8pt;
    border-top: 1px solid #d4dde6;
    color: #6b7280;
    font-size: 9.5pt;
    text-align: center;
  }}
  .nowrap {{ white-space: nowrap; }}
</style>
</head>
<body>

<h1 class="title">Gilead Accessibility Ally</h1>
<p class="subtitle">Phase 1 Overview — Capabilities, Boundaries, and Client Confidence Brief</p>
<p class="subtitle">Date: {today} &nbsp;|&nbsp; Audience: Gilead Stakeholders</p>

<h2>Phase Framing (Read First)</h2>
<p>
  This document describes <strong>Phase 1</strong> of the Gilead Accessibility Ally.
  <strong>Phase 1</strong> is focused on <strong>guidance and analysis</strong>.
  <strong>Phase 2</strong> will add <strong>remediation and structured feedback loops</strong>.
  Everything below reflects what is in scope today, with explicit boundaries called out.
</p>
<ul>
  <li><strong>Phase 1 — In scope:</strong> Knowledge retrieval + WCAG analysis for DOCX, PPTX, HTML, PDF, and XLSX.</li>
  <li><strong>Phase 2 — Planned:</strong> Automated remediation suggestions, expanded feedback aggregation, and broader content types.</li>
</ul>

<h2>Where the Code Lives</h2>
<p>
  The analyzer is published as a <strong>public, MIT-licensed working proof point</strong>.
  The pipeline runs end-to-end against real DOCX, PPTX, HTML, PDF, and XLSX content and
  returns evidence-backed findings today. Gilead's security and engineering teams can review
  the source, security posture, and deployment guidance before any environment is provisioned.
</p>
<ul>
  <li><strong>Public repo:</strong> <a href="{repo}">{repo}</a></li>
  <li><strong>What "proof point" means here:</strong> the capability works end-to-end. To move
    from evaluation footprint to a hardened, supported service, deploy it behind an
    <strong>authentication layer</strong>, add <strong>private networking</strong> where required,
    and route it through Gilead's standard engineering channels for ownership and patching.</li>
  <li><strong>Recommended starting reads in the repo:</strong> README.md, SECURITY.md,
    docs/capabilities.md, docs/data-handling.md, docs/turning-it-off.md.</li>
</ul>
<div class="callout">
  <span class="label">Why this matters:</span>
  Gilead's security and engineering teams can <strong>read the code first and deploy on their
  own terms</strong>, under Gilead's security policies. No opaque handoff, no surprise dependencies.
</div>

<h2>How It Works (Process Flow)</h2>
<p>
  The end-to-end request path is shown below. Layers 1 and 2 always run; Layer 3 (OCR)
  runs automatically only when it is likely to add signal, or when explicitly forced on.
</p>
<div class="figure">
  <img src="data:image/png;base64,{diagram_b64}" alt="WCAG Analyzer process flow diagram">
  <div class="caption">Figure 1. WCAG Analyzer process flow — three-layer pipeline, single JSON contract.</div>
</div>

<h2>Capability Matrix</h2>
<p>
  Roughly <strong>45 WCAG 2.2 criteria</strong> are implemented across the five supported formats.
  The matrix below is a high-impact sample, organized by criterion and format.
</p>
<table>
  <thead>
    <tr>
      <th>WCAG Criterion</th>
      <th>What It Checks</th>
      <th class="center">DOCX</th>
      <th class="center">PPTX</th>
      <th class="center">HTML</th>
      <th class="center">PDF</th>
      <th class="center">XLSX</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>1.1.1</strong> Non-text content</td><td>Alt text presence + obvious-quality boundary</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td></tr>
    <tr><td><strong>1.3.1</strong> Info &amp; relationships</td><td>Headings, table structure, list semantics</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅ (tagged)</td><td class="center">✅</td></tr>
    <tr><td><strong>1.3.2</strong> Meaningful sequence</td><td>Reading order / tab order</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅ (tagged)</td><td class="center">—</td></tr>
    <tr><td><strong>1.4.1</strong> Use of color</td><td>Color-only meaning signals</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">—</td><td class="center">—</td></tr>
    <tr><td><strong>1.4.3</strong> Contrast (minimum)</td><td>Text vs background luminance, theme-resolved</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">—</td><td class="center">—</td></tr>
    <tr><td><strong>1.4.5</strong> Images of text</td><td>OCR-detected text inside images</td><td class="center">✅ (OCR)</td><td class="center">✅ (OCR)</td><td class="center">✅</td><td class="center">—</td><td class="center">—</td></tr>
    <tr><td><strong>2.4.2</strong> Page titled</td><td>Title metadata present / non-default</td><td class="center">✅</td><td class="center">✅ (slide)</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅ (sheet)</td></tr>
    <tr><td><strong>2.4.4</strong> Link purpose</td><td>"Click here", URL-as-text, ambiguous links</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td></tr>
    <tr><td><strong>2.4.6</strong> Headings &amp; labels</td><td>Descriptive, non-empty, hierarchy gaps</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">—</td></tr>
    <tr><td><strong>3.1.1</strong> Language of page</td><td>Doc-level language attribute set</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">✅</td><td class="center">—</td></tr>
    <tr><td><strong>3.3.2</strong> Labels or instructions</td><td>Form control labelling</td><td class="center">—</td><td class="center">—</td><td class="center">✅</td><td class="center">—</td><td class="center">—</td></tr>
    <tr><td><strong>4.1.2</strong> Name, role, value</td><td>ARIA / accessible name on interactive elements</td><td class="center">—</td><td class="center">—</td><td class="center">✅</td><td class="center">—</td><td class="center">—</td></tr>
  </tbody>
</table>
<p><strong>Legend:</strong> ✅ = implemented; — = not applicable or out of scope for that format.</p>
<ul>
  <li><strong>Coverage math:</strong> 45 / 86 of full WCAG 2.2 (A + AA + AAA) ≈ <strong>52%</strong>;
      45 / 56 of WCAG 2.2 A/AA ≈ <strong>80%</strong>;
      45 / 51 of practical A/AA (excluding 1.2.x time-based media) ≈ <strong>88%</strong>.</li>
  <li><strong>Confidence tiers:</strong> every finding is marked <strong>Confirmed</strong>
      (direct XML/DOM/object-model evidence — safe to auto-fix) or <strong>Possible</strong>
      (heuristic or OCR-derived — review first).</li>
</ul>

<h2>Competitive Positioning</h2>
<p>
  This analyzer is <strong>not</strong> trying to replace the Microsoft Accessibility Checker
  or browser-based tools like axe/WAVE. It targets a different job: automation and orchestration
  through a JSON-first API.
</p>
<table>
  <thead>
    <tr>
      <th>Concern</th>
      <th>Microsoft Accessibility Checker</th>
      <th>Browser tools (axe / WAVE)</th>
      <th>WCAG Analyzer (this)</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>Primary surface</strong></td><td>In-editor (Word, PowerPoint, Excel)</td><td>Live web page in a browser</td><td>HTTP API</td></tr>
    <tr><td><strong>Best for</strong></td><td>Authors fixing as they write</td><td>Front-end engineers inspecting a page</td><td>Automation, Copilot agents, batch, CI</td></tr>
    <tr><td><strong>Output</strong></td><td>UI panel + plain text</td><td>DOM-annotated UI report</td><td>Structured JSON FactSheet</td></tr>
    <tr><td><strong>Confidence tiers</strong></td><td>No</td><td>No</td><td><strong>Yes — confirmed vs possible</strong></td></tr>
    <tr><td><strong>Cross-format coverage</strong></td><td>Office formats only</td><td>HTML only</td><td><strong>DOCX, PPTX, HTML, PDF, XLSX</strong></td></tr>
    <tr><td><strong>Programmatic remediation</strong></td><td>Manual fixes in-app</td><td>None</td><td><strong>Deterministic DOCX/PPTX fixes</strong></td></tr>
    <tr><td><strong>Copilot/agent orchestration</strong></td><td>Not available</td><td>Not available</td><td><strong>First-class (JSON, /api endpoints)</strong></td></tr>
    <tr><td><strong>Author-in-the-loop guidance</strong></td><td>Strong</td><td>n/a</td><td>Out of scope (delegated to agent UX)</td></tr>
  </tbody>
</table>

<h3>Where the WCAG Analyzer earns its keep</h3>
<ul>
  <li><strong>Automation surface:</strong> anything that needs to call a service and get JSON back — Copilot Studio, Power Automate, CI gates, batch jobs over a SharePoint library — has no equivalent in the Office checker.</li>
  <li><strong>Cross-format consistency:</strong> same finding model and remediation references across all five formats. Compliance teams reviewing mixed deliverables get one schema, not five.</li>
  <li><strong>Confidence tiers:</strong> downstream consumers can apply policy by tier (auto-fix confirmed, route possible to human review) instead of treating everything as pass/fail.</li>
  <li><strong>Deterministic remediation:</strong> DOCX and PPTX fixes touch the object model directly — predictable, auditable, reversible. Not an LLM rewriting files.</li>
</ul>
<div class="callout">
  <span class="label">Where the Office checker still wins:</span>
  In-editor authoring guidance for individual authors at write-time. These are <strong>complementary</strong>: the Office checker helps the human author while editing; the WCAG Analyzer covers everything that happens after — at scale.
</div>

<h2>Core Value Proposition</h2>
<ul>
  <li>Translates accessibility from concept into <strong>practical guidance for everyday Microsoft 365 tools</strong> — delivered <strong>inside Teams and Microsoft 365</strong> through a Copilot Studio agent.</li>
  <li>Provides <strong>trusted, Gilead-approved learning resources and guidance</strong> via SharePoint integration.</li>
  <li>Enables <strong>automated WCAG 2.2-based analysis of documents</strong> with <strong>actionable, evidence-backed insights</strong>.</li>
  <li>Bridges <strong>employee education and engineering validation</strong> in a single experience.</li>
</ul>

<h2>Where Employees Use It</h2>
<p>The Accessibility Ally is a <strong>Copilot Studio agent</strong> available in the channels Gilead employees already use:</p>
<ul>
  <li><strong>Microsoft Teams:</strong> Employees chat with the agent directly in Teams to ask accessibility questions or upload a document for analysis.</li>
  <li><strong>Microsoft 365 Copilot:</strong> The agent is reachable inside the M365 Copilot surface for in-flow accessibility help while authoring content.</li>
  <li><strong>SharePoint resources:</strong> The agent retrieves guidance from Gilead-approved SharePoint sources, so answers stay aligned with internal standards.</li>
</ul>

<h2>Two-Step Architecture</h2>

<h3>1. Knowledge Retrieval (Accessibility Guidance Layer)</h3>
<ul>
  <li>Pulls curated content from Gilead SharePoint (Disability Inclusion Learning and related approved sources).</li>
  <li>Educates employees on:
    <ul>
      <li>WCAG 2.2 principles (Perceivable, Operable, Understandable, Robust).</li>
      <li>Inclusive design and accessibility best practices across M365 tools.</li>
      <li>High-level accommodation categories and escalation pathways.</li>
    </ul>
  </li>
  <li>Acts as a <strong>guided, safe advisor</strong> — it does <strong>not</strong> make legal, medical, or HR determinations.</li>
  <li>When a question is outside scope, the agent <strong>redirects users to Gilead's Disability Inclusion site and internal support channels</strong> for additional resources.</li>
</ul>
<p><strong>Outcome:</strong> Employees gain <strong>confidence and clarity on what good looks like</strong> and are equipped to create <strong>more accessible content</strong>.</p>

<h3>2. WCAG Analyzer (Document Intelligence Layer)</h3>
<ul>
  <li>AI-assisted analyzer for <strong>DOCX, PPTX, HTML, PDF, and XLSX accessibility validation</strong>.</li>
  <li>Evaluates WCAG 2.2 A/AA criteria across four categories:
    <ul>
      <li><strong>Structural (primary strength)</strong> — headings, alt text, tables, contrast, reading order.</li>
      <li><strong>Runtime / interactive</strong> — not applicable to static document files.</li>
      <li><strong>Media-based</strong> — not applicable in Phase 1 (captions, transcripts, audio description, sign-language).</li>
      <li><strong>Rendering-dependent</strong> — partial coverage with human review required.</li>
    </ul>
  </li>
  <li>Produces <strong>three evidence-based outputs</strong>:
    <ul>
      <li><strong>Confirmed findings</strong> — direct XML/DOM-backed issues. <strong>Fix immediately.</strong></li>
      <li><strong>Possible findings</strong> — OCR or heuristic signals. <strong>Review first.</strong></li>
      <li><strong>Not applicable</strong> — criteria irrelevant to static documents.</li>
    </ul>
  </li>
  <li>Enhanced with <strong>OCR-based detection of images containing text and visual tables</strong>.</li>
</ul>
<p><strong>Outcome:</strong> Teams receive <strong>actionable, auditable accessibility issues with remediation guidance</strong>.</p>

<h2>Feedback Collection (Phase 1)</h2>
<p>Feedback is collected directly through the agent and the underlying telemetry stack:</p>
<ul>
  <li><strong>In-conversation feedback:</strong> Users can give <strong>thumbs up / thumbs down ratings and free-text comments</strong> on individual agent responses. These signals are captured in <strong>Copilot Studio analytics</strong>.</li>
  <li><strong>Operational telemetry:</strong> Backend usage and findings data flow to <strong>Azure Log Analytics</strong>, giving Gilead a longitudinal view of adoption, common failure patterns, and content gaps.</li>
  <li><strong>Phase 2 enhancement:</strong> A consolidated feedback aggregation and review workflow will be added so themes from thumbs-down responses can be triaged systematically.</li>
</ul>

<h2>What the Agent Will NOT Do in Phase 1</h2>
<ul>
  <li><strong>Will not</strong> perform <strong>automated remediation of documents</strong> beyond DOCX/PPTX scope (broader remediation is Phase 2).</li>
  <li><strong>Will not</strong> evaluate <strong>time-based media</strong> (audio/video captions, transcripts, sign-language).</li>
  <li><strong>Will not</strong> perform <strong>full runtime/browser journey testing</strong> for complex web applications.</li>
  <li><strong>Will not</strong> provide <strong>legal, medical, or HR determinations</strong>; the agent routes those questions to Gilead's official channels.</li>
  <li><strong>Will not</strong> guarantee <strong>semantic quality of alt text</strong> — it checks presence and obvious quality boundaries; intent-level judgment remains human-led.</li>
  <li><strong>Will not</strong> replace a <strong>full WCAG 2.2 conformance audit</strong>; passing the agent's analysis does not by itself certify conformance.</li>
</ul>

<h2>Confidentiality and Safe Use</h2>
<p>The Accessibility Ally is intended for <strong>internal Gilead content review</strong>. To protect Gilead and its partners:</p>
<ul>
  <li>Do not upload documents containing <strong>regulated, restricted, or highly confidential information</strong> (for example: clinical trial PII, patient data, controlled financial disclosures, legal hold material) unless reviewed and approved by Gilead Information Security.</li>
  <li><strong>Data handling:</strong> Analysis runs in a <strong>Gilead-controlled Azure deployment</strong>; documents are processed for analysis and are not used to train external models.</li>
  <li>Users will see an <strong>on-screen confidentiality reminder</strong> before uploading any document.</li>
</ul>

<h2>Business Impact</h2>
<ul>
  <li>Improves <strong>accessibility compliance readiness</strong> without positioning the agent as a compliance certification tool.</li>
  <li>Reduces <strong>manual review effort</strong> for document accessibility.</li>
  <li>Drives <strong>cultural adoption of inclusive design across Gilead</strong>.</li>
  <li>Enables <strong>scalable, repeatable accessibility practices aligned to WCAG 2.2</strong>.</li>
</ul>

<h2>Path to Production and Decommissioning</h2>
<p>
  Phase 1 ships as a <strong>working proof point</strong>. The capability is demonstrated end-to-end;
  what changes between evaluation and a supported production service is the <strong>controls around it</strong>,
  not the analyzer itself.
</p>
<ul>
  <li><strong>To productionize (recommended):</strong> add an <strong>authentication layer</strong> in front of the API,
      add <strong>private networking</strong> where Gilead policy requires it, assign on-call ownership, and adopt a
      patching cadence. Then promote through Gilead's standard engineering channels.</li>
  <li><strong>Time-boxed evaluation:</strong> The Phase 1 footprint is intended for an explicit evaluation window.
      Agree on the end date with Gilead stakeholders so the next step (productionize or retire) has a clear trigger.</li>
  <li><strong>Clean retirement, four levels of "off":</strong> disable ingress, scale to zero, delete the Container App,
      or delete the resource group. Detailed steps live in the repo at <code>docs/turning-it-off.md</code>.</li>
</ul>
<div class="callout warn">
  <span class="label">Recommended:</span>
  Treat the Phase 1 footprint as a <strong>decision-quality evaluation</strong>. Use it to confirm value, then take the
  result through Gilead's normal intake so it can be deployed and supported as a real internal service with the
  security controls Gilead expects.
</div>

<h2>Phase 2 Preview</h2>
<ul>
  <li><strong>Automated remediation expansion</strong> beyond DOCX/PPTX where deterministic fixes can be proven safe.</li>
  <li><strong>Structured feedback aggregation</strong> combining Copilot Studio thumbs-up/down signals and Log Analytics into a unified improvement loop.</li>
  <li><strong>Targeted rule expansion</strong> for high-impact WCAG criteria identified during Phase 1 usage.</li>
  <li><strong>Optional integrations</strong> (for example, ticketing handoff for remediation queues) based on Gilead priorities.</li>
</ul>

<h2>Summary</h2>
<p>
  The Gilead Accessibility Ally is <strong>ready for Phase 1 evaluation</strong>: it delivers
  <strong>trusted accessibility guidance and evidence-based document analysis</strong> inside Teams and
  Microsoft 365, with <strong>clear boundaries, a confidentiality safeguard, a working feedback loop, and a
  documented path to production</strong>. The source code is public and MIT-licensed so Gilead can review and
  deploy on its own terms. Phase 1 proves the capability works; productionizing is a matter of adding the
  standard controls Gilead expects (auth, private networking, on-call ownership) and promoting through
  Gilead's normal engineering intake. Phase 2 will extend remediation and feedback aggregation.
</p>

<div class="footer">
  Prepared by: AI Engineering Team &nbsp;|&nbsp; Report Date: {today} &nbsp;|&nbsp; Repo: <a href="{repo}">{repo}</a>
</div>

</body>
</html>
"""


def build_html():
    if not DIAGRAM_PATH.exists():
        raise SystemExit(f"Diagram missing: {DIAGRAM_PATH}. Run render_diagram.py first.")
    html = HTML_TEMPLATE.format(
        today=date.today().isoformat(),
        repo=REPO_URL,
        diagram_b64=b64_image(DIAGRAM_PATH),
    )
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote: {OUT_HTML}")


def build_pdf():
    abs_html = OUT_HTML.resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context()
        page = ctx.new_page()
        page.goto(abs_html, wait_until="networkidle")
        page.pdf(
            path=str(OUT_PDF),
            format="Letter",
            print_background=True,
            margin={"top": "0.7in", "bottom": "0.7in", "left": "0.8in", "right": "0.8in"},
        )
        browser.close()
    print(f"Wrote: {OUT_PDF}")


if __name__ == "__main__":
    build_html()
    build_pdf()
