FROM mcr.microsoft.com/azure-functions/python:4-python3.11

ENV AzureWebJobsScriptRoot=/home/site/wwwroot \
    AzureFunctionsJobHost__Logging__Console__IsEnabled=true \
    FUNCTIONS_WORKER_RUNTIME=python \
    WCAG_MAX_FILE_SIZE_MB=20

# --- HARDENING POLICY -------------------------------------------------------
# Supply-chain hardening strategy (verifiable, reproducible):
#
# 1. Base image: Rebuilt MONTHLY from the floating tag above. After each build,
#    capture the resolved digest with `docker inspect <image> --format
#    '{{index .RepoDigests 0}}'` and record it in deployment notes (or pin the
#    FROM line to that digest in a release branch).
#
# 2. OS packages: Versions are NOT inline-pinned because the exact versions
#    available in `mcr.microsoft.com/azure-functions/python:4-python3.11`
#    rotate as Microsoft refreshes the base image. Inline pins break the build
#    every few weeks. Instead we (a) `apt-get upgrade` so each rebuild absorbs
#    the latest security patches, and (b) pin reproducibility at the image
#    digest level (step 1).
#
# 3. Monitoring:
#      - Dependabot on the GitHub repo for the base image tag.
#      - Subscribe security@debian.org for libreoffice / tesseract / poppler.
#      - Pin Python deps in requirements.txt; run `pip-audit` in CI.
#
# 4. Promotion: After monthly rebuild, validate with
#    `pytest tests/test_hardening.py` inside the image, then push digest to
#    ACR and update ACA in one transaction.
# ----------------------------------------------------------------------------

# Install LibreOffice headless (DOCX/PPTX -> PDF rendering) and Tesseract OCR.
# `apt-get upgrade` pulls the latest patch versions for already-installed
# packages every build, so monthly rebuilds absorb security fixes automatically.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends \
        libreoffice-writer \
        libreoffice-impress \
        tesseract-ocr \
        tesseract-ocr-eng \
        poppler-utils \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Tell LibreOffice to use /tmp for its user profile (writable in containers)
ENV HOME=/tmp

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY . /home/site/wwwroot
