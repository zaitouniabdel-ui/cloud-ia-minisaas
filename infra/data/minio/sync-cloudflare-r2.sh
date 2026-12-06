#!/usr/bin/env bash
# =============================================================================
# CLIA Mini-SaaS : Passerelle DR Hybride vers Cloudflare R2 Free Tier [CLIA-18]
# Quotas Free Tier verifies (dec. 2026) :
#   - 10 Go-mois/mois (classe Standard uniquement)
#   - 1M Class A ops / 10M Class B ops / 0 USD frais d'egress
# =============================================================================
set -euo pipefail

MINIO_ALIAS="${MINIO_ALIAS:-clia}"
R2_ALIAS="${R2_ALIAS:-cloudflare-r2}"
R2_ACCOUNT_ID="${CF_R2_ACCOUNT_ID:-}"
R2_ACCESS_KEY="${CF_R2_ACCESS_KEY_ID:-}"
R2_SECRET_KEY="${CF_R2_SECRET_ACCESS_KEY:-}"
R2_BUCKET="${CF_R2_BUCKET:-clia-dr-standard}"
TENANTS="${TENANTS:-finance tech}"
DRY_RUN="${DRY_RUN:-true}"

if [[ "${DRY_RUN}" == "true" ]]; then
  echo "[R2 DR Dry-Run] Simulation replication S3 Zero-Egress vers Cloudflare R2 Standard (10 Go Free Tier)."
  for tenant in ${TENANTS}; do
    echo "  -> mc mirror --overwrite ${MINIO_ALIAS}/tenant-${tenant}-hot ${R2_ALIAS}/${R2_BUCKET}/${tenant}/"
  done
  exit 0
fi

if [[ -z "${R2_ACCOUNT_ID}" || -z "${R2_ACCESS_KEY}" || -z "${R2_SECRET_KEY}" ]]; then
  echo "Erreur : definir CF_R2_ACCOUNT_ID, CF_R2_ACCESS_KEY_ID et CF_R2_SECRET_ACCESS_KEY." >&2
  exit 1
fi

mc alias set "${R2_ALIAS}" "https://${R2_ACCOUNT_ID}.r2.cloudflarestorage.com" "${R2_ACCESS_KEY}" "${R2_SECRET_KEY}"
for tenant in ${TENANTS}; do
  echo "[R2 DR] Replication Zero-Egress du bucket chaud tenant-${tenant}-hot..."
  mc mirror --overwrite "${MINIO_ALIAS}/tenant-${tenant}-hot" "${R2_ALIAS}/${R2_BUCKET}/${tenant}/"
done
echo "[R2 DR] Synchronisation Cloudflare R2 Free Tier terminee (0 USD egress)."
