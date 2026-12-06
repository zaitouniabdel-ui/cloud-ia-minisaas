#!/usr/bin/env bash
# =============================================================================
# CLIA Mini-SaaS : Deploiement Helm Idempotent du Socle Plateforme (<= 12 Go RAM)
# Tickets Jira : CLIA-9, CLIA-10, CLIA-11, CLIA-13
# =============================================================================
set -euo pipefail

echo "[Helm] Ajout et mise a jour des depots officiels (100% gratuits / OSS)..."
helm repo add codecentric https://codecentric.github.io/helm-charts --force-update
helm repo add minio https://charts.min.io/ --force-update
helm repo add qdrant https://qdrant.github.io/qdrant-helm --force-update
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts --force-update
helm repo add opencost https://opencost.github.io/opencost-helm-chart --force-update
helm repo update

gen_secret() {
  openssl rand -hex 16
}

echo "[Zero-Trust] Generation locale des Kubernetes Secrets (aucun mot de passe en dur dans Git)..."
kubectl -n platform-core create secret generic clia-postgres-secret \
  --from-literal=postgres-password="$(gen_secret)" \
  --from-literal=app-password="$(gen_secret)" \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl -n platform-core create secret generic clia-keycloak-secret \
  --from-literal=admin-password="$(gen_secret)" \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl -n platform-data create secret generic clia-minio-secret \
  --from-literal=rootUser="cliaadmin" \
  --from-literal=rootPassword="$(gen_secret)" \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl -n platform-data create secret generic clia-rabbitmq-secret \
  --from-literal=rabbitmq-password="$(gen_secret)" \
  --from-literal=rabbitmq-erlang-cookie="$(gen_secret)" \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl -n monitoring create secret generic clia-grafana-secret \
  --from-literal=admin-user="admin" \
  --from-literal=admin-password="$(gen_secret)" \
  --dry-run=client -o yaml | kubectl apply -f -

echo "[Data] Injection du schema PostgreSQL 16 RLS et des definitions RabbitMQ DLQ..."
kubectl -n platform-core create configmap clia-postgres-rls-init \
  --from-file=01_schema_rls.sql=infra/data/postgres/01_schema_rls.sql \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl -n platform-data create secret generic clia-rabbitmq-definitions \
  --from-file=load_definition.json=infra/data/rabbitmq/definitions.json \
  --dry-run=client -o yaml | kubectl apply -f -

echo "[Observability] Injection des 3 Dashboards Grafana CLIA..."
kubectl -n monitoring create configmap clia-grafana-dashboards \
  --from-file=observability/grafana/dashboards/01-finops-s3-tiering.json \
  --from-file=observability/grafana/dashboards/02-dl-dlp-rag-agentic.json \
  --from-file=observability/grafana/dashboards/03-sre-noisy-neighbor.json \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl -n monitoring label configmap clia-grafana-dashboards grafana_dashboard=1 --overwrite

echo "[Helm 1/7] Deploiement Prometheus + Grafana + CRDs ServiceMonitor (monitoring)..."
helm upgrade --install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
  -n monitoring -f infra/helm/values-kube-prometheus-stack.yaml --wait --timeout 8m

echo "[Helm 2/7] Deploiement PostgreSQL 16 RLS (platform-core)..."
helm upgrade --install postgresql oci://registry-1.docker.io/bitnamicharts/postgresql \
  -n platform-core -f infra/helm/values-postgresql.yaml --wait --timeout 5m

echo "[Helm 3/7] Deploiement Keycloak OIDC SSO (platform-core)..."
helm upgrade --install keycloak codecentric/keycloakx \
  -n platform-core -f infra/helm/values-keycloak.yaml --wait --timeout 5m

echo "[Helm 4/7] Deploiement RabbitMQ + DLQ (platform-data)..."
helm upgrade --install rabbitmq oci://registry-1.docker.io/bitnamicharts/rabbitmq \
  -n platform-data -f infra/helm/values-rabbitmq.yaml --wait --timeout 5m

echo "[Helm 5/7] Deploiement MinIO S3 Securise (platform-data)..."
helm upgrade --install minio oci://registry-1.docker.io/bitnamicharts/minio \
  -n platform-data -f infra/helm/values-minio.yaml --wait --timeout 5m

echo "[Helm 6/7] Deploiement Qdrant OSS Vector DB (ai-platform)..."
helm upgrade --install qdrant qdrant/qdrant \
  -n ai-platform -f infra/helm/values-qdrant.yaml --wait --timeout 5m

echo "[Helm 7/7] Deploiement OpenCost FinOps FOCUS (monitoring)..."
helm upgrade --install opencost opencost/opencost \
  -n monitoring -f infra/helm/values-opencost.yaml --wait --timeout 5m

echo "[Observability] Application des regles PromQL FinOps & anti-Noisy Neighbor..."
kubectl apply -f observability/prometheus/finops-rules.yaml

echo "[OK] Socle plateforme CLIA deploye dans le budget local <= 12 Go RAM."
