#!/usr/bin/env bash
# =============================================================================
# CLIA Mini-SaaS — Lancement 1-Clic de la Demo Live dans Codespaces
# - Port 8000 : API Gateway Section 5.4 (DL Multimodal, DLP RGPD/09-08, FinOps ML, HITL DL)
# - Port 8787 : Studio Workflow End-to-End 3D Interactif (/workflow-3d-e2e.html)
# =============================================================================
set -euo pipefail

PID_3D=""
if ! ss -ltn 2>/dev/null | grep -q ':8787 '; then
  echo "[CLIA] Demarrage du Studio Workflow 3D sur le port 8787..."
  python -m http.server 8787 --bind 0.0.0.0 --directory docs &
  PID_3D=$!
else
  echo "[CLIA] Studio Workflow 3D deja actif sur le port 8787."
fi

trap '[ -n "$PID_3D" ] && kill "$PID_3D" 2>/dev/null || true' EXIT

echo "[CLIA] Demarrage de l'API Gateway Section 5.4 sur le port 8000..."
echo "  -> Ouvrez l'onglet PORTS dans Codespaces :"
echo "     - Port 8787 : ajoutez /workflow-3d-e2e.html pour l'animation 3D"
echo "     - Port 8000 : console API + /healthz + endpoints Section 5.4"
python services/api-gateway/local_server.py --host 0.0.0.0 --port 8000
