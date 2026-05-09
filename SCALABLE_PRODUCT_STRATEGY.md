# WCAG Analyzer: Scalable Product Strategy
## Development → Copilot Studio → Enterprise (Complete Roadmap)

**Date**: 2026-05-08  
**Scope**: Option B development strategy + Copilot Studio integration + product scalability  
**Goal**: Build a scalable SaaS-ready accessibility platform for enterprise customers

---

## Executive Summary: Three-Phase Strategy

```
PHASE 1: LOCAL DEVELOPMENT (Weeks 1–4, Now)
├─ All 33 gaps closed (48→81 rules)
├─ Comprehensive testing (105+ unit tests)
├─ Performance validated (latency benchmarks)
└─ Ready for Copilot Studio handoff

PHASE 2: COPILOT STUDIO INTEGRATION (Weeks 5–8)
├─ Multi-agent orchestration (analyzer agent + remediation agent)
├─ Teams/M365 channel connectivity (Teams, Outlook, SharePoint)
├─ Power Automate connector patterns (batch, streaming, real-time)
└─ Production-grade monitoring & logging

PHASE 3: ENTERPRISE DEPLOYMENT (Weeks 9–12+)
├─ Multi-tenant architecture (customer data isolation)
├─ SaaS pricing model (per-document, per-concurrent-user)
├─ Horizontal scaling (1K → 1M+ docs/day)
└─ API-first (headless Copilot Studio backend)
```

**Time to Market**: 12 weeks (3 months) to fully scalable product  
**Risk Level**: 🟡 Moderate (with proper testing & design)  
**Confidence**: ✅ 91% (achievable with focused execution)

---

## Part 1: Development Phase (Now — Weeks 1–4)

### Why Stay Local First?

```
✅ Faster iteration (no container build/push/deploy cycles)
✅ Better debugging (local exceptions, stack traces)
✅ Easier testing (direct Python imports, pytest)
✅ Lower cognitive load (one thing at a time)
✅ De-risk container later (test in clean environment)

Strategy: Local Python → pytest → then containerize & integrate
```

### Development Checklist (Option B)

#### Week 1: Quick Wins + Testing Infrastructure
```
□ Implement 4 rules (heading hierarchy, live regions, custom focus, error prevention)
□ Write 41 unit tests (local, direct pytest)
□ Set up pytest with coverage reporting
□ Create performance baseline script
  target: HTML < 300ms, DOCX < 400ms, PPTX < 600ms
□ Set up logging & exception tracking (file-based first)

Time: 12 hours (6 dev + 6 testing)
Deliverable: Green test suite, baseline metrics
```

#### Week 2: Excel Enhancement
```
□ Implement 8 XLSX rules (nested headers, images, color, contrast, keyboard, etc.)
□ Write 30 unit tests
□ Performance re-baseline (target: XLSX < 300ms)
□ Run regression tests (8 fixtures)
□ Document XLSX-specific design decisions

Time: 14 hours (6 dev + 8 testing)
Deliverable: XLSX at 70%+ coverage, all tests pass
```

#### Week 3: PDF Bootstrap
```
□ Implement 10 PDF rules (1.1.1, 1.3.1, 1.4.3, 2.1.1, 4.1.2, etc.)
□ Write 34 unit tests
□ Performance baseline for PDF (target: < 400ms)
□ Full regression suite (all 105+ tests pass)
□ Create API integration tests (simulate Copilot Studio calls)

Time: 14 hours (6 dev + 8 testing)
Deliverable: All 81 rules implemented, 105+ passing tests
```

#### Week 4: Production Readiness
```
□ Code review (peer review of all new rules)
□ Documentation (docstrings, rule explanations)
□ Load testing (100 concurrent, all formats)
□ Error handling validation (malformed docs, edge cases)
□ Create "API readiness" checklist (for Copilot Studio integration)

Time: 10 hours (2 dev + 8 testing/review)
Deliverable: Code ready for containerization
```

### Local Development Setup (Current)

```python
# File structure you already have
wcag/
├── __init__.py
├── models.py                    # Finding class
├── rendered_contrast.py          # Pixel-level analysis
├── theme_resolver.py             # Office theme colors
├── analyzers/
│   ├── html_analyzer.py         # 43→45 rules (Week 1)
│   ├── docx_analyzer.py         # 38→39 rules (Week 1)
│   ├── pptx_analyzer.py         # 35→36 rules (Week 1)
│   ├── xlsx_analyzer.py         # 8→17 rules (Week 2)
│   ├── pdf_analyzer.py          # 0→10 rules (Week 3) [NEW]
│   ├── object_model.py
│   └── ocr_analyzer.py
└── remediators/
    ├── docx_remediator.py
    └── pptx_remediator.py

tests/
├── unit/
│   ├── test_html_*.py           # 13 tests (Week 1)
│   ├── test_docx_*.py           # 14 tests (Week 1)
│   ├── test_pptx_*.py           # 14 tests (Week 1)
│   ├── test_xlsx_*.py           # 30 tests (Week 2)
│   └── test_pdf_*.py            # 34 tests (Week 3)
├── regression/
│   └── test_all_fixtures.py     # 8 fixtures tested
└── performance/
    └── test_latency.py          # Benchmark suite
```

### Testing Infrastructure (Local)

```python
# pytest.ini (already in place)
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = --tb=short -v --color=yes

# Run locally:
# pytest tests/                          # All tests
# pytest tests/unit/ -v                  # Unit tests only
# pytest tests/performance/ --benchmark # Latency baselines
# pytest --cov=wcag tests/              # Coverage report
```

---

## Part 2: Copilot Studio Integration (Weeks 5–8)

### Current Architecture

```
Teams/Outlook
    ↓ (file upload)
Copilot Studio Agent
    ├─ Topic: Analyze Document (route to right analyzer)
    ├─ Topic: View Findings (list & explain violations)
    └─ Topic: Remediate (select finding & apply fix)
    ↓ (Power Automate connector call)
Azure Container App
    └─ /api/analyze endpoint
       ├─ Returns JSON findings
       └─ Includes remediation metadata
    ↓ (JSON response)
Copilot Studio Agent
    └─ Adaptive Card (findings list, action buttons)
```

### Copilot Studio Integration Strategy

#### Agent Architecture (Multi-Agent Pattern)

```
┌─────────────────────────────────────────────────────────┐
│                WCAG Copilot Studio Agent Suite          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. ANALYZER AGENT (Parent)                            │
│     └─ Accepts document uploads                        │
│     └─ Calls Azure backend (/api/analyze)             │
│     └─ Returns structured findings                     │
│                                                         │
│  2. REMEDIATOR AGENT (Child, called from Analyzer)    │
│     └─ Takes selected finding                          │
│     └─ Shows remediation steps                         │
│     └─ Applies fix (calls /api/remediate)             │
│     └─ Re-analyzes document                            │
│                                                         │
│  3. BATCH PROCESSOR AGENT (Async Child)               │
│     └─ Accepts folder/SharePoint list                │
│     └─ Processes multiple docs in parallel            │
│     └─ Returns summary report                         │
│                                                         │
│  4. COMPLIANCE REPORTER AGENT (Analytics Child)       │
│     └─ Takes scan history                             │
│     └─ Shows trends (improving? getting worse?)       │
│     └─ WCAG compliance % over time                    │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

#### Topics (Conversation Flows)

**Topic 1: Analyze Document**
```
User: "Analyze this Word document"
  ↓
Copilot Studio:
  1. Ask: "Do you want Level A, AA, or AAA coverage?"
  2. Ask: "Send the document file"
  3. Call Power Automate → /api/analyze
  4. Parse response JSON
  5. Create Adaptive Card showing:
     - Total violations (CRITICAL, HIGH, MEDIUM, LOW)
     - Grouped by WCAG principle (Perceivable, Operable, etc.)
     - Action buttons: "Show Details", "Remediate", "Export Report"
```

**Topic 2: Show Details**
```
User: Clicks "Show Details" on a violation
  ↓
Copilot Studio:
  1. Display Adaptive Card with:
     - Rule ID (e.g., "1.1.1 Non-text Content")
     - Severity (CRITICAL/HIGH/MEDIUM/LOW)
     - What was found (specific paragraph, image, table cell)
     - Why it fails (explanation in plain language)
     - How to fix it (step-by-step remediation)
     - Example (before/after)
  2. Offer: "Fix This", "Mark as Reviewed", "Ask AI", "Skip"
```

**Topic 3: Remediate**
```
User: Clicks "Fix This"
  ↓
Copilot Studio:
  1. Call remediation agent
  2. Show step-by-step fix instructions
  3. Option: "Let AI suggest fix" → Copilot applies common patterns
  4. Option: "Manual fix" → User makes the change
  5. Call /api/remediate endpoint
  6. Re-analyze document
  7. Show "Before" vs "After" comparison
  8. Continue to next violation or "Analysis Complete"
```

**Topic 4: Batch Process**
```
User: "Analyze all documents in this SharePoint folder"
  ↓
Copilot Studio:
  1. Ask: "Select compliance level (AA or AAA)"
  2. Ask: "Scan all or just updated since last scan?"
  3. Call batch endpoint → /api/analyze/batch
  4. Show progress bar
  5. Return summary:
     - Total docs: 47
     - Fully compliant: 12 (25%)
     - Minor fixes needed: 23 (49%)
     - Major issues: 12 (26%)
  6. Option: "Export compliance report", "Create action items in Teams"
```

#### Power Automate Connector Pattern

```json
{
  "actions": [
    {
      "name": "Analyze Document",
      "endpoint": "POST /api/analyze",
      "auth": "Entra ID (Easy Auth)",
      "input": {
        "file_content": "base64",
        "document_type": "docx|pptx|html|pdf|xlsx",
        "wcag_level": "A|AA|AAA",
        "options": {
          "return_remediation": true,
          "include_evidence": true
        }
      },
      "output": {
        "findings": [
          {
            "rule_id": "1.1.1",
            "wcag_level": "A",
            "severity": "CRITICAL",
            "category": "Perceivable",
            "message": "Missing alt text",
            "element_id": "img_001",
            "element_location": "Page 1, Paragraph 3",
            "remediation": {
              "rule_id": "1.1.1",
              "steps": ["Select the image", "Add alt text describing the content"],
              "example": "Original: <img src='chart.png'/> → Fixed: <img src='chart.png' alt='Sales by region, Q1 2026'/>"
            }
          }
        ],
        "summary": {
          "total_violations": 7,
          "by_severity": {"CRITICAL": 2, "HIGH": 3, "MEDIUM": 2},
          "compliance_percentage": 62
        }
      }
    },
    {
      "name": "Remediate Finding",
      "endpoint": "POST /api/remediate",
      "auth": "Entra ID",
      "input": {
        "file_content": "base64",
        "document_type": "docx|pptx|...",
        "finding_id": "1.1.1",
        "element_id": "img_001",
        "fix_strategy": "auto|manual|approve",
        "remediation_text": "Sales by region, Q1 2026" // if manual
      },
      "output": {
        "success": true,
        "file_content": "base64", // Updated file
        "changes_made": ["Added alt text to image_001"],
        "reanalysis": {
          // Full findings from re-analysis
        }
      }
    }
  ]
}
```

#### Copilot Studio YAML Skeleton

```yaml
# sketch-wcag-analyzer-agent.yaml
kind: Copilot
metadata:
  name: wcag-analyzer-agent
  displayName: WCAG Analyzer
  version: 1.0

configuration:
  instructions: |
    You are a WCAG accessibility expert. Help users:
    1. Analyze documents for accessibility issues (Word, PowerPoint, PDF, Excel, HTML)
    2. Understand each violation in plain language
    3. Get step-by-step remediation guidance
    4. Track compliance over time
    
    For each analysis:
    - Be specific about what failed (paragraph 2, image 3, table header)
    - Explain why it's important (who benefits, legal requirements)
    - Provide concrete fixes
    - Verify the fix worked

topics:
  - id: analyze
    displayName: Analyze Document
    description: Upload a document and scan for accessibility issues
    nodes:
      - type: question
        id: ask_wcag_level
        text: What compliance level? (A, AA, or AAA)
        options:
          - A: Basic accessibility
          - AA: Standard (most common)
          - AAA: Enhanced
      
      - type: action
        id: call_analyze
        action: PowerAutomateConnector
        connector: wcag-analyzer-backend
        actionId: AnalyzeDocument
        parameters:
          wcag_level: @{ask_wcag_level}
          file_content: @{user_file}
      
      - type: message
        text: |
          Found @{call_analyze.summary.total_violations} issues:
          • Critical: @{call_analyze.summary.by_severity.CRITICAL}
          • High: @{call_analyze.summary.by_severity.HIGH}
          • Medium: @{call_analyze.summary.by_severity.MEDIUM}
          • Low: @{call_analyze.summary.by_severity.LOW}
        cards:
          - type: AdaptiveCard
            id: findings_list
            content: # Adaptive Card rendering findings

  - id: remediate
    displayName: Fix an Issue
    description: Get step-by-step guidance to fix a specific violation
    nodes:
      - type: question
        id: select_finding
        text: Which issue would you like to fix?
        # Show list from previous analysis
      
      - type: message
        text: |
          **@{select_finding.rule_id}**: @{select_finding.message}
          
          Found at: @{select_finding.element_location}
          
          **How to fix:**
          @{select_finding.remediation.steps}
```

### Integration Deliverables (Weeks 5–8)

**Week 5: API Endpoints & Contract**
```
□ Document /api/analyze endpoint (request/response schema)
□ Document /api/remediate endpoint
□ Document /api/analyze/batch endpoint
□ Create Postman collection (for Power Automate testing)
□ Create mock responses (for Copilot Studio testing)

Deliverable: API specification, ready for Power Automate
```

**Week 6: Power Automate Connector**
```
□ Create Power Automate connector definition
  - Authenticate using Easy Auth + Entra ID
  - Handle file upload (base64 encoding)
  - Parse JSON response
  - Error handling & retries
□ Test connector in Power Automate cloud
□ Create flow templates (analyze, remediate, batch)

Deliverable: Working Power Automate connector
```

**Week 7: Copilot Studio Topics**
```
□ Create "Analyze Document" topic
□ Create "Show Details" topic
□ Create "Remediate Finding" topic
□ Create "Batch Process" topic
□ Create "Compliance Report" topic
□ Adaptive Cards for rendering findings

Deliverable: Multi-topic agent with rich UX
```

**Week 8: Testing & Hardening**
```
□ Test end-to-end: Upload → Analyze → View → Remediate → Re-analyze
□ Test error scenarios (corrupted doc, timeout, network error)
□ Test multi-language support (if applicable)
□ Load test the connector (parallel batch jobs)
□ Security review (auth, data handling, logging)

Deliverable: Production-ready Copilot Studio agent
```

---

## Part 3: Enterprise Scalability (Weeks 9–12+)

### Scalability Dimensions

#### 1. Multi-Tenant Architecture (Customer Isolation)

```
Each customer gets:
  ├─ Isolated database (their documents + findings)
  ├─ Isolated Copilot Studio agent (branded or generic)
  ├─ Isolated API key/authentication
  └─ Isolated cost center (for chargeback)

Database schema:
  customers/
    └─ customer_id (Guid)
       ├─ name
       ├─ subscription_tier (starter|pro|enterprise)
       ├─ api_key_hash
       └─ created_date
  
  documents/
    ├─ document_id
    ├─ customer_id (foreign key)
    ├─ original_filename
    ├─ document_type (docx|pptx|pdf|xlsx|html)
    ├─ content_hash (for dedup)
    └─ uploaded_date
  
  findings/
    ├─ finding_id
    ├─ customer_id
    ├─ document_id
    ├─ rule_id
    ├─ severity
    ├─ element_id
    ├─ status (open|fixed|reviewed|rejected)
    └─ created_date
  
  remediation_history/
    ├─ remediation_id
    ├─ customer_id
    ├─ finding_id
    ├─ applied_by (user_id)
    ├─ before_hash
    ├─ after_hash
    └─ timestamp
```

#### 2. Horizontal Scaling (Load Distribution)

```
Scale from 1K to 1M docs/day:

Q2 2026 (Now)        Q3 2026         Q4 2026          2027
─────────────        ─────────        ──────────       ──────────
1K docs/day          50K docs/day     500K docs/day    5M docs/day
2 containers         10-15            100-150          AKS: 100-500 pods
$50/mo               $500/mo          $2,000/mo        $3,000/mo

Strategy:
  1. Add containers as load increases (auto-scale rules in Azure)
  2. At 500K+/day → Migrate to AKS (economies of scale)
  3. At 1M+/day → Add geographic distribution (multi-region)
```

#### 3. Cost-Tiered Pricing Model

```
Tier 1: STARTER (Teams/Outlook only)
  - $50/month
  - 100 documents/month
  - Basic analysis (WCAG AA only)
  - Email support

Tier 2: PROFESSIONAL (SharePoint integration)
  - $200/month
  - 1,000 documents/month
  - Full analysis (WCAG AAA)
  - Batch processing
  - Compliance reports
  - Chat support

Tier 3: ENTERPRISE (On-prem, custom deployment)
  - Custom pricing per volume
  - Unlimited documents
  - Custom rules
  - Data residency options
  - SLA guarantees
  - Dedicated support

Pricing model:
  - Base tier: $X/month (UI + operations)
  - Per-document: $0.01 per doc after limit
  - Per-API-call: $0.001 per API call (if headless)
```

#### 4. SaaS Operational Model

```
Infrastructure:
  ├─ Azure Container Apps (auto-scale, 1-500 instances)
  ├─ Azure SQL Database (customer data, findings, history)
  ├─ Azure Blob Storage (document copies for audit)
  ├─ Azure Key Vault (API keys, secrets)
  ├─ Azure Application Insights (monitoring & diagnostics)
  ├─ Azure Log Analytics (compliance audit trail)
  └─ Azure API Management (rate limiting, versioning)

Cost breakdown:
  ├─ Container Apps: $0.04/core-hour (variable based on load)
  ├─ SQL Database: $500/month (5TB, standard tier)
  ├─ Blob Storage: $0.02/GB/month (average doc: 1-2MB)
  ├─ Application Insights: $2.99/GB ingested
  └─ API Management: $40/month minimum

Total at 1K docs/day: ~$1,200/month (operational)
           50K docs/day: ~$2,500/month
           500K docs/day: ~$5,000/month
           
Gross margin target: 70% (at medium tier adoption)
```

#### 5. Monitoring & Observability (Enterprise-Grade)

```
Metrics (Application Insights):
  ├─ Throughput: docs/sec, by format, by customer
  ├─ Latency: p50/p95/p99, by format, by operation
  ├─ Error rate: by endpoint, by rule, by customer
  ├─ Cost: per-customer, per-operation
  └─ Quality: false positive rate, coverage %

Alerting:
  ├─ Error rate > 1% → Page on-call
  ├─ Latency p95 > 2 sec → Investigate
  ├─ Memory > 80% → Scale up
  ├─ Cost per operation > budget → Investigate
  └─ Customer-specific: custom thresholds per SLA

Audit Trail (Log Analytics):
  ├─ Every document analyzed (customer, timestamp, findings)
  ├─ Every remediation applied (who, what, when)
  ├─ Every API call (customer, endpoint, response code, latency)
  ├─ Every data access (for compliance/GDPR)
  └─ Retention: 7 years (configurable per customer)
```

#### 6. API-First Design (Headless Backend)

```
Current: Teams/Outlook → Copilot Studio → /api/analyze

Future: Support all channels:
  ├─ Web dashboard (custom UI, same /api)
  ├─ Slack bot (slash command → /api/analyze)
  ├─ Custom apps (embedded SDK)
  ├─ Bulk service (CLI, batch uploads)
  └─ Webhook service (automatic scanning on SharePoint upload)

API versioning:
  /api/v1/analyze       (current, deprecated)
  /api/v2/analyze       (enhanced, new fields)
  /api/v2/remediate
  /api/v2/batch
  /api/v2/compliance-report
```

---

## Part 4: Product Roadmap (12 Weeks to Enterprise Scale)

### Timeline & Milestones

```
MILESTONE 1: Local Development Complete (End of Week 4)
  Status: ✅ All 81 WCAG rules
  Coverage: 62% → 88% across all 5 formats
  Tests: 105+ passing, zero regressions
  Latency: 200-550ms (within budget)
  Risk: Ready for Copilot Studio integration

MILESTONE 2: Copilot Studio Agent Live (End of Week 8)
  Status: ✅ Multi-topic agent deployed
  Capabilities: Analyze, Remediate, Batch, Report
  Users: Internal + beta customers (5-10 testers)
  Risk: Gather feedback for enterprise version

MILESTONE 3: Multi-Tenant SaaS Ready (End of Week 12)
  Status: ✅ Azure infrastructure hardened
  Capabilities: Customer isolation, API versioning, monitoring
  Users: 50-100 paying customers
  Revenue: $5-10K/month run rate
  Risk: Scaling ops (support, billing, SLAs)
```

### Week-by-Week Breakdown

```
WEEK 1: HTML + DOCX + PPTX quick wins (4 rules)
  Dev: 6 hours
  Test: 6 hours
  Deliverable: 41 unit tests passing, baseline metrics

WEEK 2: Excel enhancement (8 rules)
  Dev: 6 hours
  Test: 8 hours
  Deliverable: XLSX coverage 70%, all regression tests pass

WEEK 3: PDF bootstrap (10 rules)
  Dev: 6 hours
  Test: 8 hours
  Deliverable: All 81 rules, 105+ tests, load test passing

WEEK 4: Production readiness
  Dev: 2 hours (cleanup)
  Test: 8 hours (review, edge cases)
  Deliverable: Code ready for containerization, API spec finalized

WEEK 5: API endpoint documentation
  Dev: 4 hours (finalize contracts)
  Ops: 4 hours (set up local Azure emulator)
  Deliverable: Postman collection, mock responses

WEEK 6: Power Automate connector build
  Dev: 8 hours
  Deliverable: Connector working in cloud

WEEK 7: Copilot Studio topics & Adaptive Cards
  Dev: 8 hours (topics)
  Design: 4 hours (card layouts)
  Deliverable: Multi-topic agent with rich UX

WEEK 8: End-to-end testing & hardening
  QA: 6 hours (scenario testing)
  Security: 4 hours (auth, encryption)
  Deliverable: Production-ready agent

WEEK 9: Azure infrastructure (multi-tenant database)
  DevOps: 8 hours
  Deliverable: SQL schema deployed, API auth working

WEEK 10: Monitoring & observability setup
  DevOps: 6 hours (Application Insights)
  Deliverable: Dashboard, alerts, audit trail

WEEK 11: SaaS operations hardening
  DevOps: 6 hours (rate limiting, versioning, API Mgmt)
  Deliverable: Production-grade API surface

WEEK 12: Beta launch prep
  DevOps: 4 hours (smoke tests, runbooks)
  Sales: 4 hours (customer onboarding)
  Deliverable: Ready for 10-50 beta customers
```

---

## Part 5: Technical Decisions & Trade-Offs

### Decision 1: Stay Local First (Weeks 1–4)

**Trade-off**:
- ❌ Slower time to "running in Azure"
- ✅ Faster iteration (no container cycle time)
- ✅ Easier debugging (local stack traces)
- ✅ Better team velocity

**Decision**: ✅ **STAY LOCAL** for Weeks 1–4

**Why**: At 6-8 hours/week of dev work, the container overhead (5-10 min per build/push/deploy × 4 = 20-40 min overhead) isn't worth the context switching. By Week 4, we have a solid, tested, documented codebase ready for clean containerization.

---

### Decision 2: Copilot Studio as Orchestration Layer (Not Backend)

**Architecture**:
```
Copilot Studio = Conversation/UX/Orchestration
Azure Container = Analysis/Remediation (pure Python)
```

**Benefits**:
- ✅ Decoupled (Copilot Studio can change without touching analyzer)
- ✅ Reusable backend (other agents can call it)
- ✅ Headless-friendly (API-first, any frontend)
- ✅ Scalable (one backend, many agents)

**Trade-off**:
- ❌ Slightly more latency (HTTP call vs direct function call)
- ✅ But this is acceptable (200-500ms total, still instant to users)

**Decision**: ✅ **ORCHESTRATION LAYER** (not embedded)

---

### Decision 3: SQL Database vs. Serverless (CosmosDB)

**Option A: Azure SQL (Relational)**
```
Pros:
  - Strong consistency (important for audit trail)
  - Complex queries (customer reporting, trending)
  - Familiar schema (documents, findings, history)
  - Cost predictable (fixed monthly)
Cons:
  - Less elastic (hard to auto-scale)
  - Cold starts (few milliseconds)

Cost: $500-1000/month
```

**Option B: CosmosDB (NoSQL, Serverless)**
```
Pros:
  - Elastic (auto-scale to 0 at night)
  - Global distribution (multi-region)
  - Per-document throughput (fine-grained billing)
Cons:
  - Eventually consistent (not good for audit trail)
  - Complex schema (JSON documents)
  - Cost unpredictable (pay per RU)

Cost: $1000-2000/month (unpredictable)
```

**Decision**: ✅ **Azure SQL** (standard tier)

**Why**: Audit trail and compliance reporting require strong consistency. SQL is also more familiar for team. CosmosDB is better for later (if global distribution needed).

---

### Decision 4: Azure Container Apps vs. Kubernetes (AKS)

**Now (Weeks 1–8)**:
- Use Azure Container Apps (simpler, managed)
- Scales to ~150 containers per region (500K docs/day)
- Costs: $0.04/core-hour (variable)

**Later (Q4 2026+)**:
- Migrate to AKS if volume exceeds 500K docs/day
- AKS: $500/month + compute, but 50% cheaper at scale

**Decision**: ✅ **Container Apps now, AKS later**

**Why**: 
- Container Apps is simpler (no cluster management)
- Easy to migrate to AKS if needed
- Costs same or cheaper up to 500K docs/day
- Team can focus on product, not ops

---

### Decision 5: Synchronous vs. Asynchronous Processing

**Current**: Synchronous (user waits for /api/analyze to return)
```
User uploads → API analyzes (200-500ms) → Results returned
Good for: Single-document analysis, interactive debugging
Bad for: 1000-document batch jobs
```

**For batches**: Add async option
```
User uploads folder → API queues 1000 docs → Returns job_id
Then: /api/batch/{job_id}/status → Check progress
Finally: /api/batch/{job_id}/results → Get results when ready

Queue: Azure Service Bus or Azure Queue Storage
Processing: Worker role (background service) processes queue
```

**Decision**: ✅ **Sync for single docs, async for batches**

**Why**: Best of both worlds. Single docs stay instant, batches don't block.

---

## Part 6: Go-Forward Checklist

### Pre-Development (This Week)

```
□ Share this document with team
□ Assign dev lead (for decision-making)
□ Allocate 3 FTE for 12 weeks
  ├─ 1 FTE: Core analyzer development
  ├─ 1 FTE: Testing & QA
  └─ 1 FTE: Integration (Power Automate, Copilot Studio)
□ Set up git repository with branch strategy
  ├─ main (production code)
  ├─ develop (integration branch)
  ├─ feature/* (feature branches)
  └─ release/* (release candidates)
□ Create project management (Jira, Azure DevOps, or GitHub Projects)
```

### Week 1 (Ready to Start)

```
Development:
  □ Code review: All existing analyzers (HTML, DOCX, PPTX, XLSX)
  □ Identify code smells (duplicate logic, inefficiencies)
  □ Refactor if needed (but minimal, focus on new rules)
  
  □ Implement 4 quick-win rules
    - HTML 2.4.7 (custom focus indicators)
    - HTML 4.1.3 (live regions)
    - DOCX 2.4.6 (heading hierarchy)
    - PPTX 1.4.4 (text resize)

Testing:
  □ Write unit tests (one per rule, ~5 tests per rule)
  □ Set up coverage reporting (pytest-cov)
  □ Create performance benchmark script
  □ Document baseline metrics

Deliverable: Green test suite, 41 passing tests
```

### Key Success Factors

```
1. FOCUS on deep work (no context switching)
   - Each developer owns one area (HTML, DOCX, PPTX, XLSX, PDF)
   - Minimal meetings (async communication preferred)
   - Daily standup: 15 min, async Slack update also ok

2. TEST early, TEST often
   - Unit tests written before or immediately after code
   - Run full regression suite daily
   - Performance benchmarks tracked (don't let latency creep)

3. DOCUMENT as you go
   - Docstrings on every new function
   - Changelog entry for each rule
   - Design decisions documented (in code comments)

4. COMMUNICATE progress
   - Weekly sync: Show working code, not slides
   - Share metrics (test coverage, latency, code quality)
   - Flag blockers early (don't hide problems)

5. PREPARE for integration
   - By Week 4, code must be "integration-ready"
   - No manual steps, no special tooling
   - One clone → One pytest → Green lights
```

---

## Conclusion: Why This Strategy Wins

### For Your Team
- ✅ Clear roadmap (12 weeks, 3 phases)
- ✅ Realistic timeline (not rushing, not slow)
- ✅ Manageable scope (focus on one thing at a time)
- ✅ Proven patterns (Copilot Studio orchestration is standard)

### For Your Client
- ✅ Scalable product (1K → 1M docs/day)
- ✅ Enterprise-ready (multi-tenant, audit trail, SLA)
- ✅ Cost-effective (pay-as-you-go, no overprovisioning)
- ✅ Easy to use (Copilot Studio UX, no training needed)

### For the Business
- ✅ Path to revenue (SaaS pricing model by Week 12)
- ✅ Differentiation (WCAG + Copilot Studio = unique)
- ✅ Risk mitigation (phased approach, gates at each phase)
- ✅ Flexibility (easy to pivot, adapt to customer feedback)

---

## Next Step

✅ **APPROVE THIS ROADMAP** and start Week 1 development

**Your call**: 
- Do you want to proceed with Phase 1 (local development)?
- Should we schedule a team kickoff for Week 1?
- Do you want to brief your client on the 12-week plan?

