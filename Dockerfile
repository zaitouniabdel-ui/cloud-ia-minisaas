# =============================================================================
# CLIA Mini-SaaS — Image Docker Hugging Face Spaces (2 vCPU / 16 Go RAM, Port 7860)
# Expose /demo (Portail Multi-Tenant + Coffre PDF + SSE), /3d (Studio 3D 8/8) & /drift
# =============================================================================
FROM python:3.11.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HOST=0.0.0.0 \
    PORT=7860 \
    CLIA_WARMUP=1

RUN groupadd -g 1000 user \
    && useradd -m -u 1000 -g 1000 user

WORKDIR /app

COPY --chown=1000:1000 requirements.txt ./requirements.txt
RUN python -m pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY --chown=1000:1000 services/ ./services/
COPY --chown=1000:1000 docs/ ./docs/
COPY --chown=1000:1000 contracts/ ./contracts/
COPY --chown=1000:1000 observability/ ./observability/
COPY --chown=1000:1000 infra/ ./infra/
COPY --chown=1000:1000 tests/chaos/ ./tests/chaos/
COPY --chown=1000:1000 data/sample_pdfs/ ./data/sample_pdfs/

RUN mkdir -p /app/storage /app/data/generated \
    && chown -R 1000:1000 /app/storage /app/data/generated

USER 1000:1000

# Pre-genere le rapport HTML Data Drift (/drift) pour une reponse immediate des le demarrage
RUN python services/finops-ml/generate_synthetic_data.py --output-dir data/generated --days 60 --objects 600 \
    && python observability/evidently/drift_report.py \
        --input-csv data/generated/finops_metrics_60d.csv \
        --output-json data/generated/drift_report.json \
        --output-html data/generated/evidently_drift_report.html

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:7860/healthz', timeout=3)" || exit 1

CMD ["python", "services/api-gateway/local_server.py", "--host", "0.0.0.0", "--port", "7860", "--warmup"]
