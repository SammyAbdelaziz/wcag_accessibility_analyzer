const fs = require("fs");
const path = require("path");
const {
    AlignmentType,
    BorderStyle,
    Document,
    HeadingLevel,
    ImageRun,
    Packer,
    PageBreak,
    Paragraph,
    ShadingType,
    Table,
    TableCell,
    TableRow,
    TextRun,
    WidthType,
    LevelFormat,
} = require("docx");

const outputPath = path.join(__dirname, "WCAG_Analyzer_Capabilities_and_Process_Report.docx");
const assetsDir = path.join(__dirname, "assets");
const topologyImagePath = path.join(assetsDir, "architecture-topology-diagram.png");
const authFlowImagePath = path.join(assetsDir, "authenticated-request-flow-diagram.png");

const contentWidth = 9360;
const border = { style: BorderStyle.SINGLE, size: 1, color: "D0D7DE" };
const tableBorders = { top: border, bottom: border, left: border, right: border };

function heading(text, level) {
    return new Paragraph({
        heading: level,
        spacing: { before: 220, after: 120 },
        children: [new TextRun(text)],
    });
}

function body(text, options = {}) {
    return new Paragraph({
        spacing: { after: 140, line: 320 },
        ...options,
        children: [new TextRun({ text })],
    });
}

function bullet(text) {
    return new Paragraph({
        spacing: { after: 100, line: 280 },
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun(text)],
    });
}

function numbered(text) {
    return new Paragraph({
        spacing: { after: 100, line: 280 },
        numbering: { reference: "numbers", level: 0 },
        children: [new TextRun(text)],
    });
}

function caption(text) {
    return new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 60, after: 180 },
        children: [new TextRun({ text, italics: true, size: 20, color: "5F6B7A" })],
    });
}

function metricTable(headers, rows, columnWidths) {
    const headerRow = new TableRow({
        children: headers.map((headerText, index) => new TableCell({
            borders: tableBorders,
            width: { size: columnWidths[index], type: WidthType.DXA },
            shading: { fill: "EAF1F7", type: ShadingType.CLEAR },
            margins: { top: 80, bottom: 80, left: 120, right: 120 },
            children: [new Paragraph({
                spacing: { after: 40 },
                children: [new TextRun({ text: headerText, bold: true, color: "2F4B67" })],
            })],
        })),
    });

    const dataRows = rows.map((row) => new TableRow({
        children: row.map((cellText, index) => new TableCell({
            borders: tableBorders,
            width: { size: columnWidths[index], type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 120, right: 120 },
            children: [new Paragraph({
                spacing: { after: 40, line: 280 },
                children: [new TextRun(String(cellText))],
            })],
        })),
    }));

    return new Table({
        width: { size: contentWidth, type: WidthType.DXA },
        columnWidths,
        rows: [headerRow, ...dataRows],
    });
}

function figure(imagePath, width, height, title, description) {
    if (!fs.existsSync(imagePath)) {
        return [];
    }
    return [
        new Paragraph({
            alignment: AlignmentType.CENTER,
            spacing: { before: 120, after: 40 },
            children: [new ImageRun({
                type: "png",
                data: fs.readFileSync(imagePath),
                transformation: { width, height },
                altText: {
                    title,
                    description,
                    name: title,
                },
            })],
        }),
    ];
}

async function main() {
    fs.mkdirSync(path.dirname(outputPath), { recursive: true });

    const doc = new Document({
        title: "WCAG Analyzer Capabilities and Process Report",
        subject: "Current analyzer capabilities, process, confidence, and limitations",
        creator: "GitHub Copilot",
        description: "Current-state report for the WCAG Review Assistant analyzer stack.",
        styles: {
            default: { document: { run: { font: "Arial", size: 22, color: "1F2937" } } },
            paragraphStyles: [
                {
                    id: "Heading1",
                    name: "Heading 1",
                    basedOn: "Normal",
                    next: "Normal",
                    quickFormat: true,
                    run: { size: 34, bold: true, font: "Arial", color: "12324A" },
                    paragraph: { spacing: { before: 280, after: 140 }, outlineLevel: 0 },
                },
                {
                    id: "Heading2",
                    name: "Heading 2",
                    basedOn: "Normal",
                    next: "Normal",
                    quickFormat: true,
                    run: { size: 28, bold: true, font: "Arial", color: "12324A" },
                    paragraph: { spacing: { before: 220, after: 120 }, outlineLevel: 1 },
                },
                {
                    id: "Heading3",
                    name: "Heading 3",
                    basedOn: "Normal",
                    next: "Normal",
                    quickFormat: true,
                    run: { size: 24, bold: true, font: "Arial", color: "21506F" },
                    paragraph: { spacing: { before: 180, after: 90 }, outlineLevel: 2 },
                },
            ],
        },
        numbering: {
            config: [
                {
                    reference: "bullets",
                    levels: [{
                        level: 0,
                        format: LevelFormat.BULLET,
                        text: "\u2022",
                        alignment: AlignmentType.LEFT,
                        style: { paragraph: { indent: { left: 720, hanging: 360 } } },
                    }],
                },
                {
                    reference: "numbers",
                    levels: [{
                        level: 0,
                        format: LevelFormat.DECIMAL,
                        text: "%1.",
                        alignment: AlignmentType.LEFT,
                        style: { paragraph: { indent: { left: 720, hanging: 360 } } },
                    }],
                },
            ],
        },
        sections: [{
            properties: {
                page: {
                    size: { width: 12240, height: 15840 },
                    margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
                },
            },
            children: [
                new Paragraph({
                    heading: HeadingLevel.TITLE,
                    spacing: { after: 120 },
                    children: [new TextRun({ text: "WCAG Analyzer Capabilities and Process", bold: true, size: 40, color: "12324A" })],
                }),
                new Paragraph({
                    spacing: { after: 240 },
                    children: [new TextRun({ text: "Current-state report based on the codebase, regression suite, and architecture review as of 2026-05-07.", size: 24, color: "5F6B7A" })],
                }),
                body("This report explains what the current analyzer does well, how the end-to-end process works, where human review is still required, and where the current architecture deliberately stops. It is intended for engineering review, pilot-readiness discussions, and customer-facing capability framing."),
                metricTable(
                    ["Current metric", "Value"],
                    [
                        ["Supported inputs", "DOCX and PPTX"],
                        ["Rule inventory", "20 DOCX rule methods and 15 PPTX rule methods"],
                        ["Regression suite", "42 passing executable regression tests"],
                        ["Fixture corpus", "41 files across 8 fixture families"],
                        ["Confidence model", "Confirmed for XML/direct-calculation checks; Possible for heuristic review items"],
                        ["Primary runtime path", "Teams -> Copilot Studio -> Power Automate -> Azure Container App (Python 3.11)"],
                    ],
                    [2800, 6560],
                ),

                heading("Executive Summary", HeadingLevel.HEADING_1),
                body("The current analyzer is an OOXML-first accessibility engine for Office documents. Its strongest capability is structural accessibility analysis: checks that can be proven directly from document XML or derived deterministically from document properties such as color values, heading styles, table markup, and alt text attributes."),
                body("This makes the analyzer well suited for reliable, auditable findings on DOCX and PPTX files. It is less suited to questions that require rendered layout, runtime interaction, OCR, semantic understanding of images, or judgment about whether an existing description is good enough."),
                bullet("Use confirmed findings as fix-this issues when they are backed by direct XML inspection or deterministic calculation."),
                bullet("Use possible findings as review-first signals when they come from heuristics such as false-heading detection or image-of-text screening."),
                bullet("Use re-analysis after remediation as the primary verification loop; the regression suite proves stability against the sample corpus."),
                bullet("Use Word or PowerPoint native accessibility features as a secondary comparison point, not as the source of truth for analyzer behavior."),

                heading("End-to-End Process", HeadingLevel.HEADING_1),
                body("The current system routes document review through Copilot Studio orchestration and a Python backend hosted in Azure Container Apps. The analysis service returns structured JSON findings that the agent can explain, summarize, or feed into downstream remediation steps."),
                ...figure(
                    topologyImagePath,
                    620,
                    348,
                    "Current WCAG Review Assistant request topology",
                    "Teams sends files through Copilot Studio and Power Automate to the Azure Container App analysis engine, which returns JSON findings.",
                ),
                caption("Figure 1. Current request and response topology for the analyzer."),
                numbered("A user uploads a DOCX or PPTX file through the Teams-based agent experience."),
                numbered("Copilot Studio selects the relevant topic and orchestration path, then calls a Power Automate flow."),
                numbered("Power Automate sends the file to the Python analysis endpoint in Azure Container Apps."),
                numbered("The analyzer parses OOXML content in memory, extracts structural facts, evaluates rules, and assembles JSON findings."),
                numbered("The response flows back through Power Automate into Copilot Studio, where the agent explains the findings or starts remediation."),

                heading("How the Analyzer Works", HeadingLevel.HEADING_1),
                body("The analyzer does not inspect Office content as rendered pixels. Instead, it reads the Open XML package directly and builds an internal fact sheet about document structure, images, tables, hyperlinks, languages, styles, and layout-related metadata. Rules operate on those extracted facts."),
                metricTable(
                    ["Pipeline step", "What happens", "Why it matters"],
                    [
                        ["Package parse", "Load the DOCX/PPTX package and parse the relevant XML parts in memory.", "Keeps analysis deterministic and auditable."],
                        ["Fact extraction", "Walk paragraphs, runs, images, tables, hyperlinks, titles, and language markers.", "Normalizes document structure into rule-friendly data."],
                        ["Rule evaluation", "Run WCAG-oriented checks over the extracted facts.", "Separates structural certainty from heuristic inference."],
                        ["Confidence tagging", "Mark findings as Confirmed or Possible.", "Tells users whether to fix immediately or review manually."],
                        ["JSON serialization", "Return criterion IDs, severity, issue text, evidence, location, remediation steps, remediation IDs, and metadata.", "Supports agent explanation and downstream remediation workflows."],
                    ],
                    [1900, 3600, 3860],
                ),

                heading("Current Capability Profile", HeadingLevel.HEADING_1),
                body("The rule inventory currently spans 35 analyzer methods across DOCX and PPTX. Some methods represent direct WCAG checks, while others support structural validation or heuristic review paths. The engine is strongest where accessibility conditions are explicit in XML or can be calculated directly from extracted values."),
                body("It is also important to be honest about what these numbers mean. A rule method is not the same thing as a distinct user-facing capability, and the fixture corpus is not the same thing as production telemetry. The table below is a prioritization aid based on engineering judgment, the current sample corpus, and repeated inspection of real Office authoring patterns. It is not a statistical claim about how often customer documents fail in the wild."),

                heading("What we cover today and how likely it is to appear", HeadingLevel.HEADING_2),
                metricTable(
                    ["Area covered today", "Detection mode", "How likely users are to encounter it", "Why it commonly appears"],
                    [
                        ["Missing document or presentation title", "Confirmed", "Common", "Drafts, generated files, and copied templates often omit the core title property."],
                        ["Missing alt text or missing decorative intent", "Confirmed", "Common", "Images are frequently pasted without accessibility metadata or left visually decorative without being marked that way."],
                        ["Heading hierarchy problems or heading-style misuse", "Confirmed or Possible", "Very common", "Authors often bold text manually, skip levels, or restructure content without reapplying heading styles."],
                        ["Low contrast text", "Confirmed", "Occasional to common", "Brand colors, theme overrides, and copied slide or document snippets often reduce contrast below WCAG thresholds."],
                        ["Table header problems", "Confirmed", "Occasional", "Data-heavy documents often use tables visually without explicit semantic header markup."],
                        ["Generic hyperlink text", "Confirmed", "Common", "Raw URLs, learn more, and click here remain common authoring shortcuts."],
                        ["Missing default document language", "Confirmed", "Occasional", "This appears more often in generated files, older templates, or documents assembled from copied content."],
                        ["Forms or content controls without descriptive titles", "Confirmed", "Uncommon to occasional", "Only relevant when the document uses real Word form fields or content controls."],
                        ["Image-of-text, mixed language, or false-heading heuristics", "Possible", "Occasional", "These patterns appear regularly, but author intent cannot always be proven from XML alone."],
                    ],
                    [2400, 1600, 1700, 3660],
                ),

                heading("High-confidence checks", HeadingLevel.HEADING_2),
                bullet("DOCX: document title presence, default document language, image alt text presence, decorative-image markup, heading hierarchy, table header markup, text contrast, and non-descriptive hyperlink text."),
                bullet("DOCX: form-control label presence and several structural sequence checks where XML evidence is explicit."),
                bullet("PPTX: presentation title, slide title presence, shape/image alt text, text contrast, link text checks, and structural validation through the object model."),
                bullet("For these checks, findings include evidence and locations that can be independently verified against the file."),

                heading("Review-needed checks", HeadingLevel.HEADING_2),
                bullet("DOCX: false headings, mixed-language review, and images-of-text screening."),
                bullet("PPTX: background-image advisories, chart review, complex reading order, and list-structure review on visually rich slides."),
                bullet("These are useful signals, but they remain review-first because intent and semantics cannot always be proven from XML alone."),

                heading("How Good It Is Today", HeadingLevel.HEADING_1),
                body("The strongest evidence for current quality is the executable regression suite. After the latest rule refinements, the suite passes 42 tests over a 41-file fixture corpus. That corpus includes broken and corrected samples, duplicate-family variants, and mixed-quality controls designed to catch both false negatives and false positives."),
                metricTable(
                    ["Evidence area", "Current status", "Meaning"],
                    [
                        ["Regression suite", "42 tests passing", "The analyzer is stable against the known sample corpus."],
                        ["Fixture corpus", "41 files / 8 families", "Coverage spans DOCX and PPTX issue families used in demos and manual review."],
                        ["Broken disability sample", "4 confirmed, 2 possible", "Current output aligns with XML audit after removing the old language false positive."],
                        ["Corrected disability sample", "2 confirmed, 0 possible", "Current output now catches the remaining heading gap and document title issue only."],
                        ["Mixed-quality controls safety check", "Still flags missing title and missing language", "The language-rule refinement did not suppress genuine language-missing cases."],
                    ],
                    [2600, 2100, 4660],
                ),
                body("A key operating distinction is that confirmed findings are grounded in direct evidence. They are appropriate for immediate remediation. Possible findings remain valuable, but they should be reviewed in context before the user acts on them."),

                heading("Why some things are still out of reach", HeadingLevel.HEADING_1),
                body("The analyzer's current architecture is static and package-based. It reads Office XML, builds facts, and evaluates rules without rendering the page like a user sees it or executing document behavior at runtime. That design is exactly why the high-confidence checks are trustworthy, but it is also why some categories remain out of reach or only partially covered."),
                metricTable(
                    ["Gap or weak spot", "Why the current analyzer cannot fully prove it", "What that problem looks like in a real file", "What would close the gap"],
                    [
                        ["Alt-text quality", "The package tells us whether alt text exists, not whether the wording is useful.", "A chart has alt text set to image or graphic, which technically exists but still fails users.", "Human review or image-semantic analysis."],
                        ["Text inside images", "The analyzer does not OCR image pixels.", "A screenshot contains labels, numbers, or error messages that do not appear anywhere in the document text.", "OCR or multimodal image analysis."],
                        ["Rendered layout and reflow", "XML structure does not tell us how content wraps, overlaps, or scrolls at zoomed or narrow viewports.", "A text box overlaps body text at 200 percent zoom or requires horizontal scrolling on a small screen.", "A rendering pipeline with viewport-based validation."],
                        ["Actual reading order impact", "Anchors and shapes can be detected, but the true assistive-technology reading experience depends on rendered order and object relationships.", "A floating box is visually off to the side but is announced before the paragraph it belongs to.", "Rendering plus screen-reader or accessibility-tree validation."],
                        ["Color-only meaning", "We can inspect colors, but not always whether color is the only cue that conveys meaning.", "Red and green status indicators appear without labels, icons, or text alternatives.", "Rendered visual analysis plus manual review."],
                        ["Runtime interactions or media behavior", "Static Office files do not expose executed behavior through OOXML alone.", "An embedded object, macro, or media asset behaves differently when opened or played than the package suggests.", "Runtime harnesses, media inspection, or execution-aware tooling."],
                        ["Semantic correctness", "Structure can be valid without meaning being good, and meaning can be bad without breaking XML rules.", "A heading sequence is formally legal, but the labels still do not describe the actual content sections well.", "Human accessibility review."],
                    ],
                    [1900, 2500, 2500, 2460],
                ),
                body("Put plainly: when we say the analyzer cannot do something today, that is usually because the evidence required is not present in OOXML alone. The missing capability is not just an unimplemented if-statement. It often requires a different class of system altogether, such as OCR, rendering, runtime execution, or assistive-technology validation."),

                heading("What the Analyzer Does Not Do Well", HeadingLevel.HEADING_1),
                body("The analyzer is deliberately not a full rendered accessibility simulator. It does not open the document the way a user sees it on screen and it does not execute interactive behaviors. That creates a practical ceiling on static analysis coverage and explains where human review or future architectural expansion is still required."),
                bullet("It does not judge whether existing alt text is meaningful, complete, or semantically correct; it primarily checks presence, emptiness, or decorative intent."),
                bullet("It does not perform OCR or determine whether text embedded inside an image fully duplicates nearby text."),
                bullet("It does not analyze rendered layout, reflow, overlap, target size, or browser-like focus behavior."),
                bullet("It does not execute runtime interactions such as form submission flows, keyboard shortcut handlers, or media playback."),
                bullet("It does not currently support PDF as a first-class analysis surface."),
                bullet("It cannot replace screen-reader validation or human accessibility review for contextual and semantic quality decisions."),
                body("The broader architecture work in the repository already frames this as a practical ceiling problem: without a rendering engine, runtime harness, OCR, and ML-style semantic analysis, static Office analysis hits a hard limit before full WCAG coverage."),

                heading("Deployment and Security Model", HeadingLevel.HEADING_1),
                body("The production path is customer-owned deployment. The analyzers live in a Python backend hosted in Azure Container Apps, while the conversational layer lives in a Copilot Studio solution and Power Automate flow set. The recommended hardened path adds Microsoft Entra ID, Easy Auth, Key Vault, and Log Analytics so API calls are authenticated and auditable."),
                ...figure(
                    authFlowImagePath,
                    620,
                    330,
                    "Authenticated request flow for production deployment",
                    "Power Automate acquires a Microsoft Entra token and calls the Azure Container App through Easy Auth; Key Vault and Log Analytics support secrets and telemetry.",
                ),
                caption("Figure 2. Recommended authenticated request path for customer-owned deployment."),
                bullet("Copilot Studio provides orchestration and channel flexibility, while the same backend serves all channels."),
                bullet("Power Automate or a custom connector handles the service call and carries request state."),
                bullet("Easy Auth and Entra ID remove the need for anonymous endpoints or custom token validation logic."),
                bullet("Key Vault and Log Analytics provide the minimum enterprise-grade baseline for secret handling and auditability."),

                heading("Comparison with Microsoft Office Accessibility Checker", HeadingLevel.HEADING_1),
                body("We can compare the analyzer against Word's Accessibility Checker, but the comparison needs to be exact and honest. In this environment, we did not automate the native Accessibility Checker pane itself or scrape its results list programmatically. Word's COM surface exposed document state, but not a reliable API for the checker findings output. Our comparison is therefore based on three things: direct Word object-model inspection, Microsoft's published Accessibility Checker rule documentation, and side-by-side analysis of the broken and corrected sample files."),
                metricTable(
                    ["Comparison area", "Analyzer today", "Word Accessibility Checker"],
                    [
                        ["Missing alt text", "Flags absent or empty alt text directly from OOXML and respects decorative markup where present.", "Explicitly documented by Microsoft as a checker error for Word files with non-text objects."],
                        ["Heading styles and hierarchy", "Flags true hierarchy gaps and can also raise review-needed signals for heading-like Normal text.", "Microsoft explicitly documents heading-style usage as a Word checker tip; it emphasizes built-in headings but is less backend-oriented in its output."],
                        ["Form field titles", "Can inspect DOCX form/content-control metadata when present.", "Microsoft explicitly documents missing form titles as a Word checker error."],
                        ["Table header structure", "Reads OOXML table markup directly and can identify missing headers.", "Microsoft explicitly documents table header information as a checker error and simple table structure as a warning."],
                        ["Contrast", "Calculates contrast from extracted colors and flags deterministic failures.", "Microsoft documents contrast checks in Word, but it evaluates within the Office authoring context rather than as JSON output."],
                        ["Document title and language metadata", "Checks OOXML metadata directly and can return structured findings for missing values.", "Microsoft guidance emphasizes accessible titles and headings, but published checker rules are less explicit about every metadata case, especially document language."],
                        ["Automation and evidence", "Returns JSON findings with criterion IDs, evidence, remediation IDs, and locations for downstream workflows.", "Designed for interactive authoring assistance inside Office rather than backend automation output."],
                        ["Visual context while authoring", "Does not show the user the live Office editing surface.", "Strong here: issues appear in the Office UI while the author edits the file."],
                    ],
                    [2200, 3600, 3560],
                ),
                body("The practical takeaway from our side-by-side review is that there is meaningful overlap, but not perfect equivalence. Word is excellent at in-editor guidance. The analyzer is stronger at repeatable backend processing, JSON serialization, rule-level evidence, and regression-backed stability. On the sample documents we reviewed, overlap was strongest on missing alt text, heading-style usage, table semantics, and contrast. The analyzer also surfaced OOXML metadata issues that Word does not always document or expose in the same way."),
                body("Microsoft also explicitly states that the Accessibility Checker does not catch everything. That is consistent with our own position: neither tool should be marketed as a complete replacement for human accessibility review. The honest message is that Office gives interactive authoring guidance, while the analyzer gives automatable, evidence-based backend analysis. They are complementary, not interchangeable."),

                heading("Recommended Operating Model", HeadingLevel.HEADING_1),
                numbered("Treat confirmed findings as the main remediation queue because they are backed by direct evidence."),
                numbered("Treat possible findings as manual-review candidates and validate them in context before changing content."),
                numbered("Re-run the analyzer after each remediation pass and compare findings by remediation ID to verify closure."),
                numbered("Keep the fixture corpus and executable regression tests current as rules evolve so confidence claims remain honest."),
                numbered("Use Microsoft Office accessibility tooling as a comparison aid when helpful, but keep the analyzer's regression suite and XML audit as the primary acceptance bar for backend behavior."),

                heading("Next Refinement Priorities", HeadingLevel.HEADING_1),
                bullet("Keep the broken and corrected disability samples locked in the regression suite as exact behavior baselines."),
                bullet("Continue adding targeted regression coverage for language handling, heading-structure edge cases, and corrected documents."),
                bullet("Expand beyond static OOXML analysis with rendered-layout checks, OCR-assisted image review, and richer form validation where the use case justifies the extra complexity."),
                bullet("Add a dedicated PDF path only when the team is ready to support a separate parsing and validation architecture."),

                new Paragraph({ children: [new PageBreak()] }),
                heading("Closing Assessment", HeadingLevel.HEADING_1),
                body("The current analyzer is credible where it is strongest: structural, auditable Office accessibility checks that can be backed by XML evidence or deterministic calculations. It is not a universal accessibility oracle, and the document should be presented that way. Its value today is that it provides dependable guidance on a meaningful slice of accessibility problems, integrates cleanly into the Copilot Studio flow, and now has executable regression coverage for the sample documents used to calibrate real-world behavior."),
                body("For pilot and engineering review, the right message is not that the analyzer catches everything. The right message is that it catches the right kinds of issues reliably, explains what it found, and is explicit about where human review still matters."),
            ],
        }],
    });

    const buffer = await Packer.toBuffer(doc);
    fs.writeFileSync(outputPath, buffer);
    console.log(outputPath);
}

main().catch((error) => {
    console.error(error);
    process.exit(1);
});