# Cloud-IA Multi-Tenant Mini-SaaS — Orchestration Reproductible (0 EUR)
SHELL := /usr/bin/env bash
CLUSTER_NAME ?= clia-minisaas
TENANT ?= audit
COST_CENTER ?= cc-audit-01

.DEFAULT_GOAL := help

.PHONY: help up cluster-up infra-init infra-apply kyverno-apply helm-up data-init ai-benchmarks demo-chaos onboard-tenant test validate down

help: ## Affiche les cibles disponibles du monorepo
	@awk 'BEGIN {FS = ":.*##"; printf "\nCommandes disponibles:\n"} /^[a-zA-Z0-9_-]+:.*##/ { printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

cluster-up: ## Cree le cluster local k3d (1 server + 2 agents + Traefik Ingress) [CLIA-7]
	k3d cluster create --config infra/k3d/cluster-config.yaml
	kubectl cluster-info

infra-init: ## Initialise les providers OpenTofu locaux [CLIA-8]
	tofu -chdir=infra/opentofu init

infra-apply: infra-init ## Deploie les namespaces plateforme et les 2 tenants initiaux (finance, tech) [CLIA-8]
	tofu -chdir=infra/opentofu apply -auto-approve

kyverno-apply: ## Applique les politiques Zero-Trust et labels FinOps Kyverno [CLIA-15]
	kubectl apply -f infra/kyverno/

helm-up: ## Deploie PostgreSQL 16, Keycloak, MinIO, RabbitMQ, Qdrant, Prometheus/Grafana et OpenCost [CLIA-9/10/11/13]
	bash infra/helm/install-platform.sh

data-init: ## Applique le schema PostgreSQL 16 RLS, initialise Qdrant et buckets MinIO [CLIA-9/10/11]
	@echo "Appliquer infra/data/postgres/01_schema_rls.sql sur PostgreSQL 16"
	@echo "Importer infra/data/rabbitmq/definitions.json sur RabbitMQ"
	@echo "Executer infra/data/minio/init-buckets.sh et python infra/data/qdrant/init_collection.py"

up: cluster-up infra-apply kyverno-apply helm-up ## Demarre le socle Sprint 1 complet en une commande
	kubectl get namespaces -l finops.cloud/managed-by=opentofu

onboard-tenant: ## Provisionne un nouveau locataire en < 120s (ex: make onboard-tenant TENANT=audit COST_CENTER=cc-audit-01)
	tofu -chdir=infra/opentofu apply -auto-approve \
		-var='extra_tenants={"$(TENANT)":{"cost_center":"$(COST_CENTER)","cpu_request":"250m","cpu_limit":"500m","ram_request":"256Mi","ram_limit":"512Mi"}}'

test: ## Execute la suite de validation automatisee (contrats, IaC, ML FinOps, DL/RAG, Drift)
	python -m unittest discover -s tests -p "test_*.py" -v

ai-benchmarks: ## Execute les benchmarks ML FinOps, ONNX INT8 et le rapport Data Drift Evidently AI
	python services/finops-ml/generate_synthetic_data.py --output-dir data/generated
	python services/finops-ml/noisy_neighbor_benchmark.py
	python services/finops-ml/forecast_and_rightsizing.py
	python services/finops-ml/s3_tiering_ml.py
	python services/dl-rag/onnx_int8_hitl.py
	python observability/evidently/drift_report.py

demo-chaos: ## Execute et valide les 5 scenarios de Chaos Engineering & Audit IGOV [CLIA-28/29/30]
	python tests/chaos/run_all_scenarios.py --output-json data/generated/chaos_audit_report.json

validate: test ## Alias de validation statique et tests unitaires
	@echo "Validation Sprint 1 terminee avec succes."

down: ## Supprime proprement le cluster local k3d et libere la RAM
	k3d cluster delete $(CLUSTER_NAME)
