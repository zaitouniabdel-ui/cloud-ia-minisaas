#!/usr/bin/env bash
# =============================================================================
# CLIA Mini-SaaS — Lancement 1-Clic du Serveur Live dans GitHub Codespaces
# - Port 8000 : Serveur complet CLIA (/demo, /3d, /drift, /healthz, Coffre PDF, SSE)
# - Port 8787 : Miroir statique Studio 3D (/workflow-3d-e2e.html)
# Usage :
#   bash .devcontainer/start-demo.sh              # premier plan (logs live)
#   bash .devcontainer/start-demo.sh --background # demarrage auto postStartCommand
# =============================================================================
set -euo pipefail

BACKGROUND=0
if [ "${1:-}" = "--background" ]; then
  BACKGROUND=1
fi

export PYTHONUNBUFFERED=1
export CLIA_WARMUP=1
export CLIA_JWT_SECRET="${CLIA_JWT_SECRET:-$(python -c 'import secrets; print(secrets.token_hex(32))')}"
export CLIA_PRESIGN_SECRET="${CLIA_PRESIGN_SECRET:-$(python -c 'import secrets; print(secrets.token_hex(32))')}"

# Pre-genere le rapport HTML Data Drift si absent
if [ ! -f data/generated/evidently_drift_report.html ]; then
  mkdir -p data/generated
  python services/finops-ml/generate_synthetic_data.py --output-dir data/generated --days 60 --objects 600 >/dev/null 2>&1 || true
  python observability/evidently/drift_report.py \
    --input-csv data/generated/finops_metrics_60d.csv \
    --output-json data/generated/drift_report.json \
    --output-html data/generated/evidently_drift_report.html >/dev/null 2>&1 || true
fi

if ! ss -ltn 2>/dev/null | grep -q ':8787 '; then
  nohup python -m http.server 8787 --bind 0.0.0.0 --directory docs >/tmp/clia-3d.log 2>&1 &
fi

if [ -n "${CODESPACE_NAME:-}" ] && [ -n "${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}" ]; then
  BASE_URL="https://${CODESPACE_NAME}-8000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
else
  BASE_URL="http://127.0.0.1:8000"
fi

echo "[CLIA] Serveur Codespace pret (passez le port 8000 en 'Public' dans l'onglet PORTS) :"
echo "  - Portail Multi-Tenant (/demo) : ${BASE_URL}/demo"
echo "  - Studio 3D IA Bi-Modale (/3d) : ${BASE_URL}/3d"
echo "  - Rapport Data Drift (/drift)  : ${BASE_URL}/drift"

if [ "$BACKGROUND" -eq 1 ]; then
  if ! ss -ltn 2>/dev/null | grep -q ':8000 '; then
    nohup python services/api-gateway/local_server.py --host 0.0.0.0 --port 8000 --warmup >/tmp/clia-server.log 2>&1 &
  fi
  exit 0
fi

python services/api-gateway/local_server.py --host 0.0.0.0 --port 8000 --warmup
