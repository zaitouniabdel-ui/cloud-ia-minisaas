# Cloud-IA Multi-Tenant Mini-SaaS (`CLIA`)

Plateforme collaborative multi-locataires Cloud-Native augmentée par une **IA Bi-Modale** (**Deep Learning Multimodal/DLP ONNX INT8** et **Machine Learning FinOps Prédictif**), construite sur une pile **100 % gratuite et reproductible localement** (`k3d`, `OpenTofu`, `Kyverno`, `Keycloak`, `MinIO S3`, `RabbitMQ`, `PostgreSQL 16 RLS`, `Prometheus`, `Grafana`, `OpenCost`).

## Documentation & Gouvernance

| Document | Rôle |
|---|---|
| [docs/RAPPORT_FINAL_CLOUD_COMPUTING.md](./docs/RAPPORT_FINAL_CLOUD_COMPUTING.md) | **Rapport Final Académique** complet + exports synchronisés ([DOCX](./docs/RAPPORT_FINAL_CLOUD_COMPUTING.docx), [PDF](./docs/RAPPORT_FINAL_CLOUD_COMPUTING.pdf)) |
| [CAHIER_DES_CHARGES_CLOUD_IA.md](./CAHIER_DES_CHARGES_CLOUD_IA.md) | Spécification exhaustive (architecture Cloud-Native, IA bi-modale DL & ML, FinOps, sécurité Zero-Trust, Chaos, Scrum) |
| [jira_backlog_3semaines.csv](./jira_backlog_3semaines.csv) | Backlog Jira Cloud Free (5 Epics, 22 tickets Fibonacci, 3 Sprints, 90 SP) |
| [docs/RAPPORT_AUDIT_IGOV.md](./docs/RAPPORT_AUDIT_IGOV.md) | Rapport d'Audit IGOV (`CLIA-32`) : Zero-Trust, RGPD/09-08, benchmarks ML/DL empiriques (`27/27`) & Chaos (`4/4`) |
| [docs/TRAME_SOUTENANCE_LIVE.md](./docs/TRAME_SOUTENANCE_LIVE.md) | Conducteur soutenance live 20 min (M1–M4), script démo 7 min (2 onglets SSE + FinOps ML) & 10 questions jury (`CLIA-31`) |
| [docs/MODE_OPERATOIRE_ML_DL_CLI.md](./docs/MODE_OPERATOIRE_ML_DL_CLI.md) | **Mode Opératoire GUI & CLI — ML FinOps & Deep Learning** (exécution temps réel poste par poste pour `M3` & `M4`) |
| [docs/MODE_OPERATOIRE_CLOUD_COMPUTING_CLI.md](./docs/MODE_OPERATOIRE_CLOUD_COMPUTING_CLI.md) | **Mode Opératoire GUI & CLI — Cloud Computing, Zero-Trust, IaC, Collaboration 4 PC & Chaos** (postes `M1`–`M4`) |
| [docs/demo-portal.html](./docs/demo-portal.html) | **Portail Collaboratif Multi-Locataires (`/demo`)** — Facturation & Comptabilité (**Société E&E**, **Télécom A**, **Restaurant B** + Onboarding + SSE temps réel + FinOps ML live) |
| [docs/workflow-3d-e2e.html](./docs/workflow-3d-e2e.html) | Studio interactif **3D IA Bi-Modale (`/3d`)** (`4` tests Deep Learning + `4` tests ML FinOps, caméras `Focus DL`/`Focus ML`, **`8/8 PASS`**) |

## Tester en Ligne en 1 Clic (GitHub Codespaces — 0 €)

Grâce à [`.devcontainer/devcontainer.json`](./.devcontainer/devcontainer.json), chaque membre de l'équipe (`M1`–`M4`) peut tester tout le projet dans son navigateur sans rien installer :

1. Ouvrez le dépôt GitHub → **`<> Code`** → onglet **`Codespaces`** → **`Create codespace on main`**.
2. Attendez la fin automatique de [`.devcontainer/post-create.sh`](./.devcontainer/post-create.sh) (installe Python `3.11`, toutes les bibliothèques ML/DL/FinOps, `kubectl v1.31.4`, `k3d v5.8.3`, `Helm v3.17.3` et `OpenTofu v1.8.8`).
3. Lancez l'une des commandes suivantes dans le terminal intégré :

```bash
# 1. Démarrer le Portail Multi-Locataires (/demo) + Studio 3D (/3d) sur :8000
python services/api-gateway/local_server.py --host 127.0.0.1 --port 8000
# Ou dans Codespaces :
bash .devcontainer/start-demo.sh

# 2. Exécuter l'ensemble des tests automatisés et les 4 scénarios Chaos
python -m unittest discover -s tests -p "test_*.py" -v
python tests/chaos/run_all_scenarios.py

# 3. Déployer le cluster Kubernetes k3d + OpenTofu + Helm complet dans Codespaces
k3d cluster create --config infra/k3d/cluster-config.yaml
cd infra/opentofu && tofu init && tofu apply -auto-approve && cd ../..
bash infra/helm/install-platform.sh
```

## Prérequis Locaux

- Docker Engine / Docker Desktop `>= 24.0` (10 à 12 Go RAM alloués)
- `k3d >= 5.6`, `kubectl`, `helm >= 3.14`, `opentofu >= 1.7`
- Python `>= 3.11`

## Démarrage Rapide (Sprint 1)

```bash
# 1. Valider les contrats, schémas JSON, policies Kyverno et les pipelines ML/DL (hors-ligne)
make test

# 2. Démarrer le cluster local k3d, le socle OpenTofu multi-tenant et Kyverno
make up

# 3. Provisionner un nouveau locataire à la volée (< 120 s)
make onboard-tenant TENANT=audit COST_CENTER=cc-audit-01

# 4. Générer le jeu de données synthétique FinOps (60 jours) & logs S3 RFM
python services/finops-ml/generate_synthetic_data.py --output-dir data/generated
```

## Structure du Monorepo

| Répertoire | Contenu | Tickets Jira |
|---|---|---|
| `infra/k3d/` | Configuration cluster Kubernetes local multi-nœuds + Traefik | `CLIA-7` |
| `infra/opentofu/` | Module déclaratif multi-tenant (`Namespace`, `ResourceQuota`, `LimitRange`, `NetworkPolicy`) | `CLIA-8` |
| `infra/kyverno/` | `ClusterPolicy` Zero-Trust (`non-root`, `limits`, tags FinOps obligatoires) | `CLIA-15` |
| `infra/helm/` | 6 charts Helm allégés (`<= 3,5 Go` limites RAM) + script `install-platform.sh` | `CLIA-9`, `CLIA-10`, `CLIA-13` |
| `infra/data/` | Schéma PostgreSQL 16 RLS, topologie RabbitMQ DLQ (4 files) & init MinIO S3/ILM | `CLIA-9`, `CLIA-10`, `CLIA-11` |
| `contracts/` | Contrats JSON Schema CloudEvents v1.0 (`doc.uploaded`, `dl.hitl.review`, `finops.anomaly`) & labels FinOps FOCUS | `CLIA-11` |
| `services/api-gateway/` | Socle FastAPI Zero-Trust avec validation JWT Keycloak, ingestion DL & prévision ML FinOps | `CLIA-12` |
| `observability/prometheus/` | Règles PromQL FinOps virtuel & détection throttling *Noisy Neighbor* | `CLIA-13` |
| `observability/grafana/` | 3 dashboards JSON provisionnés (FinOps/S3, DL/DLP/ONNX, SRE/Noisy Neighbor) | `CLIA-27` |
| `observability/evidently/` | Détecteur Data Drift statistique (`KS` + `PSI`, rapport HTML Evidently-ready) | `CLIA-27` |
| `services/dl-multimodal/` | Worker DL Multimodal/DLP PII (RGPD/09-08), benchmark ONNX INT8 & routage HITL d'incertitude DL | `CLIA-19`, `CLIA-20` |
| `services/finops-ml/` | Générateur 60j, benchmark 3 modèles *Noisy Neighbor*, prévision J+30 & Tiering S3 ML | `CLIA-14`, `CLIA-22`, `CLIA-23`, `CLIA-24` |
| `tests/` | Suite de tests unitaires/contrats/E2E HTTP + 4 scénarios Chaos Engineering (`tests/chaos/`) | `CLIA-28`, `CLIA-29` |
