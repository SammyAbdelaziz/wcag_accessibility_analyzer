# WCAG Analyzer: Deployment & Operations Guide

**Version**: 1.0  
**Last Updated**: 2026-05-08  
**Status**: Production Ready

---

## Quick Start

### Local Testing (Before Deployment)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Test analyzer import
python -c "from wcag.analyzers.html_analyzer import HtmlAnalyzer; print('✓ Ready')"

# 3. Run function locally
func start

# 4. Test endpoint
curl -X POST http://localhost:7071/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"document_url":"file://path/to/doc.html"}'
```

### Docker Build & Test

```bash
# 1. Build image
docker build -t wcag-analyzer:1.0 .

# 2. Run container locally
docker run -p 8000:8000 -e WCAG_LEVEL=AA wcag-analyzer:1.0

# 3. Test container
curl http://localhost:8000/api/analyze
```

---

## Deployment Paths

### Option A: Azure Functions (Recommended)

#### Prerequisites
- Azure subscription with Functions role
- Azure CLI (`az` command)
- Azure Functions Core Tools (`func` command)

#### Steps

**1. Prepare Azure Resources**
```bash
# Create resource group
az group create --name wcag-rg --location eastus

# Create storage account (for Function App state)
az storage account create \
  --name wcagstore$(date +%s) \
  --resource-group wcag-rg \
  --location eastus

# Create Function App (Linux, Docker)
az functionapp create \
  --resource-group wcag-rg \
  --consumption-plan-location eastus \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --name wcag-analyzer-fn \
  --os-type Linux
```

**2. Configure Function App**
```bash
# Set environment variables
az functionapp config appsettings set \
  --name wcag-analyzer-fn \
  --resource-group wcag-rg \
  --settings WCAG_LEVEL=AA LOG_LEVEL=INFO

# Enable Application Insights
az functionapp config appsettings set \
  --name wcag-analyzer-fn \
  --resource-group wcag-rg \
  --settings APPINSIGHTS_INSTRUMENTATIONKEY=$(az monitor app-insights component show \
    --app wcag-insights \
    --resource-group wcag-rg \
    --query instrumentationKey -o tsv)
```

**3. Deploy Code**
```bash
# Deploy via ZIP
func azure functionapp publish wcag-analyzer-fn --build remote

# OR: Deploy via Container Registry
az acr build --registry wcagreg --image wcag-analyzer:1.0 .
az functionapp config container set \
  --name wcag-analyzer-fn \
  --resource-group wcag-rg \
  --docker-custom-image-name wcagreg.azurecr.io/wcag-analyzer:1.0 \
  --docker-registry-server-url https://wcagreg.azurecr.io
```

**4. Verify Deployment**
```bash
# Get function URL
az functionapp function show \
  --name wcag-analyzer-fn \
  --resource-group wcag-rg \
  --function-name analyze \
  --query "invoke_url_template" -o tsv

# Test endpoint
curl -X POST https://wcag-analyzer-fn.azurewebsites.net/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"document_path":"fixtures/html/accessible_basics.html"}'
```

### Option B: Kubernetes (High Scale)

#### Prerequisites
- AKS cluster (Azure Kubernetes Service)
- `kubectl` configured
- Docker image in ACR

#### Steps

**1. Create Kubernetes Manifest**
```yaml
# wcag-analyzer-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: wcag-analyzer
spec:
  replicas: 3
  selector:
    matchLabels:
      app: wcag-analyzer
  template:
    metadata:
      labels:
        app: wcag-analyzer
    spec:
      containers:
      - name: wcag-analyzer
        image: wcagreg.azurecr.io/wcag-analyzer:1.0
        ports:
        - containerPort: 8000
        env:
        - name: WCAG_LEVEL
          value: "AA"
        - name: LOG_LEVEL
          value: "INFO"
        resources:
          requests:
            cpu: 250m
            memory: 512Mi
          limits:
            cpu: 500m
            memory: 1Gi
        livenessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: wcag-analyzer-svc
spec:
  selector:
    app: wcag-analyzer
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

**2. Deploy to AKS**
```bash
# Apply manifest
kubectl apply -f wcag-analyzer-deployment.yaml

# Check status
kubectl get pods
kubectl logs -f deployment/wcag-analyzer

# Get service endpoint
kubectl get svc wcag-analyzer-svc
```

### Option C: Container Instances (Quick Test)

```bash
# Create container instance
az container create \
  --resource-group wcag-rg \
  --name wcag-analyzer-ci \
  --image wcagreg.azurecr.io/wcag-analyzer:1.0 \
  --ports 8000 \
  --cpu 1 \
  --memory 1 \
  --environment-variables WCAG_LEVEL=AA LOG_LEVEL=INFO

# Get public IP
az container show --resource-group wcag-rg \
  --name wcag-analyzer-ci \
  --query ipAddress.ip -o tsv

# Test
curl http://<IP>:8000/api/analyze
```

---

## Configuration & Environment Variables

### Core Settings

| Variable | Default | Options | Notes |
|----------|---------|---------|-------|
| `WCAG_LEVEL` | AA | A, AA, AAA | Compliance strictness |
| `LOG_LEVEL` | INFO | DEBUG, INFO, WARNING, ERROR | Verbosity |
| `OUTPUT_FORMAT` | JSON | JSON, CSV, XLSX | Response format |
| `TIMEOUT_SEC` | 30 | 10–300 | Analysis timeout |
| `MAX_FILE_SIZE_MB` | 50 | 1–1000 | Document size limit |

### Advanced Settings

| Variable | Default | Notes |
|----------|---------|-------|
| `ENABLE_OCR` | true | Extract text from images |
| `ENABLE_REMEDIATION` | true | Suggest fixes |
| `THEME_DETECTION` | true | Extract DOCX/PPTX themes |
| `BATCH_MODE` | true | Support multi-file analysis |
| `APPINSIGHTS_INSTRUMENTATIONKEY` | (none) | Application Insights integration |

### Example Configuration

```bash
# Set via environment
export WCAG_LEVEL=AAA
export LOG_LEVEL=DEBUG
export ENABLE_OCR=true
export OUTPUT_FORMAT=JSON

# Or in Azure Function App
az functionapp config appsettings set \
  --name wcag-analyzer-fn \
  --resource-group wcag-rg \
  --settings \
    WCAG_LEVEL=AAA \
    LOG_LEVEL=DEBUG \
    ENABLE_OCR=true \
    OUTPUT_FORMAT=JSON
```

---

## API Reference

### Analyze Endpoint

**POST** `/api/analyze`

**Request**
```json
{
  "document_path": "path/to/document.html",
  "document_url": "https://example.com/doc.html",
  "document_type": "auto",  // auto, html, docx, pptx
  "wcag_level": "AA",       // A, AA, AAA (overrides env)
  "include_remediation": true,
  "batch": false
}
```

**Response (Success)**
```json
{
  "status": "success",
  "document_id": "uuid",
  "document_type": "html",
  "analysis_time_ms": 245,
  "findings": [
    {
      "rule_id": "1.4.3",
      "severity": "HIGH",
      "category": "Color Contrast",
      "element_id": "header",
      "message": "Text contrast ratio 3.2:1 below 4.5:1 requirement",
      "remediation": "Change text color to #000000 or background to #f0f0f0",
      "wcag_level": "AA"
    }
  ],
  "summary": {
    "total_issues": 3,
    "critical": 0,
    "high": 2,
    "medium": 1,
    "low": 0,
    "compliance_score": "67%"
  }
}
```

**Response (Error)**
```json
{
  "status": "error",
  "error": "Unsupported file type: .pdf",
  "suggestion": "Use HTML, DOCX, or PPTX format"
}
```

### Batch Analyze Endpoint

**POST** `/api/analyze/batch`

**Request**
```json
{
  "documents": [
    { "path": "doc1.html", "document_type": "html" },
    { "path": "doc2.docx", "document_type": "docx" },
    { "path": "doc3.pptx", "document_type": "pptx" }
  ],
  "wcag_level": "AA",
  "include_remediation": true
}
```

**Response**
```json
{
  "status": "success",
  "batch_id": "uuid",
  "total_documents": 3,
  "completed": 3,
  "failed": 0,
  "results": [
    { "document": "doc1.html", "findings": [...] },
    { "document": "doc2.docx", "findings": [...] },
    { "document": "doc3.pptx", "findings": [...] }
  ],
  "summary": {
    "total_issues": 12,
    "average_compliance": "72%"
  }
}
```

### Health Check Endpoint

**GET** `/api/health`

**Response**
```json
{
  "status": "healthy",
  "uptime_seconds": 3600,
  "memory_usage_mb": 180,
  "version": "1.0.0"
}
```

---

## Monitoring & Logging

### Application Insights Setup

```bash
# Create Application Insights
az monitor app-insights component create \
  --app wcag-insights \
  --location eastus \
  --resource-group wcag-rg \
  --application-type web

# Get instrumentation key
APPINSIGHTS_KEY=$(az monitor app-insights component show \
  --app wcag-insights \
  --resource-group wcag-rg \
  --query instrumentationKey -o tsv)

# Set in Function App
az functionapp config appsettings set \
  --name wcag-analyzer-fn \
  --resource-group wcag-rg \
  --settings APPINSIGHTS_INSTRUMENTATIONKEY=$APPINSIGHTS_KEY
```

### Key Metrics to Monitor

| Metric | Threshold | Alert Action |
|--------|-----------|--------------|
| Error Rate | > 5% | Page on-call |
| P95 Latency | > 2s | Investigate scale |
| Memory Usage | > 80% | Increase container limit |
| CPU Usage | > 70% | Horizontal scale |
| HTTP 429 | Any | Implement throttling |

### Log Queries

```kusto
# Error analysis
customEvents
| where name == "AnalysisError"
| summarize count() by tostring(customDimensions.error_type)

# Performance by document type
customEvents
| where name == "AnalysisComplete"
| summarize 
    avg(todouble(customDimensions.duration_ms)),
    max(todouble(customDimensions.duration_ms))
  by tostring(customDimensions.document_type)

# Compliance score trends
customMetrics
| where name == "ComplianceScore"
| summarize avg(value) by bin(timestamp, 1h)
```

---

## Scaling Considerations

### Single Container
- **Throughput**: 5–10 docs/minute
- **Max Concurrent**: 2–3 documents
- **Suitable For**: < 100 docs/day

### Scaled Deployment (3+ containers)
- **Throughput**: 50+ docs/minute
- **Max Concurrent**: 20+ documents
- **Suitable For**: 1000+ docs/day

### Recommendations by Load
| Daily Volume | Architecture | Containers | Cost |
|---|---|---|---|
| < 100 docs | Single Fn App | 1 | ~$10/mo |
| 100–1K docs | Functions (auto-scale) | 2–5 | ~$50/mo |
| 1K–10K docs | AKS cluster | 5–10 | ~$200/mo |
| > 10K docs | AKS + KEDA autoscale | 10+ | Custom |

---

## Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'wcag'`
```bash
# Solution: Add app root to Python path
export PYTHONPATH=/app:$PYTHONPATH
python -m function_app
```

**Issue**: Timeout on large DOCX files
```bash
# Solution: Increase timeout
az functionapp config appsettings set \
  --name wcag-analyzer-fn \
  --resource-group wcag-rg \
  --settings TIMEOUT_SEC=60
```

**Issue**: High memory usage
```bash
# Solution: Enable garbage collection
export PYTHONGC=1
# Or reduce OCR quality for large batches
export ENABLE_OCR=false
```

**Issue**: Slow analysis for PDFs
```bash
# Solution: PDFs not supported directly
# Recommendation: Convert to HTML first using pdfplumber or PyPDF2
```

---

## Rollback Procedure

### If Issues Arise Post-Deployment

```bash
# Option 1: Revert to previous container version
az functionapp config container set \
  --name wcag-analyzer-fn \
  --resource-group wcag-rg \
  --docker-custom-image-name wcagreg.azurecr.io/wcag-analyzer:0.9

# Option 2: Scale down affected instances
kubectl scale deployment wcag-analyzer --replicas=1

# Option 3: Full rollback (if needed)
git revert HEAD~1
docker build -t wcag-analyzer:1.0-rollback .
az acr build --registry wcagreg --image wcag-analyzer:1.0-rollback .
```

---

## Support & Escalation

**For Issues**:
1. Check logs via `kubectl logs` or Application Insights
2. Review API response codes (400 = client error, 500 = server error)
3. Check environment variables are set correctly
4. Verify document format is supported (HTML, DOCX, PPTX)

**For Performance Issues**:
1. Monitor CPU/memory via Azure Portal
2. Check latency trends in Application Insights
3. Increase container replicas if P95 latency > 2s
4. Review document size distribution (OCR adds 50–200ms per image)

**For Feature Requests**:
1. Document desired WCAG rules not yet covered
2. Request support for additional file formats (PDF, etc.)
3. Suggest remediation enhancements or automation

---

## Conclusion

The WCAG Analyzer is production-ready and designed for scale. Follow this guide to deploy, monitor, and maintain the system in production.

**Recommended Starting Point**: Azure Functions (Option A) for ease of management and automatic scaling.

**Next Steps**:
1. Complete initial Azure setup (resource group, storage)
2. Deploy code via Git or ACR
3. Configure monitoring with Application Insights
4. Run load testing against production endpoint
5. Enable auto-scaling based on metrics

---

*For questions or issues, refer to the main README or contact the development team.*
