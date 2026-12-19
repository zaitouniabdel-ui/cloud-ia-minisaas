#!/usr/bin/env bash
# =============================================================================
# CLIA Mini-SaaS : Bootstrap Idempotent des Buckets S3 MinIO Multi-Tenants
# Ticket Jira : CLIA-9 (MinIO S3 Hot/Cold/Quarantine + Notifications RabbitMQ)
# =============================================================================
set -euo pipefail

MINIO_ALIAS="${MINIO_ALIAS:-clia}"
MINIO_ENDPOINT="${MINIO_ENDPOINT:-http://minio.platform-data.svc.cluster.local:9000}"
MINIO_ROOT_USER="${MINIO_ROOT_USER:-minioadmin}"
MINIO_ROOT_PASSWORD="${MINIO_ROOT_PASSWORD:-minioadmin}"
TENANTS="${TENANTS:-societe-ee telecom-a restaurant-b}"
AMQP_ARN="${AMQP_ARN:-arn:minio:sqs::CLIA:amqp}"

echo "[MinIO] Configuration de l'alias ${MINIO_ALIAS} -> ${MINIO_ENDPOINT}"
mc alias set "${MINIO_ALIAS}" "${MINIO_ENDPOINT}" "${MINIO_ROOT_USER}" "${MINIO_ROOT_PASSWORD}"

for tenant in ${TENANTS}; do
  HOT="tenant-${tenant}-hot"
  COLD="tenant-${tenant}-cold"
  QUAR="tenant-${tenant}-quarantine"

  echo "[MinIO] Provisioning buckets isoles pour locataire: ${tenant}"
  for bucket in "${HOT}" "${COLD}" "${QUAR}"; do
    mc mb --ignore-existing "${MINIO_ALIAS}/${bucket}"
    mc version enable "${MINIO_ALIAS}/${bucket}"
  done

  # Notification asynchrone vers RabbitMQ a chaque upload dans le bucket HOT
  mc event add "${MINIO_ALIAS}/${HOT}" "${AMQP_ARN}" --event put --ignore-existing || true

  # Regle ILM initiale de nettoyage des versions non courantes (sobriete FinOps)
  mc ilm rule add --noncurrent-expire-days 30 "${MINIO_ALIAS}/${HOT}" || true

  # Politique IAM least-privilege scopee uniquement aux buckets du locataire
  cat > "/tmp/policy-${tenant}.json" <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:ListBucket", "s3:GetObjectTagging"],
      "Resource": [
        "arn:aws:s3:::${HOT}",
        "arn:aws:s3:::${HOT}/*",
        "arn:aws:s3:::${COLD}",
        "arn:aws:s3:::${COLD}/*"
      ]
    }
  ]
}
EOF
  mc admin policy create "${MINIO_ALIAS}" "policy-tenant-${tenant}" "/tmp/policy-${tenant}.json" || true
  rm -f "/tmp/policy-${tenant}.json"
done

echo "[MinIO] Provisioning multi-tenant termine avec succes."
