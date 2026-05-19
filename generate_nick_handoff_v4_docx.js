const fs = require("fs");
const path = require("path");

let docx;

try {
  docx = require("docx");
} catch (error) {
  console.error("Missing dependency: docx");
  console.error("Install it with: npm install docx");
  process.exit(1);
}

const {
  Document,
  Packer,
  Paragraph,
  TextRun,
  HeadingLevel,
  AlignmentType,
  WidthType,
  Footer,
  PageNumber,
  LevelFormat,
  ShadingType,
  BorderStyle,
} = docx;

const inputPath = process.argv[2] || path.join(__dirname, "NICK_HANDOFF_RUNBOOK_v4.md");
const outputPath = process.argv[3] || path.join(__dirname, "NICK_HANDOFF_RUNBOOK_v4.docx");

function inlineRuns(text, options = {}) {
  const segments = text.split(/(`[^`]+`)/g).filter(Boolean);
  const runs = [];

  for (const segment of segments) {
    if (segment.startsWith("`") && segment.endsWith("`")) {
      runs.push(
        new TextRun({
          text: segment.slice(1, -1),
          font: "Consolas",
          size: options.size || 22,
        }),
      );
      continue;
    }

    runs.push(
      new TextRun({
        text: segment,
        bold: options.bold || false,
        italics: options.italics || false,
        size: options.size || 22,
      }),
    );
  }

  return runs;
}

function paragraphFromText(text, options = {}) {
  return new Paragraph({
    spacing: options.spacing || { after: 140 },
    children: inlineRuns(text, options),
    numbering: options.numbering,
    style: options.style,
    border: options.border,
    shading: options.shading,
  });
}

function buildDoc(markdown) {
  const lines = markdown.replace(/\r\n/g, "\n").split("\n");
  const children = [];
  let paragraphBuffer = [];
  let inCodeBlock = false;
  let codeLines = [];

  function flushParagraph() {
    if (!paragraphBuffer.length) {
      return;
    }

    children.push(
      paragraphFromText(paragraphBuffer.join(" "), {
        spacing: { after: 160 },
      }),
    );

    paragraphBuffer = [];
  }

  function flushCodeBlock() {
    if (!codeLines.length) {
      return;
    }

    for (const line of codeLines) {
      children.push(
        new Paragraph({
          shading: { fill: "F3F4F6", type: ShadingType.CLEAR },
          border: {
            left: { style: BorderStyle.SINGLE, size: 1, color: "D1D5DB" },
            right: { style: BorderStyle.SINGLE, size: 1, color: "D1D5DB" },
          },
          spacing: { before: 0, after: 0 },
          indent: { left: 240, right: 120 },
          children: [
            new TextRun({
              text: line || " ",
              font: "Consolas",
              size: 20,
            }),
          ],
        }),
      );
    }

    children.push(new Paragraph({ spacing: { after: 160 } }));
    codeLines = [];
  }

  for (const line of lines) {
    if (line.trim().startsWith("```")) {
      if (inCodeBlock) {
        flushCodeBlock();
      } else {
        flushParagraph();
      }
      inCodeBlock = !inCodeBlock;
      continue;
    }

    if (inCodeBlock) {
      codeLines.push(line);
      continue;
    }

    if (!line.trim()) {
      flushParagraph();
      continue;
    }

    if (line.startsWith("# ")) {
      flushParagraph();
      children.push(
        new Paragraph({
          heading: HeadingLevel.TITLE,
          spacing: { after: 220 },
          children: [
            new TextRun({
              text: line.slice(2),
              bold: true,
              size: 34,
              color: "1F3A5F",
            }),
          ],
        }),
      );
      continue;
    }

    if (line.startsWith("## ")) {
      flushParagraph();
      children.push(
        new Paragraph({
          heading: HeadingLevel.HEADING_1,
          spacing: { before: 240, after: 140 },
          border: {
            bottom: { style: BorderStyle.SINGLE, size: 6, color: "D9E2F2", space: 1 },
          },
          children: [
            new TextRun({
              text: line.slice(3),
              bold: true,
              size: 28,
              color: "1F3A5F",
            }),
          ],
        }),
      );
      continue;
    }

    if (line.startsWith("### ")) {
      flushParagraph();
      children.push(
        new Paragraph({
          heading: HeadingLevel.HEADING_2,
          spacing: { before: 180, after: 100 },
          children: [
            new TextRun({
              text: line.slice(4),
              bold: true,
              size: 24,
              color: "1F3A5F",
            }),
          ],
        }),
      );
      continue;
    }

    if (line.startsWith("- ")) {
      flushParagraph();
      children.push(
        paragraphFromText(line.slice(2), {
          numbering: { reference: "bullets", level: 0 },
          spacing: { after: 80 },
        }),
      );
      continue;
    }

    paragraphBuffer.push(line.trim());
  }

  flushParagraph();

  return new Document({
    numbering: {
      config: [
        {
          reference: "bullets",
          levels: [
            {
              level: 0,
              format: LevelFormat.BULLET,
              text: "•",
              alignment: AlignmentType.LEFT,
              style: {
                paragraph: {
                  indent: { left: 720, hanging: 360 },
                },
              },
            },
          ],
        },
      ],
    },
    styles: {
      default: {
        document: {
          run: {
            font: "Arial",
            size: 22,
          },
        },
      },
    },
    sections: [
      {
        properties: {
          page: {
            size: {
              width: 12240,
              height: 15840,
            },
            margin: {
              top: 1440,
              right: 1440,
              bottom: 1440,
              left: 1440,
            },
          },
        },
        footers: {
          default: new Footer({
            children: [
              new Paragraph({
                alignment: AlignmentType.RIGHT,
                children: [
                  new TextRun({ text: "Page ", size: 20, color: "666666" }),
                  new TextRun({ children: [PageNumber.CURRENT], size: 20, color: "666666" }),
                ],
              }),
            ],
          }),
        },
        children,
      },
    ],
  });
}

async function main() {
  const markdown = fs.readFileSync(inputPath, "utf8");
  const doc = buildDoc(markdown);
  const buffer = await Packer.toBuffer(doc);
  fs.writeFileSync(outputPath, buffer);
  console.log(`WROTE ${outputPath}`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});