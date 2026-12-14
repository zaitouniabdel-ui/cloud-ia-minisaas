# Rapport d'Audit IGOV — Gouvernance, Sécurité Zero-Trust, Conformité RGPD/09-08, Benchmarks IA & FinOps (`CLIA-32`)

> **Verdict d'Audit :** **CONFORME — PRÊT POUR SOUTENANCE LIVE**  
> **Projet :** Plateforme Mini-SaaS Collaborative Multi-Locataires Augmentée par l'IA (ML, DL & Agentic) et Gouvernance FinOps Prédictive (`CLIA`)  
> **Coût d'infrastructure constaté :** **0.00 € / 0.00 MAD** (100 % OSS, reproductible hors-ligne, Free Tiers vérifiés)  
> **Date d'audit :** 14 décembre 2026 — **Équipe :** `M1`, `M2`, `M3`, `M4`  
> **Rapport Académique Complet :** [RAPPORT_FINAL_CLOUD_COMPUTING.md](./RAPPORT_FINAL_CLOUD_COMPUTING.md) | [RAPPORT_FINAL_CLOUD_COMPUTING.docx](./RAPPORT_FINAL_CLOUD_COMPUTING.docx)

---

## 1. Synthèse Exécutive et Tableau de Bord des KPI

Cet audit consolide les preuves empiriques collectées sur le dépôt GitHub ([zaitouniabdel-ui/cloud-ia-minisaas](https://github.com/zaitouniabdel-ui/cloud-ia-minisaas)), le pipeline CI/CD **GitHub Actions** (`16+` runs verts), le suivi Scrum **Jira Cloud (`CLIA` — 32/32 Done)** et le **déploiement réel sur cluster Kubernetes `k3d` (`v1.31.4`, 24 pods workloads actifs)**. L'ensemble des objectifs mesurables définis dans le [Cahier des Charges](../CAHIER_DES_CHARGES_CLOUD_IA.md) a été vérifié par tests automatisés (`33 / 33 OK`), tests live sur `k3d`, benchmarks reproductibles et exécution des **5 scénarios de Chaos Engineering**.

| Domaine | KPI / SLO Audité | Cible Cahier des Charges | Résultat Mesuré | Statut |
|---|---|---:|---:|---|
| **Gouvernance & Qualité** | Suite automatisée (`Ruff` + `unittest`) & CI GitHub Actions | `100 %` vert | `33 / 33 OK` (dont 3 E2E HTTP Section 5.4), `0` erreur Ruff, CI `Success` (`1m 15s`–`1m 31s`, smoke test Docker live) | **CONFORME** |
| **Zero-Trust & Isolation (Live `k3d`)** | Fuites réseau / SQL RLS / RAG cross-tenant / actions HITL non approuvées | `0` | **`NetworkPolicy` bloque `finance` → `tech` en live**, **`PostgreSQL 16 FORCE RLS` (`1` vs `0` ligne)**, **Kyverno `Enforce` bloque `rogue-pod`**, `0` fuite RAG, `0` mutation HITL non approuvée | **CONFORME** |
| **Supply Chain DevSecOps** | Vulnérabilités `CRITICAL`/`HIGH` IaC & image Docker | `0` | `0` CVE (Trivy `v0.36.0` SHA immuable, Alpine multi-stage) | **CONFORME** |
| **Budget RAM Local (Mesuré `k3d`)** | Empreinte mémoire cluster 3 nœuds (`k3s v1.31.4`, 24 pods) | `<= 12.0 GiB` | **`3.01`–`4.10 GiB` mesurés** via `kubectl top nodes` (`2.19 GiB` req / `4.50 GiB` lim Helm) | **CONFORME** |
| **ML Anti-*Noisy Neighbor*** | Meilleur F1-Score parmi 3 modèles (`IF`, `LOF`, `Autoencoder`) | `>= 0.88` | **`0.9231`** (`PR-AUC = 1.0000`, `0.246 ms`) | **DÉPASSÉ** |
| **ML Prévision FinOps J+30** | Erreur `MAPE` backtesting 14 jours par locataire | `<= 15.0 %` | **`3.72 %`** (`finance: 3.18 %`, `tech: 4.26 %`) | **DÉPASSÉ** |
| **ML Tiering S3 (RFM)** | Économie mensuelle simulée vs 100 % HOT & `ROC-AUC` | `>= 25.0 %` / `>= 0.80` | **`32.63 %`** d'économie / **`ROC-AUC = 0.9050`** | **DÉPASSÉ** |
| **DL Quantification INT8** | Réduction empreinte poids & accélération P95 CPU | `>= 40 %` / `>= 1.8x` | **`-74.74 %`** poids, **`2.04x`** P95 (`fidélité 0.99988`) | **DÉPASSÉ** |
| **Résilience Bus (Chaos S4)** | Perte de messages sur panne worker DL (`replicas=0`) | `0.0 %` | **`0.0 %`** (`5/5` préservés en `clia.dlq` puis rejoués) | **CONFORME** |
| **Coût Financier Total** | Dépense Cloud / Licences / Jira sur 3 semaines | `0.00 €` | **`0.00 €`** | **CONFORME** |

---

## 2. Audit de Sécurité Zero-Trust (NIST SP 800-207) & Supply Chain DevSecOps

### 2.1 Vérification de l'Isolation Multi-Locataires en 5 Couches

| Couche | Contrôle Implémenté | Artefact Audité | Vérification Automatisée |
|---|---|---|---|
| **1. Réseau (L3/L4)** | `NetworkPolicy` Default-Deny inter-tenants autorisant uniquement Traefik, DNS, `platform-data` et `platform-core` | [modules/tenant/main.tf](../infra/opentofu/modules/tenant/main.tf) | `test_opentofu_tenant_module_contains_isolation_primitives` + **S1 PASS** |
| **2. Compute & Admission** | `ResourceQuota`, `LimitRange`, `ServiceAccount` (`automount=false`) et 3 `ClusterPolicy` **Kyverno** en mode `Enforce` (`non-root`, `limits`, labels FinOps, interdiction `:latest`) | [infra/kyverno/](../infra/kyverno/) | `test_kyverno_policies_are_valid_and_enforced` + **S1 PASS** |
| **3. Identité (IAM/JWT)** | Extraction serveur exclusive de `tenant_id` et `cost_center` depuis les claims signés Keycloak ; rejet HTTP `403` sur tentative d'accès cross-tenant | [services/api-gateway/app/auth.py](../services/api-gateway/app/auth.py) | `test_jwt_tenant_extraction_and_cross_tenant_block` |
| **4. Stockage Objet & SQL** | Buckets S3 MinIO cloisonnés (`hot`, `cold`, `quarantine`), politiques IAM *least-privilege*, `existingSecret` (0 mot de passe dans Git), **PostgreSQL 16 `ENABLE` + `FORCE ROW LEVEL SECURITY`** sur les 5 tables métier | [01_schema_rls.sql](../infra/data/postgres/01_schema_rls.sql), [init-buckets.sh](../infra/data/minio/init-buckets.sh) | `test_postgres_rls_enabled_and_forced_on_all_tenant_tables` |
| **5. Données Vectorielles & IA** | Partitionnement HNSW Qdrant (`m=0`, `payload_m=16`, `is_tenant=True`), exclusion forcée `quarantined=False`, `PromptShield` (**OWASP LLM01**), registre MCP anti-usurpation (**OWASP LLM06**) | [init_collection.py](../infra/data/qdrant/init_collection.py), [hybrid_rag.py](../services/dl-rag/hybrid_rag.py), [mcp_tools.py](../services/agentic-orchestrator/mcp_tools.py) | `test_hybrid_rag_zero_cross_tenant_leakage_and_prompt_injection_shield` + **S3 PASS** |

### 2.2 Durcissement Supply Chain & DevSecOps CI/CD

L'audit du pipeline [.github/workflows/ci.yml](../.github/workflows/ci.yml) relève deux mesures de durcissement majeures validées en conditions réelles :

1. **Mitigation Supply Chain GitHub Actions (Post-Incident Trivy mars 2026) :** l'action de scan sécurité est épinglée sur le **SHA de commit immuable** `aquasecurity/trivy-action@a9c7b0f06e461e9d4b4d1711f154ee024b8d7ab8` (`v0.36.0`) au lieu d'un tag flottant mutable, éliminant le risque de détournement de tag.
2. **Durcissement des Images Conteneurs :** la migration de `python:3.11.11-slim` vers une image multi-stage **`python:3.13-alpine`** patchée (`apk upgrade --no-cache`), purgée de `pip`/`setuptools`/`wheel` en runtime, exécutée en `USER 10001:10001` avec `HEALTHCHECK` a ramené le nombre de vulnérabilités `CRITICAL` et `HIGH` détectées par Trivy à **`0`** (`docker-build-and-scan` vert en `33–35 s`).

---

## 3. Audit de Conformité RGPD (UE 2016/679) & Loi Marocaine n° 09-08 (CNDP)

| Exigence Réglementaire | Implémentation Technique CLIA | Preuve de Conformité |
|---|---|---|
| **Minimisation & Détection PII** *(Loi 09-08 Art. 3 / RGPD Art. 5)* | Détection automatique avant indexation RAG : **CIN marocaine** (`[A-Z]{1,2}\d{5,6}`), **IBAN marocain ISO 13616** (`MA` + 26 chiffres = 28 car.) et RIB 24 chiffres, téléphone `+212`, email, carte bancaire validée par **algorithme de Luhn**. | `dlp_multimodal.py` + **Scénario Chaos S2 (`PASS`)** |
| **Confinement des Données Critiques** *(RGPD Art. 32)* | Tout document `C3` contenant une PII critique est déplacé atomiquement vers `tenant-<id>-quarantine` (`quarantined=True`) et exclu de tout index RAG. | **S2** (`target_bucket: tenant-finance-quarantine`) + **S3** (`quarantined_docs_leaked: 0`) |
| **Anonymisation Sortante** | Fonction `redact_pii()` remplaçant les spans sensibles par `[REDACTED_<TYPE>]` avant tout traitement externe non souverain. | `test_dlp_multimodal_rgpd_09_08_pii_and_quarantine` |
| **Souveraineté & Supervision Humaine (HITL)** *(AI Act / Loi 09-08)* | Inférence locale **Ollama** (`qwen2.5:3b` Q4_K_M), routage d'incertitude DL ($p_{\max} < 0.80$ ou $H_{\text{norm}} > 0.45$) vers `dl.hitl.review`, et porte d'approbation humaine RBAC obligatoire (`finops_admin`/`compliance_officer`) sur toute mutation agentique (`OPENTOFU_RIGHTSIZING`, `MINIO_ILM_TIERING`, `QUARANTINE_RELEASE`). | CloudEvents validés JSON Schema (`dl-hitl-review`, `finops-action`) + **S5 PASS** |
| **Traçabilité & Auditabilité** | Journalisation immuable dans PostgreSQL 16 (`hitl_reviews`, `s3_access_events`, `agent_executions`) sous politique `FORCE ROW LEVEL SECURITY`. | [01_schema_rls.sql](../infra/data/postgres/01_schema_rls.sql) |

---

## 4. Benchmarks Empiriques : ML FinOps, Deep Learning ONNX INT8 & Data Drift

Tous les résultats ci-dessous sont reproductibles en une commande via `make ai-benchmarks`.

### 4.1 Benchmark 3 Modèles ML Anti-*Noisy Neighbor* (`CLIA-22`)

Jeu de données : `2 880` observations horaires multi-tenants (`60 j × 24 h × 2 tenants`), entraînement non supervisé sur `1 821` heures normales, évaluation chronologique sur `1 008` heures incluant `24` anomalies injectées (`NOISY_NEIGHBOR_CPU`, `NOISY_NEIGHBOR_S3`, `RAM_LEAK`).

| Modèle Evalué | Precision | Recall | F1-Score | PR-AUC | Taux Faux Positifs (FPR) | Latence Inférence (1 008 pts) | Décision |
|---|---:|---:|---:|---:|---:|---:|---|
| `isolation_forest` (`n=200`) | `0.4000` | `0.6667` | `0.5000` | `0.7218` | `2.44 %` | `38.396 ms` | Écarté |
| `lof` (`novelty=True`, `k=25`) | `0.5854` | `1.0000` | `0.7385` | `1.0000` | `1.73 %` | `16.072 ms` | Challenger |
| **`autoencoder_onnx`** (`6→4→2→4→6`, P99.5) | **`0.8571`** | **`1.0000`** | **`0.9231`** | **`1.0000`** | **`0.41 %`** | **`0.246 ms`** | **PROMU** |

**Analyse technique :** l'autoencodeur capture simultanément les corrélations non linéaires entre throttling CPU, working set RAM et burst d'opérations S3, offrant un **F1-Score de `0.9231`** (`+18.5` points devant LOF) tout en étant **`65x` plus rapide** que LOF en inférence CPU.

### 4.2 Prévision FinOps J+30 & Right-Sizing Kubernetes (`CLIA-23`)

| Locataire | Backtest MAPE (14 j) | Budget Mensuel Virtuel | Prévision J+30 (IC 90 %) | Risque Dépassement | Gaspillage Idle (30 j) | Right-Sizing Recommandé (`P95 × 1.20`) | Économie Mensuelle |
|---|---:|---:|---:|---|---:|---|---:|
| **`finance`** | **`3.18 %`** | `12.50 \$` | **`15.67 \$`** `[15.13 ; 16.81]` | **OUI** | `8.15 \$` | CPU `500m → 425m` / RAM `512Mi → 418Mi` | **`1.98 \$/mois`** |
| **`tech`** | **`4.26 %`** | `14.00 \$` | **`15.80 \$`** `[15.14 ; 17.35]` | **OUI** | `8.17 \$` | CPU `500m → 428m` / RAM `512Mi → 418Mi` | **`1.92 \$/mois`** |
| **Moyenne / Total** | **`3.72 %`** | `26.50 \$` | **`31.47 \$`** | Alerte *Burn-Rate* | `16.32 \$` | Diffs OpenTofu générés + porte HITL | **`3.90 \$/mois`** |

### 4.3 Gestion Intelligente des Classes de Stockage Objet S3 (`CLIA-24`)

Classifieur `HistGradientBoostingClassifier` entraîné sur `400` objets S3 (`5.18 Go` cumulés, split stratifié 75/25) avec critère économique de rentabilité de transition :

| Métrique / Classe ILM | Valeur Mesurée |
|---|---:|
| **ROC-AUC / Brier Score** | **`0.9050`** / **`0.1329`** |
| **Classe HOT (`storage_tier=hot`, `0.0230 \$/Go-mois`)** | `272` objets (`2.4722 Go`) |
| **Classe WARM (`storage_tier=warm`, `0.0125 \$/Go-mois`)** | `41` objets (`1.0039 Go`) |
| **Classe COLD (`storage_tier=cold`, `0.0040 \$/Go-mois`)** | `87` objets (`1.7021 Go`) |
| **Coût 100 % HOT vs Coût Optimisé ML-ILM** | `0.11910 \$` → `0.08024 \$` (**`-32.63 %` d'économie mensuelle**) |

### 4.4 Benchmark Deep Learning FP32 vs ONNX INT8 (`CLIA-20`)

| Indicateur (Batch 64 documents sur CPU) | FP32 (Baseline) | INT8 Symétrique par Canal | Gain Mesuré |
|---|---:|---:|---:|
| **Empreinte Mémoire des Poids** | `1 552.00 Ko` | **`392.02 Ko`** | **`-74.74 %`** |
| **Latence CPU P50 / P95** | `20.430 ms` / `49.769 ms` | **`18.959 ms`** / **`24.375 ms`** | **`2.04x` sur P95** |
| **Fidélité Cosinus des Logits** | `1.00000` | **`0.99988`** | Perte `< 0.012 %` |

### 4.5 Surveillance du Data Drift Statistique (`CLIA-27` — KS + PSI)

Comparaison fenêtre de référence (J1–J30, `1 440` lignes) vs fenêtre courante (J31–J60, `1 440` lignes) :

| Feature Surveillée | Moyenne Réf | Moyenne Courante | Statistique KS (`p-value`) | PSI | Sévérité |
|---|---:|---:|---:|---:|---|
| `cpu_used_cores` | `0.18005` | `0.18054` | `0.0326` (`0.4271`) | `0.0156` | `STABLE` |
| `ram_used_gib` | `0.24021` | `0.23908` | `0.0493` (`0.0603`) | `0.0124` | `STABLE` |
| `cpu_throttling_ratio` | `0.01663` | `0.02082` | `0.0340` (`0.3751`) | `0.0197` | `STABLE` |
| `s3_put_ops` | `10.27708` | `6.80069` | `0.0528` (`0.0362`) | `0.0225` | `STABLE` |
| `ai_inferences` | `8.41042` | `5.56458` | `0.0444` (`0.1163`) | `0.0193` | `STABLE` |
| `hourly_cost_usd` | `0.02288` | `0.02193` | `0.1007` (`1e-06`) | `0.0814` | `MODERATE` *(croissance organique S3)* |

Le détecteur déclenche également `dataset_drift_detected = True` lors de notre test automatisé d'injection de dérive sévère (`+90 %` CPU/coût) et génère le rapport HTML autonome via `python observability/evidently/drift_report.py` (`make ai-benchmarks`).

### 4.6 Preuves d'Exécution Réelles sur Cluster Kubernetes `k3d` (`clia-minisaas`)

| Contrôle Exécuté en Direct dans `k3d` | Commande / Endpoint Vérifié | Résultat Constaté |
|---|---|---|
| **Multi-Tenancy applicatif (`finance` + `tech`)** | `http://tenant-finance.localtest.me/` & `http://tenant-tech.localtest.me/` | **`200 OK`** — 2 instances `FileBrowser 2.32.0` isolées (`readOnlyRootFilesystem: true`, `64Mi` req) |
| **Isolation Réseau L3/L4 (`NetworkPolicy`)** | Sonde conforme dans `tenant-finance` vers `tenant-finance` vs `tenant-tech` | Intra-tenant : `{"status":"OK"}` (**ALLOWED**) ; Cross-tenant : `Connection refused` (**BLOCKED**) |
| **Policy-as-Code Admission (`Kyverno Enforce`)** | `kubectl run rogue-pod -n tenant-finance --image=nginx:latest --dry-run=server` | **Refusé en direct** par `validate.kyverno.svc-fail` sur les 3 `ClusterPolicy` |
| **Isolation SQL (`PostgreSQL 16 FORCE RLS`)** | Insertion `finance` puis `SELECT count(*)` sous `finance` puis `tech` | `AS_FINANCE_VISIBLE_ROWS = 1` / **`AS_TECH_CROSS_TENANT_ROWS = 0`** |
| **Bus Événementiel (`RabbitMQ 4.0.5`)** | `rabbitmqctl list_queues` dans `platform-data/rabbitmq-0` | 5 files actives : `dl.ingest`, `dl.hitl.review`, `finops.anomalies`, `finops.actions`, `clia.dlq` |
| **Observabilité & API Live** | `http://grafana.localtest.me/d/clia-finops-s3/048db4a` & `http://api.localtest.me/docs` | Dashboard `CLIA 01` alimenté en live (`0.1000` vCPU idle, `\$0.0149` projection) & Swagger OAS 3.1 `200 OK` |

---

## 5. Preuves Empiriques des 5 Scénarios de Chaos Engineering (`CLIA-28/29/30`)

Exécution reproductible via `make demo-chaos` ([run_all_scenarios.py](../tests/chaos/run_all_scenarios.py)) :

| Scénario | Ticket Jira | Durée | Preuves Vérifiées | Verdict |
|---|---|---:|---|---|
| **S1 — Onboarding & Zero-Trust** | `CLIA-28` | `6.40 ms` | `extra_tenants` prêt, `NetworkPolicy` Default-Deny, `ResourceQuota`, `3` policies Kyverno `Enforce` | **PASS** |
| **S2 — DL Multimodal, DLP & HITL** | `CLIA-29` | `169.95 ms` | PDF propre → `INDEX_RAG` ; scan PII (`CIN_MAROC`, `RIB_IBAN`) → `tenant-finance-quarantine` ; ambigu → CloudEvent `dl.hitl.review` valide | **PASS** |
| **S3 — RAG Hybride & OWASP LLM01** | `CLIA-30` | `61.78 ms` | `finance` obtient `[bilan_q4.pdf#p.4]` ; **`0` fuite vers `tech`** ; `0` doc quarantaine ; Prompt Injection bloquée | **PASS** |
| **S4 — Panne Worker & DLQ RabbitMQ** | `CLIA-29` | `0.38 ms` | `5/5` messages préservés dans `clia.dlq` (quorum) puis rejoués à la reprise (**`0.0 %` perte**) | **PASS** |
| **S5 — *Noisy Neighbor* & FinOps Closed-Loop** | `CLIA-28` / `CLIA-26` | `4 617.80 ms` | `autoencoder_onnx` (`F1 = 0.8772–0.9231`) → `finops-agent` → auto-approbation non-admin bloquée → validation `finops_admin` → ticket `CLIA-900` + diff OpenTofu | **PASS** |

---

## 6. Bilan de Gouvernance Agile Scrum (Jira Cloud `CLIA` & GitHub)

```mermaid
flowchart LR
    A["Jira Cloud Free CLIA (Company-managed Scrum - 32 tickets / 106 SP)"] --> B["Branches feat/CLIA-XX & Smart Commits"]
    B --> C["GitHub Actions CI (Ruff + 33 Tests + OpenTofu + Trivy v0.36.0 + Docker Live Smoke)"]
    C --> D["GitHub for Atlassian (Sync auto Branches, Commits, PRs & Builds dans Jira)"]
    D --> E["Audit IGOV, k3d Live 24 Pods & Demo 0 EUR"]
```

- **Projet Scrum Company-managed :** [abdelilah-zaitouni.atlassian.net (`CLIA`)](https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1) — **6 Epics**, **26 Stories/Tasks** (`3` ou `5` SP Fibonacci, `106 SP` répartis à ±1 SP entre `M1`, `M2`, `M3`, `M4`), **3 Sprints clôturés (`32/32 Done`, `100 %`)**.
- **Intégration DevOps Bidirectionnelle Active :** **GitHub for Atlassian** connecté à `zaitouniabdel-ui/cloud-ia-minisaas` ; `16+` runs CI verts (dont tests E2E HTTP Section 5.4, OpenTofu, Trivy et smoke test HTTP live du conteneur Docker) + environnement **GitHub Codespaces** 1-clic (`.devcontainer/`).
- **Protection Quota Jira Free (`150 automation steps/mois`) :** pont REST API [jira_bridge.py](../services/agentic-orchestrator/jira_bridge.py) protégé par un cooldown de `24 h` par locataire.

---

## 7. Limites Identifiées et Feuille de Route V2 (Post-Soutenance)

| Limite Constatée en V1 (3 Semaines / 0 €) | Remédiation Prévue en V2 (Production) |
|---|---|
| Déploiement local mono-poste `k3d` (absence de haute disponibilité multi-AZ) | Migration sans modification applicative vers **Oracle Cloud OKE Always Free** ou cluster Kubernetes multi-zones via les mêmes modules OpenTofu/Helm. |
| Réplication **Cloudflare R2 Free** limitée à la classe *Standard* (`10 Go/mois`) | Activation d'une réplication hybride asynchrone *Disaster Recovery* vers R2 pour les buckets chauds et conservation de l'ILM Cold sur stockage objet dédié. |
| Évaluation RAG effectuée sur corpus de recette synthétique | Ajout d'un pipeline **RAGAS** continu sur corpus documentaire réel annoté et exportation systématique vers **MLflow Model Registry** distant. |
