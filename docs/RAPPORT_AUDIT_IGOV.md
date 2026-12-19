# Rapport d'Audit IGOV — Gouvernance, Sécurité Zero-Trust, Conformité RGPD/09-08, Benchmarks ML/DL & FinOps (`CLIA-32`)

> **Verdict d'Audit :** **CONFORME — PRÊT POUR SOUTENANCE LIVE**  
> **Projet :** Plateforme Mini-SaaS Collaborative Multi-Locataires Augmentée par l'IA Bi-Modale (**Machine Learning FinOps** & **Deep Learning Multimodal/DLP**) (`CLIA`)  
> **Coût d'infrastructure constaté :** **0.00 € / 0.00 MAD** (100 % OSS, reproductible hors-ligne, Free Tiers vérifiés)  
> **Date d'audit :** 19 décembre 2026 — **Équipe :** `M1`, `M2`, `M3`, `M4`  
> **Rapport Académique Complet :** [RAPPORT_FINAL_CLOUD_COMPUTING.md](./RAPPORT_FINAL_CLOUD_COMPUTING.md)

---

## 1. Synthèse Exécutive et Tableau de Bord des KPI

Cet audit consolide les preuves empiriques collectées sur le dépôt GitHub ([zaitouniabdel-ui/cloud-ia-minisaas](https://github.com/zaitouniabdel-ui/cloud-ia-minisaas)), le pipeline CI/CD **GitHub Actions**, le suivi Scrum **Jira Cloud (`CLIA`)** et le **déploiement réel sur cluster Kubernetes `k3d` (`v1.31.4`)**. L'ensemble des objectifs mesurables définis dans le [Cahier des Charges](../CAHIER_DES_CHARGES_CLOUD_IA.md) a été vérifié par tests automatisés (`27 / 27 OK`), tests live sur `k3d`, vérification navigateur multi-onglets (SSE + RBAC + contrôle FinOps ML), benchmarks reproductibles ML/DL sur 3 sociétés clientes (**Société E&E**, **Opérateur Télécom A**, **Restaurant B**) et exécution des **4 scénarios de Chaos Engineering**.

| Domaine | KPI / SLO Audité | Cible Cahier des Charges | Résultat Mesuré | Statut |
|---|---|---:|---:|---|
| **Gouvernance & Qualité** | Suite automatisée (`Ruff` + `unittest`) & CI GitHub Actions | `100 %` vert | `27 / 27 OK` (dont 4 E2E HTTP live SSE/RBAC/FinOps), `0` erreur statique, CI `Success` | **CONFORME** |
| **Collaboration Temps Réel & RBAC** | Flux SSE isolé par locataire, commentaires, validation RBAC | `0` fuite | **Vérifié 2 onglets live** (SSE instantané E&E, `0` fuite Resto B, `403` junior vs `200` DAF) | **CONFORME** |
| **Zero-Trust & Isolation (Live `k3d`)** | Fuites réseau / SQL RLS / accès API cross-tenant | `0` | **`NetworkPolicy` bloque cross-tenant en live**, **`PostgreSQL 16 FORCE RLS` (`1` vs `0` ligne)**, **Kyverno `Enforce` bloque `rogue-pod`**, HTTP `403` cross-tenant vérifié | **CONFORME** |
| **Supply Chain DevSecOps** | Vulnérabilités `CRITICAL`/`HIGH` IaC & image Docker | `0` | `0` CVE (Trivy `v0.36.0` SHA immuable, Alpine multi-stage) | **CONFORME** |
| **Budget RAM Local (`k3d` — 6 charts)** | Empreinte mémoire plateforme Helm (sans base vectorielle) | `<= 12.0 GiB` | `1.81 GiB` req / `3.50 GiB` lim Helm (cluster 3 nœuds `< 3.5 GiB` réels) | **CONFORME** |
| **ML Anti-*Noisy Neighbor*** | Meilleur F1-Score parmi 3 modèles (`IF`, `LOF`, `Autoencoder`) | `>= 0.85` | **`0.8732`** (`PR-AUC = 1.0000`, `1.39 ms`, 3 entreprises / `4 320` points) | **DÉPASSÉ** |
| **ML Prévision FinOps J+30** | Erreur `MAPE` backtesting 14 jours par entreprise | `<= 15.0 %` | **`4.46 %`** (`societe-ee: 4.62 %`, `telecom-a: 4.53 %`, `restaurant-b: 4.22 %`) | **DÉPASSÉ** |
| **ML Tiering S3 (RFM)** | Économie mensuelle simulée vs 100 % HOT & `ROC-AUC` | `>= 25.0 %` / `>= 0.80` | **`26.07 %`** global (**`32.67 %`** Resto B) / **`ROC-AUC = 0.8764`** | **DÉPASSÉ** |
| **DL Quantification INT8** | Réduction empreinte poids & fidélité cosinus logits CPU | `>= 40 %` / `>= 0.99` | **`-74.74 %`** poids (`fidélité 0.99988`, perte `< 0.012 %`) | **DÉPASSÉ** |
| **Résilience Bus (Chaos S3)** | Perte de messages sur panne worker DL (`replicas=0`) | `0.0 %` | **`0.0 %`** (`5/5` préservés en `clia.dlq` puis rejoués) | **CONFORME** |
| **Coût Financier Total** | Dépense Cloud / Licences / Jira sur 3 semaines | `0.00 €` | **`0.00 €`** | **CONFORME** |

---

## 2. Audit de Sécurité Zero-Trust (NIST SP 800-207) & Supply Chain DevSecOps

### 2.1 Vérification de l'Isolation Multi-Locataires en 4 Couches

| Couche | Contrôle Implémenté | Artefact Audité | Vérification Automatisée |
|---|---|---|---|
| **1. Réseau (L3/L4)** | `NetworkPolicy` Default-Deny inter-tenants autorisant uniquement Traefik, DNS, `platform-data` et `platform-core` | [modules/tenant/main.tf](../infra/opentofu/modules/tenant/main.tf) | `test_opentofu_tenant_module_contains_isolation_primitives` + **S1 PASS** |
| **2. Compute & Admission** | `ResourceQuota`, `LimitRange`, `ServiceAccount` (`automount=false`) et 3 `ClusterPolicy` **Kyverno** en mode `Enforce` (`non-root`, `limits`, labels FinOps, interdiction `:latest`) | [infra/kyverno/](../infra/kyverno/) | `test_kyverno_policies_are_valid_and_enforced` + **S1 PASS** |
| **3. Identité (IAM/JWT)** | Extraction serveur exclusive de `tenant_id` et `cost_center` depuis les claims signés Keycloak ; rejet HTTP `403` sur tentative d'accès cross-tenant | [services/api-gateway/app/auth.py](../services/api-gateway/app/auth.py) | `test_jwt_tenant_extraction_and_cross_tenant_block` + tests E2E HTTP |
| **4. Stockage Objet & SQL** | Buckets S3 MinIO cloisonnés (`hot`, `cold`, `quarantine`), politiques IAM *least-privilege*, `existingSecret` (0 mot de passe dans Git), **PostgreSQL 16 `ENABLE` + `FORCE ROW LEVEL SECURITY`** sur les 4 tables métier | [01_schema_rls.sql](../infra/data/postgres/01_schema_rls.sql), [init-buckets.sh](../infra/data/minio/init-buckets.sh) | `test_postgres_rls_enabled_and_forced_on_all_tenant_tables` |

### 2.2 Durcissement Supply Chain & DevSecOps CI/CD

L'audit du pipeline [.github/workflows/ci.yml](../.github/workflows/ci.yml) relève deux mesures de durcissement majeures validées en conditions réelles :

1. **Mitigation Supply Chain GitHub Actions (Post-Incident Trivy mars 2026) :** l'action de scan sécurité est épinglée sur le **SHA de commit immuable** `aquasecurity/trivy-action@a9c7b0f06e461e9d4b4d1711f154ee024b8d7ab8` (`v0.36.0`) au lieu d'un tag flottant mutable, éliminant le risque de détournement de tag.
2. **Durcissement des Images Conteneurs :** la migration vers une image multi-stage **`python:3.13-alpine`** patchée (`apk upgrade --no-cache`), purgée de `pip`/`setuptools`/`wheel` en runtime, exécutée en `USER 10001:10001` avec `HEALTHCHECK` ramène le nombre de vulnérabilités `CRITICAL` et `HIGH` détectées par Trivy à **`0`**.

---

## 3. Audit de Conformité RGPD (UE 2016/679) & Loi Marocaine n° 09-08 (CNDP)

| Exigence Réglementaire | Implémentation Technique CLIA | Preuve de Conformité |
|---|---|---|
| **Minimisation & Détection PII** *(Loi 09-08 Art. 3 / RGPD Art. 5)* | Détection automatique avant validation stockage : **CIN marocaine** (`[A-Z]{1,2}\d{5,6}`), **IBAN marocain ISO 13616** (`MA` + 26 chiffres = 28 car.) et RIB 24 chiffres, téléphone `+212`, email, carte bancaire validée par **algorithme de Luhn**. | [dlp_multimodal.py](../services/dl-multimodal/dlp_multimodal.py) + **Scénario Chaos S2 (`PASS`)** |
| **Confinement des Données Critiques** *(RGPD Art. 32)* | Tout document `C3` contenant une PII critique est déplacé atomiquement vers `tenant-<id>-quarantine` (`quarantined=True`). | **S2** (`target_bucket: tenant-finance-quarantine`) |
| **Anonymisation Sortante** | Fonction `redact_pii()` remplaçant les spans sensibles par `[REDACTED_<TYPE>]` avant tout traitement ou stockage aval. | `test_dlp_multimodal_rgpd_09_08_pii_and_quarantine` |
| **Souveraineté & Supervision Humaine DL (HITL)** *(AI Act / Loi 09-08)* | Inférence Deep Learning 100 % locale sur CPU (**ONNX INT8**) et routage d'incertitude DL ($p_{\max} < 0.80$ ou $H_{\text{norm}} > 0.45$) vers la file RabbitMQ `dl.hitl.review` pour revue humaine. | CloudEvent JSON Schema [dl-hitl-review.schema.json](../contracts/cloudevents/dl-hitl-review.schema.json) + **S2 PASS** |
| **Traçabilité & Auditabilité** | Journalisation immuable dans PostgreSQL 16 (`documents`, `hitl_reviews`, `s3_access_events`, `finops_forecasts`) sous politique `FORCE ROW LEVEL SECURITY`. | [01_schema_rls.sql](../infra/data/postgres/01_schema_rls.sql) |

---

## 4. Benchmarks Empiriques : ML FinOps, Deep Learning ONNX INT8 & Data Drift

Tous les résultats ci-dessous sont reproductibles en une commande via `make ai-benchmarks`.

### 4.1 Benchmark 3 Modèles ML Anti-*Noisy Neighbor* (`CLIA-22`)

Jeu de données : `4 320` observations horaires multi-entreprises (`60 j × 24 h × 3 sociétés` : `societe-ee`, `telecom-a`, `restaurant-b`), entraînement non supervisé sur `2 735` heures normales, évaluation chronologique sur `1 512` heures incluant `31` anomalies injectées (`NOISY_NEIGHBOR_CPU`, `NOISY_NEIGHBOR_S3`, `RAM_LEAK`).

| Modèle Évalué | Precision | Recall | F1-Score | PR-AUC | Taux Faux Positifs (FPR) | Décision |
|---|---:|---:|---:|---:|---:|---|
| `isolation_forest` (`n=200`) | `0.4082` | `0.6452` | `0.5000` | `0.6095` | `1.96 %` | Écarté |
| `lof` (`novelty=True`, `k=25`) | `0.5439` | `1.0000` | `0.7045` | `1.0000` | `1.76 %` | Challenger |
| **`autoencoder_onnx`** (`6→4→2→4→6`, P99.5) | **`0.7750`** | **`1.0000`** | **`0.8732`** | **`1.0000`** | **`0.61 %`** | **PROMU** |

**Analyse technique :** l'autoencodeur capture simultanément les corrélations non linéaires entre throttling CPU, working set RAM et burst d'opérations S3, offrant un **F1-Score de `0.8732`** (`+16.9` points devant LOF, `PR-AUC = 1.0`) en `1.39 ms`.

### 4.2 Prévision FinOps J+30 & Right-Sizing Kubernetes Live (`CLIA-23`)

| Entreprise | Backtest MAPE (14 j) | Budget Mensuel Virtuel | Prévision J+30 (IC 90 %) | Risque Dépassement | Gaspillage Idle (30 j) | Right-Sizing Recommandé (`P95 × 1.20`) | Économie Mensuelle |
|---|---:|---:|---:|---|---:|---|---:|
| **`societe-ee`** | **`4.62 %`** | `16.00 \$` | **`15.43 \$`** `[15.05 ; 16.11]` | NON | `8.58 \$` | CPU `500m → 375m` / RAM `512Mi → 398Mi` | **`3.18 \$/mois`** |
| **`telecom-a`** | **`4.53 %`** | `22.00 \$` | **`24.82 \$`** `[23.49 ; 26.92]` | **OUI** | `13.11 \$` | CPU `750m → 524m` / RAM `768Mi → 506Mi` | **`5.92 \$/mois`** |
| **`restaurant-b`** | **`4.22 %`** | `14.00 \$` | **`15.38 \$`** `[14.86 ; 17.12]` | **OUI** | `8.56 \$` | CPU `500m → 338m` / RAM `512Mi → 372Mi` | **`4.10 \$/mois`** |
| **Moyenne / Total** | **`4.46 %`** | `52.00 \$` | **`55.63 \$`** | Alerte *Burn-Rate* | `30.25 \$` | Application live OpenTofu (`apply-rightsizing`) | **`13.20 \$/mois`** |

### 4.3 Gestion Intelligente des Classes de Stockage Objet S3 (`CLIA-24`)

Classifieur `HistGradientBoostingClassifier` entraîné sur `600` objets S3 (`8.52 Go` cumulés sur les 3 sociétés, split stratifié 75/25) avec critère économique de rentabilité de transition et application ILM live (`apply-s3-tiering`) :

| Métrique / Classe ILM | Valeur Mesurée |
|---|---:|
| **ROC-AUC / Brier Score** | **`0.8764`** / **`0.1433`** |
| **Classe HOT (`storage_tier=hot`, `0.0230 \$/Go-mois`)** | `454` objets (`4.8071 Go`) |
| **Classe WARM (`storage_tier=warm`, `0.0125 \$/Go-mois`)** | `44` objets (`1.6133 Go`) |
| **Classe COLD (`storage_tier=cold`, `0.0040 \$/Go-mois`)** | `102` objets (`2.1006 Go`) |
| **Coût 100 % HOT vs Coût Optimisé ML-ILM** | `0.19598 \$` → `0.14489 \$` (**`-26.07 %`** global : Resto B `-32.67 %`, E&E `-23.91 %`, Télécom A `-21.76 %`) |

### 4.4 Benchmark Deep Learning FP32 vs ONNX INT8 (`CLIA-20`)

| Indicateur (Batch 64 documents sur CPU) | FP32 (Baseline) | INT8 Symétrique par Canal | Gain Mesuré |
|---|---:|---:|---:|
| **Empreinte Mémoire des Poids** | `1 552.00 Ko` | **`392.02 Ko`** | **`-74.74 %`** |
| **Fidélité Cosinus des Logits** | `1.00000` | **`0.99988`** | Perte `< 0.012 %` |

### 4.5 Surveillance du Data Drift Statistique (`CLIA-27` — KS + PSI)

Comparaison fenêtre de référence (J1–J30, `2 160` lignes) vs fenêtre courante (J31–J60, `2 160` lignes) :

| Feature Surveillée | Moyenne Réf | Moyenne Courante | Statistique KS (`p-value`) | PSI | Sévérité |
|---|---:|---:|---:|---:|---|
| `cpu_used_cores` | `0.19323` | `0.18962` | `0.0227` (`0.6348`) | `0.0049` | `STABLE` |
| `ram_used_gib` | `0.24204` | `0.24051` | `0.0194` (`0.8089`) | `0.0020` | `STABLE` |
| `cpu_throttling_ratio` | `0.01876` | `0.01881` | `0.0269` (`0.4175`) | `0.0101` | `STABLE` |
| `s3_put_ops` | `10.28657` | `8.10417` | `0.0255` (`0.4857`) | `0.0125` | `STABLE` |
| `ai_inferences` | `8.55509` | `7.44954` | `0.0185` (`0.8528`) | `0.0084` | `STABLE` |
| `hourly_cost_usd` | `0.02602` | `0.02591` | `0.0843` (`0.0000`) | `0.1076` | `MODERATE` *(croissance organique S3)* |

Le détecteur déclenche également `dataset_drift_detected = True` lors du test automatisé d'injection de dérive sévère (`+90 %` CPU/coût) et génère le rapport HTML autonome via `python observability/evidently/drift_report.py`.

### 4.6 Preuves d'Exécution Réelles sur Cluster Kubernetes `k3d` (`clia-minisaas`)

| Contrôle Exécuté en Direct dans `k3d` | Commande / Endpoint Vérifié | Résultat Constaté |
|---|---|---|
| **Multi-Tenancy applicatif (`finance` + `tech`)** | `http://tenant-finance.localtest.me/` & `http://tenant-tech.localtest.me/` | **`200 OK`** — 2 instances `FileBrowser 2.32.0` isolées (`readOnlyRootFilesystem: true`, `64Mi` req) |
| **Isolation Réseau L3/L4 (`NetworkPolicy`)** | Sonde conforme dans `tenant-finance` vers `tenant-finance` vs `tenant-tech` | Intra-tenant : `{"status":"OK"}` (**ALLOWED**) ; Cross-tenant : `Connection refused` (**BLOCKED**) |
| **Policy-as-Code Admission (`Kyverno Enforce`)** | `kubectl run rogue-pod -n tenant-finance --image=nginx:latest --dry-run=server` | **Refusé en direct** par `validate.kyverno.svc-fail` sur les 3 `ClusterPolicy` |
| **Isolation SQL (`PostgreSQL 16 FORCE RLS`)** | Insertion `finance` puis `SELECT count(*)` sous `finance` puis `tech` | `AS_FINANCE_VISIBLE_ROWS = 1` / **`AS_TECH_CROSS_TENANT_ROWS = 0`** |
| **Bus Événementiel (`RabbitMQ 4.0.5`)** | `rabbitmqctl list_queues` dans `platform-data/rabbitmq-0` | 4 files actives : `dl.ingest`, `dl.hitl.review`, `finops.anomalies`, `clia.dlq` |
| **Observabilité & API Live** | `http://grafana.localtest.me/d/clia-finops-s3` & `http://api.localtest.me/docs` | Dashboard `CLIA 01` alimenté en live & Swagger OAS 3.1 `200 OK` |

---

## 5. Preuves Empiriques des 4 Scénarios de Chaos Engineering (`CLIA-28/29`)

Exécution reproductible via `make demo-chaos` ([run_all_scenarios.py](../tests/chaos/run_all_scenarios.py)) :

| Scénario | Ticket Jira | Preuves Vérifiées | Verdict |
|---|---|---|---|
| **S1 — Onboarding & Zero-Trust** | `CLIA-28` | `extra_tenants` prêt, `NetworkPolicy` Default-Deny, `ResourceQuota`, `3` policies Kyverno `Enforce` | **PASS** |
| **S2 — DL Multimodal, DLP & HITL DL** | `CLIA-29` | Facture **Société E&E** → `STORE_CLASSIFIED` ; scan PII **Télécom A** (`CIN_MAROC`, `PHONE_MA`, `RIB_IBAN`) → `tenant-telecom-a-quarantine` ; ticket ambigu **Restaurant B** → CloudEvent `dl.hitl.review` valide | **PASS** |
| **S3 — Panne Worker DL & DLQ RabbitMQ** | `CLIA-29` | `5/5` messages préservés dans `clia.dlq` (quorum) puis rejoués à la reprise (**`0.0 %` perte**) | **PASS** |
| **S4 — *Noisy Neighbor* & Pipeline ML FinOps** | `CLIA-28` / `CLIA-22..24` | `autoencoder_onnx` (`F1 >= 0.85`) → CloudEvent `finops.anomaly` valide → prévision J+30 (`MAPE <= 15 %`) + diff OpenTofu → Tiering S3 ML (`ROC-AUC >= 0.80`, gain `>= 25 %`) | **PASS** |

---

## 6. Bilan de Gouvernance Agile Scrum (Jira Cloud `CLIA` & GitHub)

```mermaid
flowchart LR
    A["Jira Cloud Free CLIA (5 Epics / 22 Stories-Tasks / 90 SP)"] --> B["Branches feat/CLIA-XX & Smart Commits"]
    B --> C["GitHub Actions CI (Ruff + 27 Tests + OpenTofu + Trivy v0.36.0 + Docker Live Smoke)"]
    C --> D["GitHub for Atlassian (Sync auto Branches, Commits, PRs & Builds dans Jira)"]
    D --> E["Audit IGOV, k3d Live & Demo 0 EUR"]
```

- **Projet Scrum Company-managed :** [abdelilah-zaitouni.atlassian.net (`CLIA`)](https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1) — **5 Epics**, **22 Stories/Tasks** (`90 SP` Fibonacci répartis sur 3 Sprints).
- **Intégration DevOps Bidirectionnelle Active :** **GitHub for Atlassian** connecté à `zaitouniabdel-ui/cloud-ia-minisaas` ; CI verte (tests unitaires/contrats/E2E HTTP Section 5.4, OpenTofu, Trivy et smoke test HTTP live du conteneur Docker) + environnement **GitHub Codespaces** 1-clic (`.devcontainer/`).

---

## 7. Limites Identifiées et Feuille de Route V2 (Post-Soutenance)

| Limite Constatée en V1 (3 Semaines / 0 €) | Remédiation Prévue en V2 (Production) |
|---|---|
| Déploiement local mono-poste `k3d` (absence de haute disponibilité multi-AZ) | Migration sans modification applicative vers **Oracle Cloud OKE Always Free** ou cluster Kubernetes multi-zones via les mêmes modules OpenTofu/Helm. |
| Réplication **Cloudflare R2 Free** limitée à la classe *Standard* (`10 Go/mois`) | Activation d'une réplication hybride asynchrone *Disaster Recovery* vers R2 pour les buckets chauds et conservation de l'ILM Cold sur stockage objet dédié. |
| Jeux de données synthétiques pour les benchmarks ML/DL | Connexion directe des workers ML/DL en continu aux métriques Prometheus réelles et exportation vers **MLflow Model Registry** distant avec ré-entraînement automatique sur alerte Data Drift (`PSI > 0.25`). |
