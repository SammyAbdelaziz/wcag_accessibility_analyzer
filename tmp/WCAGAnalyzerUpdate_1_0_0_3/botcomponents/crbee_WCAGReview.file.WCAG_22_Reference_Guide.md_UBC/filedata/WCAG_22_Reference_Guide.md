# WCAG 2.2 Accessibility Criteria Reference Guide

## Purpose
This document is the authoritative knowledge source for WCAG 2.2 accessibility reviews performed by this agent. All findings must reference criteria from this document.

## Severity Definitions
- **Critical**: Content is completely inaccessible to one or more user groups. Must fix immediately.
- **Serious**: Major barrier that significantly impacts usability for assistive technology users. Fix before release.
- **Moderate**: Noticeable issue that creates difficulty but does not completely block access. Fix in next cycle.
- **Minor**: Best-practice improvement that enhances accessibility but has low user impact. Fix when convenient.

## Key WCAG 2.2 Criteria for Document Review

### 1.1.1 Non-text Content (Level A)
- Requirement: All non-text content (images, charts, icons) must have text alternatives.
- Common failures: Images without alt text, decorative images not marked as decorative, complex charts without long descriptions.
- Pass example: Image with alt="Bar chart showing Q3 revenue: Product A $2M, Product B $1.5M".
- Fail example: Image with no alt attribute or alt="image1.png".
- Remediation: Add descriptive alt text to all meaningful images. Mark decorative images with alt="" or role="presentation".

### 1.3.1 Info and Relationships (Level A)
- Requirement: Information, structure, and relationships conveyed visually must be programmatically determinable.
- Common failures: Visual headings not tagged as headings, tables without header cells, lists not using list markup, bold used for emphasis without semantic meaning.
- Pass example: Document uses Heading 1, Heading 2, Heading 3 styles in correct hierarchy.
- Fail example: Text made large and bold manually instead of using heading styles.
- Remediation: Use built-in heading styles. Tag table headers. Use list formatting for lists.

### 1.3.2 Meaningful Sequence (Level A)
- Requirement: Reading order must be correct and logical when determined programmatically.
- Common failures: Content in floating text boxes read out of order, multi-column layouts with incorrect tab order, slides with overlapping elements.
- Pass example: Content reads top-to-bottom, left-to-right matching visual layout.
- Fail example: Title reads after body text due to layering order in PowerPoint.
- Remediation: Check reading order in accessibility checker. Reorder elements in selection pane.

### 1.4.1 Use of Color (Level A)
- Requirement: Color must not be the only visual means of conveying information.
- Common failures: Red/green status indicators without labels, links distinguished only by color, required fields marked only with red text.
- Pass example: Status shown as "Complete (green checkmark)" with both color and icon/text.
- Fail example: "Items in red are overdue" with no other indicator.
- Remediation: Add text labels, patterns, or icons alongside color coding.

### 1.4.3 Contrast (Minimum) (Level AA)
- Requirement: Text must have at least 4.5:1 contrast ratio against background. Large text (18pt or 14pt bold) requires 3:1.
- Common failures: Light gray text on white, white text on light-colored backgrounds, low-contrast placeholder text.
- Pass example: Black (#000000) text on white (#FFFFFF) background = 21:1 ratio.
- Fail example: Gray (#767676) text on white (#FFFFFF) background = 4.48:1 ratio (just below threshold).
- Remediation: Use a contrast checker tool. Darken text or lighten/darken background to meet ratio.

### 1.4.5 Images of Text (Level AA)
- Requirement: Do not use images to display text when actual text can achieve the same visual presentation.
- Common failures: Screenshots of text used instead of actual text, logos containing essential text without alternatives.
- Pass example: Styled heading using CSS/formatting instead of an image of text.
- Fail example: Screenshot of a table pasted as an image.
- Remediation: Replace images of text with actual formatted text. If unavoidable, provide full alt text.

### 2.1.1 Keyboard (Level A)
- Requirement: All functionality must be operable through a keyboard interface.
- Common failures: Custom controls only responding to mouse clicks, hover-only menus, drag-and-drop without keyboard alternative.
- Pass example: All buttons, links, and form controls reachable and operable via Tab, Enter, Space, and arrow keys.
- Fail example: Dropdown menu opens only on mouse hover.
- Remediation: Ensure all interactive elements are focusable and operable via keyboard.

### 2.4.2 Page Titled (Level A)
- Requirement: Pages and documents must have titles that describe their topic or purpose.
- Common failures: Untitled documents, generic titles like "Slide 1", filenames used as titles.
- Pass example: Document title: "Q3 2024 Accessibility Audit Report".
- Fail example: Document title: "Document1" or blank.
- Remediation: Set a descriptive title in document properties.

### 2.4.4 Link Purpose (In Context) (Level A)
- Requirement: The purpose of each link must be determinable from the link text or its context.
- Common failures: "Click here" links, "Read more" without context, bare URLs.
- Pass example: "Download the Q3 Accessibility Report (PDF, 2MB)".
- Fail example: "Click here" or "Read more".
- Remediation: Use descriptive link text that makes sense out of context.

### 2.4.6 Headings and Labels (Level AA)
- Requirement: Headings and labels must describe the topic or purpose of the content they introduce.
- Common failures: Vague headings like "Introduction" or "Overview" without specificity, repeated identical headings.
- Pass example: "Employee Benefits Enrollment Process" as a section heading.
- Fail example: "Section 1" as a heading.
- Remediation: Write headings that clearly describe their section content.

### 2.4.7 Focus Visible (Level AA)
- Requirement: Keyboard focus indicator must be visible on all interactive elements.
- Common failures: CSS outline:none removing focus indicators, custom styling hiding focus, low-contrast focus rings.
- Pass example: Blue outline appears around focused buttons and links.
- Fail example: No visible change when tabbing through interactive elements.
- Remediation: Ensure visible focus styles. Do not remove outline without providing alternative focus indicator.

### 3.1.1 Language of Page (Level A)
- Requirement: The default human language of the document must be programmatically determinable.
- Common failures: No language set in document properties, wrong language set for the content.
- Pass example: Document language set to "English (United States)" in properties.
- Fail example: Language field empty or set to wrong language.
- Remediation: Set the document language in file properties or HTML lang attribute.

### 3.3.1 Error Identification (Level A)
- Requirement: Input errors must be automatically detected and described to the user in text.
- Common failures: Form validation using only color, error messages not associated with fields, no error summary.
- Pass example: "Email address is required. Please enter a valid email in the format name@example.com."
- Fail example: Field border turns red with no text explanation.
- Remediation: Provide clear text error messages adjacent to or associated with the relevant field.

### 4.1.2 Name, Role, Value (Level A)
- Requirement: All user interface components must have accessible names and roles.
- Common failures: Buttons without labels, custom controls without ARIA roles, form fields without associated labels.
- Pass example: Button with aria-label="Close dialog" or visible label text.
- Fail example: Icon button with no accessible name.
- Remediation: Add labels, ARIA attributes, or visible text to all interactive controls.

## Review Limitations
- This is heuristic advisory review, not formal WCAG certification.
- Automated analysis cannot detect all accessibility issues (estimated 30-40% of WCAG criteria require manual testing).
- Color contrast analysis from document content may be approximate without pixel-level rendering.
- Reading order analysis depends on document structure metadata, not visual layout rendering.
- Confidence should be stated as high, medium, or low for each finding.
