# Copilot Studio Integration Guide
## Making the WCAG Analyzer a Production-Ready SaaS Component

**Date**: 2026-05-08  
**Scope**: How to integrate 81-rule analyzer into Copilot Studio orchestration  
**Audience**: Integration engineer, Copilot Studio author, operations team

---

## Executive Summary: Integration Strategy

```
Current State:
  ├─ WCAG Analyzer (Python, local development)
  ├─ Copilot Studio agent (Teams-based)
  └─ Power Automate flow (placeholder)
        ❌ Not integrated yet

Target State (Week 8):
  ├─ WCAG Analyzer (containerized, in Azure)
  ├─ Copilot Studio agent (multi-topic, intelligent routing)
  ├─ Power Automate flow (production-hardened)
  └─ API Management layer (rate limiting, versioning)
        ✅ Full end-to-end integration

Integration Effort: 4 weeks (Weeks 5–8)
Complexity: Medium (straightforward connector, moderate Copilot Studio config)
Risk: Low (non-breaking, graceful fallbacks)
```

---

## Part 1: API Contract (Foundation for Integration)

### What the Copilot Studio Agent Needs from the Analyzer

The agent must call these endpoints (via Power Automate):

#### Endpoint 1: /api/analyze (Single Document)

```http
POST /api/analyze HTTP/1.1
Host: wcag-analyzer.azurecontainerapps.io
Content-Type: application/json
Authorization: Bearer {entra_id_token}

{
  "file_content": "UEsDBBQABgAIAAAAIQBjq...{base64 DOCX}",
  "document_type": "docx",
  "wcag_level": "AA",
  "return_remediation": true,
  "include_evidence": true
}

HTTP/1.1 200 OK
Content-Type: application/json

{
  "status": "success",
  "document_id": "doc_001",
  "findings": [
    {
      "id": "f_001",
      "rule_id": "1.1.1",
      "wcag_level": "A",
      "principle": "Perceivable",
      "guideline": "1.1",
      "criterion": "1.1.1",
      "severity": "CRITICAL",
      "category": "Images and graphics",
      "message": "Image missing alt text",
      "element_id": "img_001",
      "element_type": "image",
      "element_location": {
        "page": 1,
        "paragraph": 3,
        "placeholder": "Figure 1"
      },
      "evidence": "Found <v:imagedata r:embed='rId4'/> without alt text attribute",
      "remediation": {
        "rule_id": "1.1.1",
        "steps": [
          "Select the image in Microsoft Word",
          "Right-click and choose 'Alt Text'",
          "Describe the image content (not just 'image' or 'picture')",
          "Click OK"
        ],
        "example": {
          "before": "<v:imagedata r:embed='rId4'/>",
          "after": "<v:imagedata r:embed='rId4'/>\n<wp:docPr alt='Bar chart showing sales growth 2023-2026'/>",
          "explanation": "Alt text should describe the meaning, not the type"
        },
        "auto_fix_available": false,
        "estimated_fix_time_seconds": 30
      }
    }
  ],
  "summary": {
    "total_violations": 7,
    "by_severity": {
      "CRITICAL": 2,
      "HIGH": 3,
      "MEDIUM": 2,
      "LOW": 0
    },
    "by_principle": {
      "Perceivable": 4,
      "Operable": 1,
      "Understandable": 1,
      "Robust": 1
    },
    "compliance_percentage": 62,
    "analysis_time_ms": 234,
    "analyzer_version": "2.1.0"
  }
}
```

#### Endpoint 2: /api/remediate (Apply Fix)

```http
POST /api/remediate HTTP/1.1
Host: wcag-analyzer.azurecontainerapps.io
Content-Type: application/json
Authorization: Bearer {entra_id_token}

{
  "file_content": "UEsDBBQABgAIAAAAIQBjq...{base64 DOCX}",
  "document_type": "docx",
  "finding_id": "f_001",
  "element_id": "img_001",
  "rule_id": "1.1.1",
  "remediation_strategy": "manual",
  "user_input": {
    "alt_text": "Bar chart showing sales growth from 2023 to 2026"
  },
  "verify_after_fix": true
}

HTTP/1.1 200 OK
Content-Type: application/json

{
  "status": "success",
  "file_content": "UEsDBBQABgAIAAAAIQBjq...{base64 DOCX, updated}",
  "changes_made": [
    {
      "element_id": "img_001",
      "change": "Added alt text: 'Bar chart showing sales growth from 2023 to 2026'",
      "status": "applied"
    }
  ],
  "reanalysis": {
    "findings": [
      // Full re-analysis of the document after fix
      // Should show finding f_001 is now resolved
    ],
    "summary": {
      "total_violations": 6,  // One fewer
      "compliance_percentage": 71
    }
  }
}
```

#### Endpoint 3: /api/analyze/batch (Multiple Documents)

```http
POST /api/analyze/batch HTTP/1.1
Host: wcag-analyzer.azurecontainerapps.io
Content-Type: application/json
Authorization: Bearer {entra_id_token}

{
  "batch_id": "batch_001",
  "documents": [
    {
      "document_id": "doc_001",
      "file_content": "UEsDBBQABgAI...{base64 DOCX}",
      "document_type": "docx"
    },
    {
      "document_id": "doc_002",
      "file_content": "UEsDBBQABgAI...{base64 PPTX}",
      "document_type": "pptx"
    }
  ],
  "wcag_level": "AA",
  "return_remediation": false,
  "processing_mode": "parallel"
}

HTTP/1.1 202 Accepted
Content-Type: application/json
Location: /api/batch/batch_001/status

{
  "batch_id": "batch_001",
  "status": "queued",
  "documents_queued": 2,
  "estimated_completion_minutes": 2,
  "status_url": "/api/batch/batch_001/status",
  "results_url": "/api/batch/batch_001/results"
}

// Poll for status:
GET /api/batch/batch_001/status
→ {
  "batch_id": "batch_001",
  "status": "in_progress",
  "processed": 1,
  "remaining": 1,
  "estimated_completion_seconds": 60
}

// Get results when done:
GET /api/batch/batch_001/results
→ {
  "batch_id": "batch_001",
  "status": "completed",
  "results": [
    {
      "document_id": "doc_001",
      "status": "success",
      "findings": [ ... ]
    },
    {
      "document_id": "doc_002",
      "status": "success",
      "findings": [ ... ]
    }
  ],
  "summary": {
    "total_documents": 2,
    "successful": 2,
    "failed": 0,
    "total_violations": 14,
    "average_compliance": 65
  }
}
```

### Error Handling

```http
HTTP/1.1 400 Bad Request
{
  "error": "invalid_document_type",
  "message": "Document type 'doc' is not supported. Supported types: docx, pptx, pdf, xlsx, html",
  "supported_formats": ["docx", "pptx", "pdf", "xlsx", "html"]
}

HTTP/1.1 401 Unauthorized
{
  "error": "invalid_token",
  "message": "Token expired or invalid. Please re-authenticate."
}

HTTP/1.1 413 Payload Too Large
{
  "error": "file_too_large",
  "message": "File size (25MB) exceeds maximum (20MB)",
  "max_size_mb": 20
}

HTTP/1.1 429 Too Many Requests
{
  "error": "rate_limit_exceeded",
  "message": "Your customer has exceeded 100 analysis requests per minute",
  "retry_after_seconds": 60
}

HTTP/1.1 500 Internal Server Error
{
  "error": "analyzer_failure",
  "message": "Unexpected error while analyzing document. Please try again.",
  "request_id": "req_abc123def456",
  "support_url": "https://support.example.com/req_abc123def456"
}
```

---

## Part 2: Power Automate Connector (Integration Layer)

### Connector Definition (Week 6 Deliverable)

```yaml
# power-automate-wcag-connector.yaml
name: WCAG Analyzer Connector
description: Analyze documents for WCAG accessibility issues and get remediation guidance
publisher: Your Organization

auth:
  type: oauth2
  aadResource: https://wcag-analyzer.azurecontainerapps.io
  scopes:
    - analyze
    - remediate

baseUrl: https://wcag-analyzer.azurecontainerapps.io

actions:
  - id: AnalyzeDocument
    displayName: Analyze Document
    description: Scan a document for WCAG accessibility violations
    inputs:
      - name: file_content
        displayName: Document File
        type: file
        required: true
        help: "Upload a Word, PowerPoint, PDF, Excel, or HTML document"
      
      - name: document_type
        displayName: Document Type
        type: string
        required: true
        default: docx
        enum: [docx, pptx, pdf, xlsx, html]
        help: "Select the document type (usually auto-detected)"
      
      - name: wcag_level
        displayName: WCAG Compliance Level
        type: string
        required: false
        default: AA
        enum: [A, AA, AAA]
        help: "A=Basic, AA=Standard (recommended), AAA=Enhanced"
      
      - name: return_remediation
        displayName: Include Fix Guidance
        type: boolean
        required: false
        default: true
        help: "Include step-by-step remediation for each issue"
    
    outputs:
      - name: findings
        type: array[object]
        items:
          - name: id
            type: string
          - name: rule_id
            type: string
          - name: severity
            type: string
          - name: message
            type: string
          - name: element_location
            type: object
          - name: remediation
            type: object
      
      - name: summary
        type: object
        items:
          - name: total_violations
            type: integer
          - name: by_severity
            type: object
          - name: compliance_percentage
            type: number
  
  - id: RemediateFinding
    displayName: Fix a Finding
    description: Apply a fix to a specific accessibility issue
    inputs:
      - name: file_content
        displayName: Updated Document
        type: file
        required: true
      
      - name: finding_id
        displayName: Finding ID
        type: string
        required: true
      
      - name: rule_id
        displayName: Rule ID
        type: string
        required: true
      
      - name: remediation_text
        displayName: Remediation Text
        type: string
        required: false
        help: "Your input to fix the issue (e.g., alt text for images)"
    
    outputs:
      - name: success
        type: boolean
      - name: file_content
        type: file
      - name: changes_made
        type: array[string]
      - name: reanalysis
        type: object

  - id: AnalyzeBatch
    displayName: Analyze Multiple Documents
    description: Scan a folder or list of documents
    inputs:
      - name: documents
        displayName: Documents
        type: array[file]
        required: true
    
    outputs:
      - name: batch_id
        type: string
      - name: status_url
        type: string
      - name: results_url
        type: string
      - name: estimated_completion_minutes
        type: integer
  
  - name: GetBatchStatus
    displayName: Check Batch Status
    inputs:
      - name: batch_id
        type: string
        required: true
    outputs:
      - name: status
        type: string
      - name: progress_percent
        type: number
      - name: estimated_remaining_seconds
        type: integer
```

### Power Automate Flow Examples

**Flow 1: Analyze Single Document (Synchronous)**

```
Trigger: Manual trigger or Teams/SharePoint
┌──────────────────────────────┐
│ User Action: Upload Document │
└──────┬───────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Action: Initialize variable "findings_list" │
│ Value: empty array                           │
└──────┬───────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Action: Call WCAG Analyzer (AnalyzeDocument)│
│ - file_content: [uploaded file]             │
│ - wcag_level: AA                            │
│ - return_remediation: true                  │
└──────┬───────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Decision: Success?                           │
├──────────────────────────────────────────────┤
│ YES → Continue                               │
│ NO  → Show error and exit                    │
└──────┬───────────────────────────────────────┘
       ↓ (YES)
┌──────────────────────────────────────────────┐
│ Action: Create Adaptive Card                 │
│ - Title: "WCAG Scan Results"                 │
│ - Summary: X critical, Y high, Z medium      │
│ - Action buttons:                            │
│   * "View Details"                           │
│   * "Start Remediation"                      │
│   * "Export Report"                          │
└──────┬───────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Action: Post card to Teams (to user)         │
│ (or save to SharePoint, send email, etc.)    │
└──────────────────────────────────────────────┘
```

**Flow 2: Remediate Finding (Apply Fix)**

```
Trigger: User clicks "Fix This" on a finding
┌──────────────────────────────────────────────┐
│ Get finding details from card context        │
│ - finding_id, rule_id, element_id           │
└──────┬───────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Action: Ask user for input (if needed)       │
│ "Enter alt text for this image:"             │
└──────┬───────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Action: Call WCAG Analyzer (RemediateFinding)│
│ - file_content: [document]                   │
│ - finding_id: [from context]                 │
│ - remediation_text: [user input]             │
└──────┬───────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Decision: Success?                           │
├──────────────────────────────────────────────┤
│ YES → Show "Fixed!" and updated findings     │
│ NO  → Show error, suggest manual fix         │
└──────┬───────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Action: Save updated file to SharePoint      │
│ Filename: "[original]_FIXED_2026-05-08.docx"│
└──────┬───────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────┐
│ Action: Post "Fix Applied" card to Teams     │
│ - Before: 7 violations, 62% compliant        │
│ - After: 6 violations, 71% compliant         │
│ - Next button: "Fix Next Issue"              │
└──────────────────────────────────────────────┘
```

**Flow 3: Batch Process (Asynchronous)**

```
Trigger: User selects SharePoint folder
┌──────────────────────────────────────────────────┐
│ Ask: "Scan all documents or just recently updated?│
│ Answer: "All"                                    │
└──────┬───────────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────────┐
│ Action: List files from SharePoint folder        │
│ Result: 47 documents (DOCX, PPTX, PDF, XLSX)    │
└──────┬───────────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────────┐
│ Action: Call WCAG Analyzer (AnalyzeBatch)       │
│ - documents: [list of 47 files]                 │
│ - processing_mode: parallel                      │
│ Response: batch_id, status_url                   │
└──────┬───────────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────────┐
│ Action: Post "Batch started" card to Teams      │
│ "Analyzing 47 documents... 0% complete"         │
│ Refresh button to check progress                │
└──────┬───────────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────────┐
│ Loop: Every 30 seconds                           │
│ - Call GetBatchStatus(batch_id)                 │
│ - If done → Continue                            │
│ - If not done → Wait 30 sec, try again         │
└──────┬───────────────────────────────────────────┘
       ↓ (Status = "completed")
┌──────────────────────────────────────────────────┐
│ Action: Get batch results                        │
│ - Total: 47 documents                           │
│ - Compliant (0 issues): 12 (25%)                │
│ - Minor fixes (1-5 issues): 23 (49%)            │
│ - Major issues (6+ issues): 12 (26%)            │
└──────┬───────────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────────┐
│ Action: Save report to SharePoint                │
│ Filename: "Batch_Scan_2026-05-08_Results.csv"  │
│                                                  │
│ CSV format:                                      │
│ Filename | Type | Violations | Severity | Status│
│ doc1.docx| DOCX | 3          | MEDIUM   | OPEN │
│ doc2.pptx| PPTX | 1          | HIGH     | OPEN │
│ ...                                             │
└──────┬───────────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────────┐
│ Action: Post summary to Teams                    │
│ "Batch scan complete: 47 documents scanned"      │
│ "12 fully compliant, 23 minor fixes, 12 major"  │
│ Link: Download full report                       │
│ Link: Create action items in Teams               │
└──────────────────────────────────────────────────┘
```

---

## Part 3: Copilot Studio Agent Configuration

### Multi-Topic Agent Structure (Week 7 Deliverable)

```yaml
# wcag-analyzer-agent.yaml (Copilot Studio definition)
kind: Copilot
metadata:
  name: wcag-accessibility-analyzer
  displayName: WCAG Accessibility Analyzer
  version: 1.0
  publisher: Your Organization

configuration:
  channels:
    - Teams
    - Outlook  # In-email analysis via Copilot
    - SharePoint

  instructions: |
    You are a WCAG accessibility expert helping users analyze documents and improve accessibility.
    
    Your core capabilities:
    1. Analyze documents (Word, PowerPoint, PDF, Excel, HTML)
    2. Explain violations in plain language
    3. Provide step-by-step remediation guidance
    4. Track compliance improvements
    
    Tone: Helpful, non-judgmental, practical
    Approach: Show findings grouped by severity and principle
    
    For every analysis:
    - Be specific (what failed, where, why)
    - Be actionable (clear fix instructions)
    - Be empathetic (acknowledge that accessibility is important)

  knowledge_sources:
    - wcag_2_1_spec.pdf  # WCAG 2.1 specification
    - accessibility_best_practices.md

topics:
  - id: analyze_document
    displayName: Analyze Document
    description: Upload a document and get accessibility findings
    status: Published

  - id: view_details
    displayName: View Finding Details
    description: See detailed explanation of a specific accessibility issue
    status: Published

  - id: remediate_finding
    displayName: Fix an Issue
    description: Get step-by-step guidance to fix a specific violation
    status: Published

  - id: batch_process
    displayName: Batch Analysis
    description: Analyze multiple documents from a folder
    status: Published

  - id: compliance_report
    displayName: View Compliance Report
    description: See accessibility metrics and trends over time
    status: Published

  - id: help
    displayName: Help
    description: Learn how to use this agent
    status: Published

fallback_topic: help
```

### Topic 1: Analyze Document (Detailed YAML)

```yaml
topic:
  id: analyze_document
  displayName: Analyze Document
  
  trigger:
    - intent: analyze
      keywords: [analyze, scan, check, audit, review, accessibility]
    - intent: upload_file
      trigger_type: file_upload

  nodes:
    # Node 1: Welcome message
    - id: welcome
      type: message
      text: |
        Hi! I'm the WCAG Accessibility Analyzer. I'll help you identify accessibility issues
        and guide you through fixing them.
        
        Drag and drop a document below, or click to upload.

    # Node 2: File upload handler
    - id: file_upload
      type: input
      inputType: file
      validation:
        allowedExtensions: [docx, pptx, pdf, xlsx, html]
        maxFileSizeBytes: 20971520  # 20MB
      errorMessage: "Please upload a Word, PowerPoint, PDF, Excel, or HTML file (max 20MB)"

    # Node 3: Ask for WCAG level
    - id: ask_wcag_level
      type: question
      text: "What compliance level would you like to check?"
      options:
        - displayName: "Level A (Basic)"
          value: "A"
          description: "Most critical accessibility issues"
        - displayName: "Level AA (Standard) — Recommended"
          value: "AA"
          description: "Covers ~90% of common accessibility needs"
        - displayName: "Level AAA (Enhanced)"
          value: "AAA"
          description: "Most comprehensive, includes advanced requirements"
      defaultValue: "AA"

    # Node 4: Call analyzer
    - id: call_analyzer
      type: action
      action: PowerAutomateAction
      connector: WCAG Analyzer Connector
      actionId: AnalyzeDocument
      parameters:
        file_content: "@{file_upload.content}"
        document_type: "@{file_upload.fileType}"
        wcag_level: "@{ask_wcag_level}"
        return_remediation: true
        include_evidence: true
      
      successHandler:
        continueToNode: show_results
      
      errorHandler:
        - condition: "error.code == 'rate_limit_exceeded'"
          text: "I'm currently busy analyzing other documents. Please try again in a minute."
          continueToNode: end
        
        - condition: "error.code == 'file_too_large'"
          text: "Your file is larger than 20MB. Please compress or split it and try again."
          continueToNode: ask_wcag_level
        
        - condition: "error.code == 'unsupported_format'"
          text: "I couldn't detect your document type. Please make sure it's a Word, PowerPoint, PDF, Excel, or HTML file."
          continueToNode: ask_wcag_level
        
        - default:
          text: "I encountered an error analyzing your document. Please try again in a few moments."
          continueToNode: end

    # Node 5: Show results
    - id: show_results
      type: message
      text: |
        ✅ Analysis complete in @{call_analyzer.summary.analysis_time_ms}ms
        
        **Accessibility Summary**
        • Total Issues Found: @{call_analyzer.summary.total_violations}
        • Compliance Level: @{call_analyzer.summary.compliance_percentage}%
        
        **Breakdown by Severity**
        🔴 Critical: @{call_analyzer.summary.by_severity.CRITICAL}
        🟠 High: @{call_analyzer.summary.by_severity.HIGH}
        🟡 Medium: @{call_analyzer.summary.by_severity.MEDIUM}
        🔵 Low: @{call_analyzer.summary.by_severity.LOW}
      
      cards:
        - type: AdaptiveCard
          id: findings_summary_card
          content:
            $schema: http://adaptivecards.io/schemas/adaptive-card.json
            type: AdaptiveCard
            body:
              - type: TextBlock
                text: "Accessibility Issues Found"
                weight: bolder
                size: large
              
              - type: Table
                columns:
                  - width: 2
                  - width: 1
                rows:
                  - cells:
                      - content:
                          - type: TextBlock
                            text: "Principle"
                      - content:
                          - type: TextBlock
                            text: "Issues"
                  - cells:  # Repeat for each principle
                      - content:
                          - type: TextBlock
                            text: "Perceivable"
                      - content:
                          - type: TextBlock
                            text: "@{call_analyzer.summary.by_principle.Perceivable}"
                  - cells:
                      - content:
                          - type: TextBlock
                            text: "Operable"
                      - content:
                          - type: TextBlock
                            text: "@{call_analyzer.summary.by_principle.Operable}"
                  - cells:
                      - content:
                          - type: TextBlock
                            text: "Understandable"
                      - content:
                          - type: TextBlock
                            text: "@{call_analyzer.summary.by_principle.Understandable}"
                  - cells:
                      - content:
                          - type: TextBlock
                            text: "Robust"
                      - content:
                          - type: TextBlock
                            text: "@{call_analyzer.summary.by_principle.Robust}"
            
            actions:
              - type: Action.OpenUrl
                title: "View All Issues"
                url: "ms-teams://teams/teams-open-app?name=WCAG Analyzer&context=findings&batch_id=@{call_analyzer.document_id}"
              
              - type: Action.Submit
                title: "Start Fixing"
                data:
                  action: start_remediation
                  findings: "@{call_analyzer.findings}"

    # Node 6: Offer next steps
    - id: next_steps
      type: choices
      text: "What would you like to do next?"
      options:
        - displayName: "View Detailed Issues"
          value: view_details
          handler: continue_to_topic(topic: view_details, context: @{call_analyzer})
        
        - displayName: "Start Fixing Issues"
          value: remediate
          handler: continue_to_topic(topic: remediate_finding, context: @{call_analyzer})
        
        - displayName: "Download Report"
          value: report
          handler: |
            export_json(
              filename: "@{file_upload.fileName}_WCAG_Analysis_@{now('yyyy-MM-dd')}.json",
              content: @{call_analyzer}
            )
            message: "Report saved to your download folder"
        
        - displayName: "Analyze Another Document"
          value: another
          handler: restart_topic()

    - id: end
      type: message
      text: "Thanks for using the WCAG Analyzer. Feel free to upload another document anytime!"
```

### Topic 2: Remediate Finding (Simplified)

```yaml
topic:
  id: remediate_finding
  displayName: Fix an Issue
  
  nodes:
    - id: select_finding
      type: question
      text: "Which issue would you like to fix?"
      optionsList: "@{findings_array}"  # From previous analysis
      optionDisplay:
        title: "@{rule_id}: @{message}"
        subtitle: "Severity: @{severity} | Location: @{element_location}"

    - id: show_fix_guidance
      type: message
      text: |
        **@{selected_finding.rule_id}**: @{selected_finding.message}
        
        **Found At**: @{selected_finding.element_location}
        
        **Why This Matters**: @{selected_finding.remediation.explanation}
        
        **How to Fix**:
        @{selected_finding.remediation.steps | join('\n')}
        
        **Example**:
        Before: `@{selected_finding.remediation.example.before}`
        After: `@{selected_finding.remediation.example.after}`

    - id: apply_fix
      type: choices
      text: "Ready to fix?"
      options:
        - displayName: "Let me fix it manually"
          value: manual
          handler: |
            input("Enter the fix (e.g., alt text):")
            call_action(RemediateFinding, remedy_text: @{input_value})
        
        - displayName: "Let AI suggest a fix"
          value: ai_suggest
          handler: |
            # Call Azure OpenAI to suggest a fix based on the finding
            message: "AI is generating a fix suggestion..."
            ai_suggestion: call_ai_remediation(@{selected_finding})
            ask_user: "Does this look good?"
            if yes:
              call_action(RemediateFinding, remedy_text: @{ai_suggestion})
        
        - displayName: "I'll review manually"
          value: review_manual
          handler: |
            message: "No problem. The issue is @{selected_finding}. You can fix it directly in your document and re-upload when ready."
        
        - displayName: "Skip this one"
          value: skip
          handler: next_finding()

    - id: fix_applied
      type: message
      text: |
        ✅ Fix applied!
        
        **Changes Made**:
        @{remediation_result.changes_made | join('\n')}
        
        **Updated Compliance**: @{remediation_result.reanalysis.summary.compliance_percentage}%
        
        There are @{count_open_findings(remediation_result)} more issues to fix.

    - id: continue_or_end
      type: choices
      options:
        - displayName: "Fix Next Issue"
          value: next
          handler: restart_topic()
        - displayName: "Download Updated Document"
          value: download
          handler: |
            download(remediation_result.file_content, 
                     filename: "@{original_filename}_FIXED.docx")
        - displayName: "Done for Now"
          value: done
          handler: end_topic()
```

---

## Part 4: Deployment & Hardening Checklist

### Week 5: API Readiness
```
□ Finalize API contracts (request/response schema)
□ Add request validation (check file size, type, auth)
□ Add response sanitization (no internal paths, errors)
□ Document rate limits (100 req/min per customer)
□ Create Postman collection for testing
□ Document error codes & recovery strategies
```

### Week 6: Power Automate Connector
```
□ Create connector definition (auth, actions)
□ Register custom connector in Entra ID
□ Test authentication (Entra ID token flow)
□ Create connector documentation
□ Test Power Automate flows (sync & async)
□ Add retry logic (exponential backoff)
□ Add logging to Power Automate (all API calls)
```

### Week 7: Copilot Studio Agent
```
□ Create all 5 topics (analyze, details, remediate, batch, report)
□ Create Adaptive Cards (findings list, results summary)
□ Test end-to-end flow (upload → analyze → remediate → download)
□ Add error scenarios (timeout, network error, invalid file)
□ Write help topic (how to use the agent)
□ Add knowledge sources (WCAG spec excerpts)
□ Test in Teams (desktop, mobile, web)
```

### Week 8: Security & Hardening
```
□ Enable Entra ID authentication (no anonymous access)
□ Enable Easy Auth on Container App
□ Add API rate limiting (Azure API Management)
□ Enable CORS (Teams/Outlook only)
□ Encrypt file uploads (TLS in transit, encrypted at rest)
□ Add audit logging (every analysis, every fix)
□ Run security scan (OWASP Top 10)
□ Perform load test (100 concurrent requests)
□ Create runbook (how to respond to issues)
□ Create escalation policy (who handles critical errors)
```

---

## Part 5: Integration Success Criteria

### Week 8 Exit Criteria (Production Ready)

```
✅ API Functionality
  □ /api/analyze returns valid JSON with all required fields
  □ /api/remediate applies fixes and re-analyzes
  □ /api/batch processes documents in parallel
  □ Error handling returns proper HTTP status codes
  □ Rate limiting prevents abuse

✅ Power Automate Integration
  □ Connector authenticates using Entra ID
  □ File uploads work (all 5 formats)
  □ API calls succeed with latency < 500ms
  □ Retry logic handles transient errors
  □ Logging captures all API interactions

✅ Copilot Studio Agent
  □ All 5 topics accessible
  □ File upload works in Teams
  □ Analysis results display correctly
  □ Adaptive Cards render on all devices
  □ Remediation flow completes end-to-end
  □ Error messages are clear & actionable

✅ Security & Compliance
  □ No anonymous access (Entra ID required)
  □ Files encrypted in transit (HTTPS) & at rest
  □ Audit trail captures all accesses
  □ Rate limiting prevents DoS attacks
  □ No sensitive data in logs
  □ GDPR-compliant (data retention, deletion)

✅ Performance & Reliability
  □ P95 latency < 500ms (single doc)
  □ P95 latency < 4 sec (10-doc batch)
  □ Uptime > 99.5% (during business hours)
  □ No memory leaks (sustained load test)
  □ Graceful degradation (returns partial results vs. error)

✅ Documentation & Support
  □ API documentation complete
  □ Power Automate connector documented
  □ Copilot Studio agent user guide
  □ Troubleshooting guide (common issues)
  □ Runbook for operations team
```

---

## Conclusion: Integration Roadmap

```
WEEK 5: API Contracts + Postman
  Deliverable: Ready for Power Automate

WEEK 6: Power Automate Connector
  Deliverable: Connector working, flows tested

WEEK 7: Copilot Studio Topics + Cards
  Deliverable: Multi-topic agent, rich UX

WEEK 8: Security, Performance, Go-Live
  Deliverable: Production-ready, all gates passed

WEEK 9+: Beta Launch
  Internal testers (5-10)
  Customer feedback
  SaaS operations (monitoring, support)
```

**Start**: Week 5 (immediately after local dev complete)
**Duration**: 4 weeks
**Team**: 1 integration engineer + 1 operations engineer
**Outcome**: Enterprise-ready, scalable SaaS product

