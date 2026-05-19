"""
Generate a click-through Azure Portal handoff document for Nick:
NICK_HANDOFF_RUNBOOK.docx

Fully portal-based. The only command-line step is a single 'az acr build'
command run inside Azure Cloud Shell — opened straight from the Azure Portal
toolbar, pre-authenticated, in the browser.
"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


PRIMARY = RGBColor(0x1F, 0x3A, 0x5F)
ACCENT = RGBColor(0x2E, 0x86, 0xAB)
SUBTLE = RGBColor(0x55, 0x55, 0x55)
CODE_BG = "F2F2F2"


def set_cell_shading(cell, hex_color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def add_heading(doc, text, level):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = PRIMARY
        run.font.name = "Segoe UI"


def add_paragraph(doc, text, *, bold=False, italic=False, color=None, size_pt=11.0):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Segoe UI"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(item)
        run.font.name = "Segoe UI"
        run.font.size = Pt(11)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        run = p.add_run(item)
        run.font.name = "Segoe UI"
        run.font.size = Pt(11)


def add_field_table(doc, rows):
    table = doc.add_table(rows=1 + len(rows), cols=2)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(["Field in Azure", "What to enter"]):
        hdr[i].text = ""
        run = hdr[i].paragraphs[0].add_run(h)
        run.bold = True
        run.font.name = "Segoe UI"
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(hdr[i], "1F3A5F")
    for ri, (field, value) in enumerate(rows, start=1):
        c0 = table.rows[ri].cells[0]
        c0.text = ""
        r = c0.paragraphs[0].add_run(field)
        r.bold = True
        r.font.name = "Segoe UI"
        r.font.size = Pt(10.5)
        c1 = table.rows[ri].cells[1]
        c1.text = ""
        r = c1.paragraphs[0].add_run(value)
        r.font.name = "Segoe UI"
        r.font.size = Pt(10.5)
    doc.add_paragraph()


def add_code_block(doc, code, *, language_label=None):
    if language_label:
        label = doc.add_paragraph()
        run = label.add_run(language_label)
        run.italic = True
        run.font.size = Pt(9)
        run.font.color.rgb = SUBTLE
        run.font.name = "Segoe UI"

    table = doc.add_table(rows=1, cols=1)
    cell = table.rows[0].cells[0]
    set_cell_shading(cell, CODE_BG)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(code)
    run.font.name = "Consolas"
    run.font.size = Pt(10)
    doc.add_paragraph()


def add_callout(doc, title, body, color_hex="EAF4FB"):
    table = doc.add_table(rows=1, cols=1)
    cell = table.rows[0].cells[0]
    set_cell_shading(cell, color_hex)
    cell.text = ""
    p_title = cell.paragraphs[0]
    run_title = p_title.add_run(title)
    run_title.bold = True
    run_title.font.name = "Segoe UI"
    run_title.font.size = Pt(11)
    run_title.font.color.rgb = PRIMARY

    p_body = cell.add_paragraph()
    run_body = p_body.add_run(body)
    run_body.font.name = "Segoe UI"
    run_body.font.size = Pt(11)
    doc.add_paragraph()


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        run = hdr[i].paragraphs[0].add_run(h)
        run.bold = True
        run.font.name = "Segoe UI"
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(hdr[i], "1F3A5F")
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            cell = table.rows[ri].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(val)
            run.font.name = "Segoe UI"
            run.font.size = Pt(10.5)
    doc.add_paragraph()


def build():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.9)
        section.bottom_margin = Inches(0.9)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # ── Cover ────────────────────────────────────────────────────────────
    title = doc.add_paragraph()
    run = title.add_run("WCAG Analyzer — Azure Portal Deployment Guide")
    run.bold = True
    run.font.size = Pt(24)
    run.font.color.rgb = PRIMARY
    run.font.name = "Segoe UI"

    sub = doc.add_paragraph()
    run = sub.add_run("For: Nick   |   Goal: Deploy via the Azure Portal (point-and-click)   |   Time: ~30–45 min")
    run.italic = True
    run.font.size = Pt(11)
    run.font.color.rgb = SUBTLE
    run.font.name = "Segoe UI"

    doc.add_paragraph()

    add_callout(
        doc,
        "How this guide works",
        "Every step is a click-through inside the Azure Portal at https://portal.azure.com. "
        "There is exactly ONE step that needs a single command — and even that command is run inside "
        "Azure Cloud Shell, which is a small terminal that opens directly inside the Portal browser "
        "(top toolbar, the >_ icon). You never leave the browser.",
        color_hex="EAF4FB",
    )

    # ── Section 1 ────────────────────────────────────────────────────────
    add_heading(doc, "1. What you are building", level=1)
    add_paragraph(doc, "You will create three things inside your existing Resource Group:")
    add_numbered(doc, [
        "Azure Container Registry (ACR) — stores the analyzer image inside your tenant.",
        "Container Apps Environment — the managed runtime that hosts the app.",
        "Container App — the actual API endpoint we will call from Copilot Studio.",
    ])
    add_paragraph(
        doc,
        "When you finish, you will have a public HTTPS URL like "
        "https://wcag-analyzer-app.<random>.eastus.azurecontainerapps.io/api/analyze. "
        "You send that URL back to Sam, and Sam wires it into Power Automate. Done.",
    )

    # ── Section 2 ────────────────────────────────────────────────────────
    add_heading(doc, "2. What Sam will hand you", level=1)
    add_bullets(doc, [
        "A zip file of the analyzer source code (contains Dockerfile, function_app.py, requirements.txt, host.json, wcag/ folder).",
        "This document (the click-through guide).",
    ])
    add_paragraph(
        doc,
        "Save the zip somewhere convenient on your machine. You will upload it to Azure in Step 3.",
    )

    # ── Section 3 ────────────────────────────────────────────────────────
    add_heading(doc, "3. Prerequisites", level=1)
    add_bullets(doc, [
        "You can sign in to https://portal.azure.com.",
        "You have Owner or Contributor on your existing Resource Group.",
        "You know the name of that Resource Group and your preferred Azure region.",
    ])
    add_callout(
        doc,
        "Heads-up: Cloud Shell first-time setup",
        "The very first time you click the >_ Cloud Shell button in the Portal, Azure asks you to "
        "create a small Storage Account to back it. Click Create storage and accept the defaults. "
        "This is a one-time setup that takes about 30 seconds.",
        color_hex="FFF7E0",
    )

    # ════════════════════════════════════════════════════════════════════
    # MINIMUM PATH
    # ════════════════════════════════════════════════════════════════════
    add_heading(doc, "4. Minimum Path — the click-through steps", level=1)
    add_paragraph(
        doc,
        "Do these in order. Each step explains WHY it exists, then exactly WHAT to click in the Portal.",
    )

    # ── Step 1: Sign in ──
    add_heading(doc, "Step 1 — Sign in to the Azure Portal", level=2)
    add_paragraph(doc, "Why: every following step happens inside the Portal.")
    add_numbered(doc, [
        "Open https://portal.azure.com in your browser.",
        "Sign in with your work account.",
        "Top-right of the Portal: confirm the directory shows the correct tenant. If not, click your avatar then Switch directory.",
    ])

    # ── Step 2: Create ACR ──
    add_heading(doc, "Step 2 — Create the Azure Container Registry (ACR)", level=2)
    add_paragraph(
        doc,
        "Why: ACR is the secure storage location for the analyzer container image. "
        "It must live in your tenant so you control access.",
    )
    add_numbered(doc, [
        "In the Portal search bar (top), type Container registries and click the result.",
        "Click + Create at the top of the page.",
        "On the Basics tab, fill in the fields shown in the table below.",
        "Click Review + create then Create.",
        "Wait until the deployment shows Succeeded (about 30 seconds), then click Go to resource.",
    ])
    add_field_table(doc, [
        ("Subscription", "Your subscription"),
        ("Resource group", "Your existing resource group"),
        ("Registry name", "wcaganalyzeracr (must be globally unique, lowercase letters and numbers only — add a suffix if it is taken)"),
        ("Location", "Your preferred region (for example East US)"),
        ("Pricing plan", "Standard"),
    ])

    add_paragraph(doc, "Now enable the admin user (used in Step 5 so the Container App can pull the image):")
    add_numbered(doc, [
        "Inside your new registry, in the left menu under Settings, click Access keys.",
        "Toggle Admin user to Enabled.",
        "Leave this page open in a tab — you will copy the Username and password from here in Step 5.",
    ])
    add_callout(
        doc,
        "Why admin-enabled",
        "Easiest way to let the Container App pull the image on day one. "
        "You can switch to Managed Identity later (see Section 6.3) without redeploying the app.",
        color_hex="FFF7E0",
    )

    # ── Step 3: Build image ──
    add_heading(doc, "Step 3 — Build the image inside your ACR (using Cloud Shell)", level=2)
    add_paragraph(
        doc,
        "Why: this is the only step that uses a command. Azure builds the image in the cloud "
        "directly from the source zip — you do NOT need Docker installed, and the image never "
        "leaves your tenant. The command runs inside Cloud Shell, which is a tiny terminal that "
        "opens right inside the Portal browser.",
    )
    add_numbered(doc, [
        "At the very top of the Portal, click the >_ icon (Cloud Shell). It opens at the bottom of the screen.",
        "If asked to choose a shell, pick Bash.",
        "If this is your first time, accept the storage prompt (creates a tiny storage account for Cloud Shell).",
        "In the Cloud Shell toolbar, click the Upload/Download files icon then Upload.",
        "Select the source zip Sam sent you. It uploads to your Cloud Shell home directory.",
        "Run the three commands below, one at a time. The third command is the build itself — it takes 3 to 5 minutes and you will see logs scroll.",
    ])
    add_code_block(
        doc,
        "# 1. Unzip the source\n"
        "unzip wcag-analyzer-source.zip -d wcag-source\n\n"
        "# 2. Move into the unzipped folder (the one containing Dockerfile)\n"
        "cd wcag-source\n\n"
        "# 3. Build the image directly into your ACR (replace <YOUR-ACR-NAME>)\n"
        "az acr build --registry <YOUR-ACR-NAME> --image wcag-analyzer:v1 --file Dockerfile .",
        language_label="Cloud Shell (Bash)",
    )
    add_paragraph(doc, "When it finishes, you should see a line like Run ID: ca1 was successful after Xm Ys.")

    add_paragraph(doc, "Verify the image exists:")
    add_numbered(doc, [
        "Go back to your ACR resource. In the left menu under Services, click Repositories.",
        "You should see wcag-analyzer listed. Click it and you will see tag v1.",
    ])

    # ── Step 4: Container Apps Environment ──
    add_heading(doc, "Step 4 — Create the Container Apps Environment", level=2)
    add_paragraph(
        doc,
        "Why: the environment is the managed runtime substrate that will host the Container App. "
        "Create it once.",
    )
    add_numbered(doc, [
        "Portal search bar, type Container Apps Environment and click the result.",
        "Click + Create.",
        "Fill in the Basics tab as shown below.",
        "Click Review + create then Create.",
        "Wait for Succeeded (about 1 to 2 minutes).",
    ])
    add_field_table(doc, [
        ("Subscription", "Your subscription"),
        ("Resource group", "Your existing resource group"),
        ("Environment name", "wcag-analyzer-env"),
        ("Region", "Same region as your ACR (e.g. East US)"),
        ("Zone redundancy", "Disabled (you can enable later)"),
    ])
    add_callout(
        doc,
        "Optional during this step",
        "Azure may prompt you to enable Log Analytics on the Monitoring tab. You can leave this off "
        "for now — Section 6.1 covers turning it on later without redeploying.",
        color_hex="FFF7E0",
    )

    # ── Step 5: Create Container App ──
    add_heading(doc, "Step 5 — Create the Container App (the API itself)", level=2)
    add_paragraph(
        doc,
        "Why: this is the actual API. It runs the analyzer image and exposes an HTTPS endpoint.",
    )
    add_numbered(doc, [
        "Portal search bar, type Container Apps and click the result.",
        "Click + Create then Container App.",
    ])

    add_heading(doc, "Basics tab", level=3)
    add_field_table(doc, [
        ("Subscription", "Your subscription"),
        ("Resource group", "Your existing resource group"),
        ("Container app name", "wcag-analyzer-app"),
        ("Region", "Same region as ACR/environment"),
        ("Container Apps Environment", "wcag-analyzer-env (the one from Step 4)"),
    ])
    add_paragraph(doc, "Click Next: Container.")

    add_heading(doc, "Container tab", level=3)
    add_paragraph(doc, "Uncheck Use quickstart image so you can point to your own image.")
    add_field_table(doc, [
        ("Name", "wcag-analyzer"),
        ("Image source", "Azure Container Registry"),
        ("Registry", "Pick your ACR from the dropdown"),
        ("Image", "wcag-analyzer"),
        ("Image tag", "v1"),
        ("CPU and Memory", "1 CPU core, 2 GiB memory"),
    ])
    add_callout(
        doc,
        "Why those sizes",
        "1 CPU and 2 GiB is enough because LibreOffice and Tesseract are bundled into the image. "
        "Smaller sizes can cause OCR-related operations to fail under load.",
        color_hex="FFF7E0",
    )
    add_paragraph(doc, "Click Next: Bindings then Next: Ingress.")

    add_heading(doc, "Ingress tab", level=3)
    add_field_table(doc, [
        ("Ingress", "Enabled"),
        ("Ingress traffic", "Accepting traffic from anywhere"),
        ("Ingress type", "HTTP"),
        ("Client certificate mode", "Ignore"),
        ("Transport", "Auto"),
        ("Target port", "80"),
    ])
    add_paragraph(doc, "Click Review + create then Create.")
    add_paragraph(doc, "Wait until the deployment shows Succeeded (about 2 minutes), then click Go to resource.")

    # ── Step 6: Min replicas ──
    add_heading(doc, "Step 6 — Set minimum replicas to 1 (avoid cold starts)", level=2)
    add_paragraph(
        doc,
        "Why: by default, Container Apps can scale to zero, which makes the very first request after "
        "an idle period slow. Setting minimum replicas to 1 keeps one instance warm.",
    )
    add_numbered(doc, [
        "Inside your Container App, in the left menu under Application, click Revisions and replicas.",
        "Click the active revision (top of the list).",
        "Click Edit and deploy at the top.",
        "Go to the Scale tab.",
        "Set Min replicas to 1. Set Max replicas to 3.",
        "Click Create at the bottom. Azure deploys a new revision (about 30 seconds).",
    ])

    # ── Step 7: Get URL ──
    add_heading(doc, "Step 7 — Get the public URL", level=2)
    add_paragraph(doc, "Why: this URL is what you will hand back to Sam.")
    add_numbered(doc, [
        "Inside your Container App, click Overview in the left menu.",
        "On the right side of the Overview page, find the field labelled Application Url.",
        "Copy that URL (it looks like https://wcag-analyzer-app.<random>.eastus.azurecontainerapps.io).",
        "The full API endpoint is that URL with /api/analyze on the end.",
    ])

    # ── Step 8: Smoke test ──
    add_heading(doc, "Step 8 — Smoke test from Cloud Shell", level=2)
    add_paragraph(
        doc,
        "Why: confirms the container is healthy before we wire Copilot Studio. "
        "Easiest way is to upload a small DOCX into Cloud Shell and curl the endpoint.",
    )
    add_numbered(doc, [
        "Open Cloud Shell again from the Portal toolbar (>_ icon).",
        "Click the Upload icon and upload any small .docx file (e.g. test.docx).",
        "Run the command below, replacing <YOUR-FQDN> with the host part of the URL from Step 7 (no https://, no /api/analyze).",
    ])
    add_code_block(
        doc,
        'curl -X POST "https://<YOUR-FQDN>/api/analyze" \\\n'
        '  -F "file=@test.docx" \\\n'
        '  -o response.json\n\n'
        'head -c 1500 response.json',
        language_label="Cloud Shell (Bash)",
    )
    add_paragraph(
        doc,
        "Expected: JSON output containing confirmed_findings and possible_findings. "
        "First call may take a few seconds longer (cold start).",
    )

    # ── Step 9: Hand back ──
    add_heading(doc, "Step 9 — Send the URL back to Sam", level=2)
    add_paragraph(doc, "Reply with:")
    add_numbered(doc, [
        "The full API URL (https://<YOUR-FQDN>/api/analyze).",
        "Confirmation that Step 8 returned JSON (you can paste the first 20 lines).",
    ])
    add_paragraph(
        doc,
        "Sam will repoint the Power Automate flow to your URL. Nothing else is required from you.",
    )

    # ── Section 5 ────────────────────────────────────────────────────────
    add_heading(doc, "5. What each resource does (so you can defend it internally)", level=1)
    add_table(
        doc,
        headers=["Resource", "Purpose", "Cost shape"],
        rows=[
            ["Resource Group", "Administrative boundary you already own.", "Free (you already have it)."],
            ["Azure Container Registry (ACR)", "Stores the analyzer image inside your tenant.", "Small fixed monthly cost (Standard SKU)."],
            ["Container Apps Environment", "Managed runtime substrate for the app.", "Free; pay only for the apps inside it."],
            ["Azure Container App", "Runs the analyzer; serves the HTTPS API.", "Pay-per-second of CPU/memory used."],
        ],
    )

    # ════════════════════════════════════════════════════════════════════
    # NICE ADDITIONS
    # ════════════════════════════════════════════════════════════════════
    add_heading(doc, "6. Nice additions (optional, can be done later)", level=1)
    add_paragraph(
        doc,
        "These are not required to go live. Add them once the analyzer is running and you want richer "
        "operational visibility or stricter security.",
    )

    add_heading(doc, "6.1 Turn on Log Analytics (recommended)", level=2)
    add_paragraph(
        doc,
        "Why: gives you searchable logs, performance metrics, and the ability to set up alerts. "
        "Fully click-through in the Portal.",
    )
    add_numbered(doc, [
        "Portal search bar, type Log Analytics workspaces and click + Create.",
        "Resource group: your existing one. Name: wcag-analyzer-law. Region: same as your environment. Click Review + create then Create.",
        "Now go to your Container Apps Environment (wcag-analyzer-env from Step 4).",
        "In the left menu under Monitoring, click Logs.",
        "Choose Azure Log Analytics, then pick the workspace you just created (wcag-analyzer-law).",
        "Click Save.",
    ])
    add_paragraph(
        doc,
        "Logs from the Container App will start flowing into the workspace within a few minutes. "
        "You can query them in Logs (left menu, under Monitoring on the workspace).",
    )

    add_heading(doc, "6.2 Live log streaming (zero setup)", level=2)
    add_paragraph(doc, "Why: tail the running container in real time when something looks wrong.")
    add_numbered(doc, [
        "Inside your Container App, in the left menu under Monitoring, click Log stream.",
        "Pick the active replica from the dropdown. Logs scroll live in your browser.",
    ])

    add_heading(doc, "6.3 Switch from admin credentials to Managed Identity", level=2)
    add_paragraph(
        doc,
        "Why: removes the need to store ACR username/password on the app. Recommended once you are stable.",
    )
    add_numbered(doc, [
        "Inside your Container App, in the left menu under Settings, click Identity.",
        "Under System assigned, set Status to On then Save then Yes to confirm.",
        "Now go to your ACR (wcaganalyzeracr...).",
        "In the left menu, click Access control (IAM) then Add then Add role assignment.",
        "Role: AcrPull. Click Next.",
        "Assign access to: Managed Identity then Select members and pick your Container App. Click Select then Review + assign.",
        "Back in the Container App, in the left menu click Containers then Edit and deploy. On the Container tab, change registry authentication to Managed Identity then Create.",
    ])

    add_heading(doc, "6.4 Custom domain", level=2)
    add_paragraph(
        doc,
        "Why: friendlier URL than the default azurecontainerapps.io. "
        "Inside your Container App, go to Custom domains then Add custom domain. Optional and can be added at any time.",
    )

    # ── Section 7 ────────────────────────────────────────────────────────
    add_heading(doc, "7. Updating the image later", level=1)
    add_paragraph(doc, "When Sam ships a new version of the analyzer:")
    add_numbered(doc, [
        "Sam sends a new source zip.",
        "Open Cloud Shell, upload the new zip, unzip it, and re-run Step 3 with a new tag (e.g. wcag-analyzer:v2).",
        "Inside your Container App, in the left menu under Application, click Containers.",
        "Click Edit and deploy at the top.",
        "On the Container tab, change Image tag from v1 to v2.",
        "Click Create. Azure performs a zero-downtime revision swap.",
    ])

    # ── Section 8 ────────────────────────────────────────────────────────
    add_heading(doc, "8. If something fails", level=1)
    add_table(
        doc,
        headers=["Symptom", "Most likely cause", "How to fix"],
        rows=[
            ["az acr build error: Dockerfile not found", "Wrong working folder in Cloud Shell", "Run cd wcag-source (or the folder where Dockerfile lives) before re-running the build."],
            ["Container App stuck on Provisioning", "Image pull authentication failed", "Confirm Admin user is Enabled on the ACR Access keys page (Step 2 final part)."],
            ["502 / 503 from API URL", "Container is cold-starting", "Wait ~30 seconds and retry. Check Log stream (Section 6.2) for errors."],
            ["404 on /api/analyze", "Wrong path", "Path must be exactly /api/analyze (case-sensitive)."],
            ["Slow first response", "Min replicas is 0", "Re-do Step 6 and confirm Min replicas is set to 1."],
            ["Cloud Shell asks to create storage", "First-time setup", "Click Create storage and accept defaults — it is one-time."],
        ],
    )

    # ── Section 9 ────────────────────────────────────────────────────────
    add_heading(doc, "9. Summary for your records", level=1)
    add_paragraph(doc, "After this guide you will have created exactly:")
    add_bullets(doc, [
        "1 Azure Container Registry (holds the image).",
        "1 Container Apps Environment (managed runtime substrate).",
        "1 Container App (runs the analyzer, exposes the HTTPS API).",
    ])
    add_paragraph(
        doc,
        "All inside your existing Resource Group. No other Azure services are required for v1. "
        "Send the URL back to Sam and you are done.",
    )

    out_path = "NICK_HANDOFF_RUNBOOK_v2.docx"
    doc.save(out_path)
    print(f"Wrote: {out_path}")


if __name__ == "__main__":
    build()
