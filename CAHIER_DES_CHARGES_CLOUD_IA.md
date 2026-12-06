# Cahier des Charges Technique et Fonctionnel — Plateforme Mini-SaaS Collaborative Multi-Locataires Augmentée par l'IA (ML, DL & Agentic) et Gouvernance FinOps Prédictive

> **Intitulé officiel :** Migration et Déploiement Cloud-Native d'une Plateforme Collaborative Multi-Locataires (Mini-SaaS) augmentée par l'IA (Machine Learning, Deep Learning et IA Agentique), avec Stockage Objet Sécurisé et Gouvernance FinOps Prédictive.

---

## 1. Fiche Signalétique, Contexte et Positionnement Stratégique

### 1.1 Métadonnées du Projet

| Attribut | Spécification |
|---|---|
| **Code Projet / Clé Jira** | `CLIA` (Cloud-Native Intelligent Platform & FinOps) |
| **Nature du Projet** | Migration Cloud-Native, Ingénierie Multi-Tenant, IA Tri-Modale (DL / ML / Agentic) & FinOps |
| **Équipe Projet** | 4 ingénieurs-étudiants (`M1`, `M2`, `M3`, `M4`) |
| **Durée & Cadence Agile** | **3 semaines** (21 jours calendaires / 3 Sprints Scrum de 7 jours) |
| **Contrainte Budgétaire** | **0 € / 0 MAD** — 100 % Open-Source, Auto-hébergé Local-First & Free Tiers vérifiés (aucune carte bancaire requise pour l'exécution locale) |
| **Référentiels & Conformité** | CNCF Cloud-Native, FinOps Foundation (FOCUS), NIST SP 800-207 (Zero-Trust), RGPD (UE 2016/679), Loi marocaine n° 09-08 (CNDP), OWASP Top 10 for LLM & Agentic Apps |
| **Date de Spécification** | Décembre 2026 — Version `2.0-RELEASE` |

### 1.2 Contexte et Problématique

Les organisations qui migrent une application collaborative interne (gestion documentaire, partage de fichiers, espaces d'équipes) vers le Cloud se limitent souvent à une approche *Lift-and-Shift* (**Rehost**). Cette approche transpose les limites du système hérité vers le Cloud : couplage fort au stockage POSIX local, absence d'isolation stricte entre départements ou clients (*tenants*), vulnérabilité à l'effet *Noisy Neighbor*, sous-exploitation sémantique des volumes documentaires accumulés et dérive incontrôlée des dépenses d'infrastructure.

Ce projet propose une transformation architecturale complète (**Replatform + Refactor Cloud-Native**) convertissant une application collaborative monolithique en une **plateforme Mini-SaaS multi-locataires intelligente**. L'intelligence artificielle y opère sur trois axes complémentaires et couplés en boucle fermée :

1. **Deep Learning (DL) — Valorisation et Sécurisation des Contenus :** extraction multimodale (PDF natifs, DOCX, documents scannés et images via OCR et encodeurs vision-texte), classification de sensibilité, détection PII (*Personally Identifiable Information*) quantifiée **ONNX INT8**, remédiation S3 active avec routage *Human-in-the-Loop* (HITL), recherche sémantique **RAG hybride** isolée par locataire et synthèse documentaire avec citations vérifiables.
2. **IA Agentique (Agentic AI) — Orchestration Autonome Gouvernée :** agents spécialisés orchestrés par graphe d'états déterministe (**LangGraph** + protocole **MCP**) capables de répondre à des requêtes collaboratives complexes (recherche multi-documents, synthèse comparative) et de piloter des actions opérationnelles **AIOps/FinOps** (génération de correctifs OpenTofu de *Right-Sizing*, politiques de tiering S3, ouverture de tickets Jira) sous garde-fous RBAC et validation humaine.
3. **Machine Learning (ML) — Gouvernance FinOps Prédictive et Résilience :** attribution fine des coûts virtuels par locataire (modèle aligné **FinOps FOCUS**), benchmark d'algorithmes de détection d'anomalies et d'effets *Noisy Neighbor*, prévision budgétaire à **J+30**, recommandation de *Right-Sizing* Kubernetes et **gestion prédictive des classes de stockage objet** (Hot / Warm / Cold).

### 1.3 Objectifs Mesurables (KPI & SLO Cibles)

| Domaine | Indicateur (KPI / SLO) | Cible Minimale | Méthode de Mesure |
|---|---|---|---|
| **Provisioning Cloud** | Temps d'onboarding déclaratif d'un nouveau tenant (`tenant-audit`) | `< 120 s` | Chronométrage `tofu apply` + readiness probes Kubernetes |
| **Isolation Sécurité** | Fuites réseau inter-tenants & fuites RAG cross-tenant | `0` (100 % bloqué) | Tests de pénétration `NetworkPolicy` + tests d'intégration Qdrant |
| **Résilience Bus** | Perte de messages lors d'une panne simulée du worker IA | `0 %` | Chaos test (`replicas=0`) + inspection file RabbitMQ & DLQ |
| **Performance DL (ONNX)** | Gain de latence P95 et empreinte RAM (`INT8` vs `FP32` sur CPU) | `>= 1.8x` vitesse, `-40 %` RAM | Benchmark automatisé loggé dans **MLflow** |
| **Qualité DLP / PII** | F1-Score sur corpus de test (RGPD / Loi 09-08 : CIN, IBAN, emails) | `>= 0.85` | Évaluation sur jeu de validation synthétique annoté |
| **Qualité RAG & Synthèse** | `Recall@5` hybride + taux de réponses sourcées sans hallucination | `>= 0.85` / `>= 90 %` | Jeu de 30 questions multi-tenants évaluées (fidélité + citations) |
| **Gouvernance Agentique** | Actions destructives exécutées sans approbation HITL | `0` | Audit logs PostgreSQL (`agent_executions`) + tests d'injection |
| **ML Anti-Noisy Neighbor** | Meilleur F1-Score parmi 3 modèles (IF / LOF / Autoencoder) | `>= 0.88` | Injection contrôlée de pics CPU/RAM/S3 (stress-ng + warp/locust) |
| **ML FinOps & Tiering S3** | Erreur `MAPE` prévision J+30 & économie simulée via ILM ML | `MAPE <= 15 %` / `>= 25 %` gain | Backtesting séries temporelles + simulation barème S3 Hot/Cold |
| **Budget Réel** | Dépense monétaire totale sur les 3 semaines | `0.00 €` | 100 % pile OSS locale reproductible + Free Tiers vérifiés |

### 1.4 Périmètre du Projet (In-Scope / Out-of-Scope)

| Inclus dans le Périmètre (In-Scope — 3 Semaines) | Exclu du Périmètre (Out-of-Scope — Trajectoire V2) |
|---|---|
| Cluster Kubernetes local `k3d` multi-nœuds + portabilité manifests OpenTofu/Helm vers Cloud public | Déploiement multi-régions actif-actif haute disponibilité en production payante |
| 2 tenants initiaux (`tenant-finance`, `tenant-tech`) + onboarding live du 3e (`tenant-audit`) | Portail commercial de facturation Stripe ou paiement en ligne réel |
| Stockage objet S3 isolé MinIO (buckets Hot/Cold/Quarantine + ILM) + réplication hybride Cloudflare R2 Free | Chiffrement matériel HSM dédié (remplacé par SSE-S3 / KES local) |
| Extraction multimodale (PDF, DOCX, images OCR + CLIP), DLP PII ONNX INT8, RAG hybride Qdrant, synthèse | Entraînement *from scratch* de modèles de fondation LLM (inférence quantifiée uniquement) |
| 3 agents LangGraph gouvernés (Knowledge RAG, Compliance HITL, FinOps SRE) avec outils MCP | Exécution totalement autonome en écriture sans validation humaine sur la production |
| ML FinOps (3 modèles anomalies, prévision J+30, tiering S3 RFM, Right-Sizing), Grafana & Evidently AI | Remplacement de l'ordonnanceur natif Kubernetes par un contrôleur Go custom |

---

## 2. Stack Technologique 100 % Gratuite et Arbitrages Architecturaux (ADR)

### 2.1 Principe « Local-First Reproducible, Cloud-Portable »

Pour éliminer tout risque de blocage lié à une carte bancaire, à l'expiration de crédits étudiants ou à un dépassement de quota Cloud durant la soutenance, l'architecture repose sur un **jumeau Cloud-Native local complet** exécuté via `k3d` (Kubernetes `k3s` conteneurisé dans Docker). Tous les composants utilisent strictement les **API standards Cloud-Native** (Kubernetes, S3, OIDC, AMQP, Prometheus, OpenTelemetry, MCP) : la migration vers un fournisseur Cloud gratuit (Oracle Cloud Always Free, Cloudflare R2 Free Tier, Qdrant Cloud Free Tier) s'effectue uniquement en changeant les variables d'environnement OpenTofu, sans modifier le code applicatif.

### 2.2 Inventaire Complet de la Stack Zéro Coût

| Couche | Technologie Retenue | Licence / Modèle | Rôle dans la Plateforme | Alternative Cloud Free Portable |
|---|---|---|---|---|
| **Orchestration CaaS** | `k3d` (`k3s` CNCF) | Apache-2.0 | Cluster Kubernetes multi-nœuds léger (1 server + 2 agents) | Oracle Cloud OKE Always Free (ARM 4 OCPU / 24 Go) |
| **Ingress & Routage** | `Traefik v3` | MIT | Routage multi-tenant par hôte (`*.localtest.me`), TLS, rate-limiting | Cloudflare Tunnel (Zero Trust Free) |
| **IaC & Packaging** | `OpenTofu` + `Helm` | MPL-2.0 / Apache-2.0 | Provisioning déclaratif reproductible des tenants et services | Identique (providers Kubernetes, Helm, MinIO, Cloudflare) |
| **Policy-as-Code** | `Kyverno` | Apache-2.0 | Garde-fous admission Zero-Trust & tags FinOps obligatoires | Identique sur tout cluster Kubernetes |
| **IAM & SSO** | `Keycloak` (OIDC) | Apache-2.0 | Authentification SSO, RBAC, injection claims `tenant_id` / `cost_center` | Auth0 Free Tier (jusqu'à 25 000 MAU) |
| **App Collaborative** | `FileBrowser` / `Nextcloud Lite` | Apache-2.0 / AGPL-3.0 | Espace collaboratif multi-tenant connecté en SSO + stockage S3 | Déploiement identique sur cluster Cloud |
| **Stockage Objet S3** | `MinIO` (S3 + ILM + Events) | AGPL-3.0 | Buckets isolés, notifications upload, quarantaine, tiering Hot/Cold | **Cloudflare R2 Free Tier** (0 \$ egress) |
| **Bus Événementiel** | `RabbitMQ` (AMQP + DLQ) | MPL-2.0 | Découplage asynchrone, tolérance aux pannes, files HITL & DLQ | CloudAMQP Little Lemur (Free) |
| **Base Vectorielle** | `Qdrant OSS` | Apache-2.0 | Index hybride Dense + Sparse (BM25), partitionnement `is_tenant` | **Qdrant Cloud Free Forever** |
| **Base Métadonnées** | `PostgreSQL 16` (RLS) | PostgreSQL | Métadonnées documents, audits DLP/HITL, checkpoints LangGraph | Neon / Supabase Free Tier |
| **Deep Learning CPU** | `ONNX Runtime INT8`, `PyMuPDF`, `RapidOCR`, `OpenCLIP` | MIT / Apache-2.0 | Extraction multimodale, classification, NER PII, embeddings & reranking | Hugging Face Inference / Spaces CPU Free |
| **LLM & IA Agentique** | `LangGraph` + `MCP` + `Ollama` (`qwen2.5:3b` Q4_K_M) | MIT | Orchestration multi-agents, RAG/synthèse, tool calling local souverain | `Groq Free` / `Google AI Studio` (données C0/C1 anonymisées) |
| **Machine Learning** | `scikit-learn`, `LightGBM`, `Prophet`, `PyTorch` | BSD / MIT | Anti-Noisy Neighbor (IF/LOF/AE), prévision J+30, tiering S3 prédictif | Identique (containers Python batch/API) |
| **MLOps & Drift** | `MLflow` + `Evidently AI` | Apache-2.0 | Versioning modèles/métriques FP32 vs INT8, rapports Data Drift | DagsHub Free Tier |
| **Observabilité & FinOps** | `Prometheus`, `cAdvisor`, `kube-state-metrics`, `OpenCost`, `Grafana` | Apache-2.0 | Télémétrie par namespace, calcul coûts virtuels FOCUS, 3 dashboards | Grafana Cloud Free Tier |
| **CI/CD & Qualité** | `GitHub Actions` + `Trivy` + `Ruff` | Free Public Repo | Lint, scans vulnérabilités IaC/images, tests unitaires, build images | GitHub Actions Free (illimité dépôts publics / 2 000 min privés) |
| **Agilité & Projet** | `Jira Cloud Free` | Free Forever | Gestion Scrum 3 semaines, Backlog, Board, Timeline, GitHub sync | — |

### 2.3 Quotas Officiels Vérifiés des Offres Gratuites (Relevé Décembre 2026)

Les limites ci-dessous ont été vérifiées directement sur les pages officielles des fournisseurs afin de garantir la viabilité financière à **0 €** :

| Plateforme | Plan Gratuit | Quotas et Limites Vérifiés | Contraintes & Stratégie d'Usage dans le Projet |
|---|---|---|---|
| **Atlassian Jira Cloud** ([pricing](https://www.atlassian.com/software/jira/pricing)) | **Free** (*Free forever*) | Jusqu'à **10 utilisateurs**, **1 site**, **2 Go** de stockage fichiers, **150 étapes d'automatisation (automation steps) / mois**, **100 e-mails / jour**. Inclut : vues *Backlog*, *Board*, *Timeline*, *List*, *Calendar*, *Summary*, rapports/dashboards, champs & workflows personnalisés, apps/intégrations. | Équipe de 4 étudiants + 1 encadrant (`5/10` sièges). Pas de permissions granulaires natives ni de *Plans* cross-projets : compensés par RACI + protection des branches Git. Règles d'automatisation strictement rationnées pour rester sous `150 steps/mois`. |
| **Cloudflare R2** ([pricing](https://developers.cloudflare.com/r2/pricing/)) | **Free Tier** | **10 Go-mois / mois** (classe *Standard* uniquement), **1 million d'opérations Classe A / mois** (écriture/liste), **10 millions d'opérations Classe B / mois** (lecture), **0 \$ de frais d'egress** (bande passante sortante gratuite), `DeleteObject` / `DeleteBucket` / `AbortMultipartUpload` gratuits. | Utilisé en option hybride de réplication/DR S3 externe depuis MinIO. Le free tier couvrant uniquement la classe *Standard*, le tiering Hot/Warm/Cold est démontré nativement sur **MinIO ILM** local sans risque de facturation *Infrequent Access*. |
| **Qdrant Cloud** ([pricing](https://qdrant.tech/pricing/)) | **Free Forever** | **Single Node Cluster**, **0.5 vCPU**, **1 Go RAM**, **4 Go Disque**, chiffrement au repos et en transit, automatisable via Terraform/API, support communautaire (Discord, sans SLA). Option **OSS** self-hosted sans limite logicielle. | **Qdrant OSS** est déployé localement dans `k3d` (zéro latence, souveraineté RGPD/Loi 09-08) ; la configuration OpenTofu permet un basculement immédiat vers Qdrant Cloud Free pour un bac à sable distant. |

### 2.4 Architecture Decision Records (ADR)

| ID | Décision Architecturale | Alternatives Écartées | Justification Technique |
|---|---|---|---|
| **ADR-01** | **Cluster local `k3d` + OpenTofu/Helm** comme environnement principal | AWS EKS / GKE (facturation control plane ~73 \$/mois) ; Docker Compose seul | `k3d` offre de vraies primitives Kubernetes (`NetworkPolicy`, `ResourceQuota`, `Kyverno`, `kube-state-metrics`) à 0 € avec reproductibilité garantie hors-ligne lors de la soutenance. |
| **ADR-02** | **Isolation Multi-Tenant Hybride (Bridge-Silo)** | Silo complet (1 cluster/tenant : trop coûteux en RAM) ; Pool pur (risque fuite données) | Control plane mutualisé (Keycloak, MinIO, Qdrant, RabbitMQ, Prometheus), mais isolation stricte par tenant via `Namespace` K8s, `Bucket` S3, `Realm/Group` OIDC, `RLS` Postgres et partition `is_tenant` Qdrant. |
| **ADR-03** | **FileBrowser (ou Nextcloud profil allégé)** comme interface SaaS par tenant | Nextcloud full-stack avec Collabora/OnlyOffice par tenant (> 3 Go RAM/tenant) | Une instance `FileBrowser` connectée OIDC + S3 consomme `~64 MiB` RAM par tenant, permettant d'exécuter 3 tenants simultanés + IA + observabilité dans 16 Go RAM. |
| **ADR-04** | **Inférence DL CPU quantifiée ONNX INT8** + **Ollama `qwen2.5:3b` Q4_K_M** | Inférence PyTorch FP32 lourde ; dépendance exclusive à une API LLM propriétaire | ONNX INT8 divise la RAM par ~2.5 et accélère la latence CPU sans GPU ; Ollama local garantit que les documents classés `C2/C3` (PII) ne quittent jamais l'infrastructure souveraine. |
| **ADR-05** | **LangGraph déterministe avec Human-in-the-Loop (HITL)** | Boucles autonomes non bornées (AutoGPT) ; appels outils sans validation | Un graphe d'états typé limite la récursion, persiste l'état dans PostgreSQL et impose une porte de validation humaine avant toute modification de quota Kubernetes ou libération de quarantaine S3. |
| **ADR-06** | **Barème FinOps virtuel unifié (OpenCost + FOCUS)** | Suivi des métriques CPU/RAM brutes sans traduction économique | Convertir les métriques cAdvisor/MinIO en unités monétaires standardisées (vCPU-h, GiB-h, Go-mois par tier) rend les prévisions J+30 et les gains ILM directement exploitables par un décideur FinOps. |

### 2.5 Budget de Ressources Locales (Dimensionnement PC 16 Go RAM / 8 vCPU)

Pour garantir une exécution fluide sur un poste étudiant standard (16 Go RAM, dont 10–12 Go alloués à Docker/WSL2), les requêtes et limites mémoire Kubernetes sont budgétées strictement dès la conception :

| Composant / Namespace | Replicas | CPU Request / Limit | RAM Request / Limit | Remarque d'Optimisation |
|---|---|---|---|---|
| `k3s` + `Traefik` + `Kyverno` (`kube-system`, `kyverno`) | 1 chacun | `350m` / `1000m` | `550 Mi` / `1.1 Gi` | Kyverno en mode single-replica local |
| `Keycloak` + `PostgreSQL 16` (`platform-core`) | 1 chacun | `300m` / `1000m` | `650 Mi` / `1.2 Gi` | Keycloak démarré avec `-Xmx512m` |
| `MinIO S3` + `RabbitMQ` (`platform-data`) | 1 chacun | `300m` / `1000m` | `512 Mi` / `1.0 Gi` | MinIO single-node multi-buckets + ILM activé |
| `Qdrant OSS` (`ai-platform`) | 1 | `250m` / `1000m` | `384 Mi` / `1.0 Gi` | Quantification scalaire INT8 des vecteurs Qdrant |
| `Workers DL (Multimodal + DLP ONNX INT8 + RAG)` | 1–2 | `500m` / `2000m` | `900 Mi` / `1.8 Gi` | Modèles ONNX INT8 partagés en mémoire (lazy load) |
| `Ollama` (`qwen2.5:3b` Q4_K_M) + `LangGraph API` | 1 | `500m` / `3000m` | `2.4 Gi` / `3.2 Gi` | Déchargement automatique `OLLAMA_KEEP_ALIVE=5m` |
| `ML FinOps Service` + `MLflow` (`finops-ml`) | 1 chacun | `250m` / `1000m` | `450 Mi` / `900 Mi` | Jobs d'entraînement/prévision planifiés (CronJob) |
| `Prometheus` + `Grafana` + `OpenCost` (`monitoring`) | 1 chacun | `350m` / `1200m` | `650 Mi` / `1.3 Gi` | Rétention Prometheus réglée à `7d` en démo |
| `3 Tenants SaaS` (`tenant-finance`, `tech`, `audit`) | 1/tenant | `300m` / `900m` | `256 Mi` / `512 Mi` | `ResourceQuota` strict par namespace |
| **Total Cluster Cible** | — | **`3.1 vCPU` req** | **`~6.8 Gi` req / `~11.5 Gi` pic** | **Tient dans 12 Go Docker / 16 Go RAM hôte** |

---

## 3. Architecture Cloud-Native Multi-Locataires et Stratégie de Migration

### 3.1 Vue Architecturale Globale

```mermaid
flowchart TB
    subgraph Users["Acteurs & Clients"]
        U1["Utilisateur Tenant Finance"]
        U2["Utilisateur Tenant Tech"]
        U3["Operateur SecOps / FinOps"]
    end

    subgraph Edge["Plan Edge & Zero-Trust"]
        TR["Traefik Ingress TLS + Rate Limit"]
        KC["Keycloak OIDC SSO (JWT tenant_id + cost_center)"]
        KY["Kyverno Admission Controller (Policy-as-Code)"]
    end

    subgraph Tenants["Couche Mini-SaaS Multi-Locataires (Namespaces K8s Isoles)"]
        T1["ns: tenant-finance (App SaaS + NetworkPolicy + Quota)"]
        T2["ns: tenant-tech (App SaaS + NetworkPolicy + Quota)"]
        T3["ns: tenant-audit (Onboarding OpenTofu < 2 min)"]
    end

    subgraph DataBus["Couche Stockage Objet S3 & Bus Asynchrone"]
        MINIO["MinIO S3 (Buckets Hot / Warm / Cold / Quarantine + ILM)"]
        R2["Cloudflare R2 Free Tier (Replication Hybride 0 Egress)"]
        RMQ["RabbitMQ (Exchanges + Queues + HITL + DLQ)"]
        PG["PostgreSQL 16 (RLS Multi-Tenant + Checkpoints)"]
        QD["Qdrant Vector DB (Dense+Sparse + Partition is_tenant)"]
    end

    subgraph AI["Couche IA Tri-Modale (DL + Agentic + ML)"]
        DL["Pipeline DL ONNX INT8 (OCR/CLIP + DLP PII + Chunking)"]
        AG["Orchestrateur Agentique LangGraph + MCP (Ollama / LiteLLM)"]
        ML["Moteur ML FinOps (Anomalies IF/LOF/AE + Prevision J+30 + Tiering S3)"]
        MLF["MLflow + Evidently AI (Registry & Drift)"]
    end

    subgraph Obs["Couche Observabilite, FinOps & Agile"]
        PROM["Prometheus + cAdvisor + kube-state-metrics + OpenCost"]
        GRAF["Grafana (3 Dashboards: FinOps, DLP/RAG, SRE)"]
        JIRA["Jira Cloud Free (Scrum + Tickets FinOps/HITL)"]
    end

    U1 --> TR
    U2 --> TR
    U3 --> TR
    TR --> KC
    TR --> T1
    TR --> T2
    TR --> T3
    KY -.->|Validation déploiements| Tenants

    T1 --> MINIO
    T2 --> MINIO
    T3 --> MINIO
    MINIO -.->|Sync DR optionnel| R2
    MINIO -->|Bucket Notifications| RMQ

    RMQ --> DL
    DL -->|Tagging & Quarantaine| MINIO
    DL -->|Embeddings + BM25| QD
    DL -->|Audit & HITL| PG
    DL --> MLF

    TR --> AG
    AG -->|RAG Filtre tenant_id| QD
    AG -->|Synthese & Tools| MINIO
    AG -->|Checkpoints & Approvals| PG
    AG -->|Creation Tickets| JIRA

    Tenants -->|Metriques| PROM
    MINIO -->|Logs & Stats S3| PROM
    PROM --> ML
    PROM --> GRAF
    ML -->|Alertes & Recommandations| AG
    ML -->|Drift & Metriques| MLF
    ML --> GRAF
```

### 3.2 Stratégie de Migration Cloud-Native (Trajectoire en 4 Phases)

La migration d'une plateforme collaborative héritée (monolithe déployé sur une VM unique avec stockage sur disque local et comptes statiques) vers l'architecture cible suit une méthode structurée en 4 phases :

| Phase | Pattern Cloud | Transformations Techniques Concrètes | Critère de Sortie (Gate) |
|---|---|---|---|
| **Phase 1 — Audit & Découplage** | *Assess & 12-Factor* | Inventaire des flux documentaires, classification RGPD/Loi 09-08, externalisation de la configuration (ConfigMaps/Secrets) et des sessions utilisateurs. | Matrice des données et contrats JSON/Prometheus validés. |
| **Phase 2 — Replatforming Stockage & IAM** | *Replatform* | Remplacement du système de fichiers local par **MinIO S3** (API S3 standard, versioning, chiffrement SSE) ; migration de l'authentification vers **Keycloak OIDC**. | Upload/download S3 opérationnel avec SSO OIDC fonctionnel. |
| **Phase 3 — Refactoring Multi-Tenant Déclaratif** | *Refactor (IaC)* | Packaging de chaque tenant en module **OpenTofu + Helm** créant automatiquement Namespace, `ResourceQuota`, `LimitRange`, `NetworkPolicy`, Bucket S3 et rôles IAM, contrôlés par **Kyverno**. | Onboarding reproductible d'un tenant vierge en `< 120 s` et isolation réseau prouvée. |
| **Phase 4 — Augmentation IA & FinOps Closed-Loop** | *Cloud-Native AI* | Branchement non intrusif par événements (MinIO → RabbitMQ) du pipeline DL/RAG/DLP, activation des agents LangGraph et fermeture de boucle ML FinOps → Grafana/Jira. | Les 5 scénarios Chaos/Démo validés sans régression. |

### 3.3 Modèle d'Isolation Multi-Locataires (Defense-in-Depth sur 5 Couches)

1. **Isolation Réseau (L3/L4/L7) :** chaque namespace locataire démarre avec une politique `NetworkPolicy` **Default-Deny** en ingress et egress, n'autorisant explicitement que le trafic depuis `Traefik`, les résolutions DNS (`kube-dns`) et l'accès vers le point de terminaison S3/OIDC interne. Toute communication directe `tenant-finance` ↔ `tenant-tech` est rejetée au niveau du CNI.
2. **Isolation Compute (Anti-Noisy Neighbor) :** chaque locataire dispose d'un `ResourceQuota` (plafond agrégé CPU/RAM/Pods/PVC) et d'un `LimitRange` (bornes par conteneur) empêchant un pic applicatif de saturer le nœud Kubernetes.
3. **Isolation Identitaire (Zero-Trust OIDC) :** les jetons JWT émis par Keycloak contiennent les claims signés `tenant_id`, `cost_center` et `realm_access.roles`. Aucune requête vers les API IA ou FinOps n'accepte un `tenant_id` non vérifié provenant du corps HTTP : la valeur est extraite exclusivement de la signature JWT.
4. **Isolation Stockage Objet S3 :** chaque tenant dispose de préfixes/buckets cloisonnés (`tenant-<id>-hot`, `tenant-<id>-cold`, `tenant-<id>-quarantine`) protégés par des politiques IAM MinIO strictement scopées au préfixe du locataire. Le chiffrement au repos (SSE-S3) et le versioning sont activés par défaut.
5. **Isolation Données & Vecteurs (PostgreSQL RLS + Qdrant Partitioning) :**
   - Dans PostgreSQL, la politique **Row-Level Security (RLS)** filtre chaque requête selon `current_setting('app.current_tenant')`.
   - Dans Qdrant, le champ payload `tenant_id` est indexé avec l'option `is_tenant: true` (partitionnement physique/logique des segments HNSW) et injecté de force côté middleware API avant toute recherche vectorielle ou lexicale.

### 3.4 Infrastructure-as-Code et Policy-as-Code (Extraits Opérationnels)

#### Module OpenTofu d'Onboarding Multi-Tenant (`infra/opentofu/modules/tenant/main.tf`)

```hcl
variable "tenant_id"   { type = string }
variable "cost_center" { type = string }
variable "cpu_limit"   { type = string; default = "1" }
variable "ram_limit"   { type = string; default = "1Gi" }

locals {
  common_labels = {
    "finops.cloud/tenant"      = var.tenant_id
    "finops.cloud/cost-center" = var.cost_center
    "finops.cloud/managed-by"  = "opentofu"
  }
}

resource "kubernetes_namespace" "tenant" {
  metadata {
    name   = "tenant-${var.tenant_id}"
    labels = local.common_labels
  }
}

resource "kubernetes_resource_quota" "tenant_quota" {
  metadata {
    name      = "quota-${var.tenant_id}"
    namespace = kubernetes_namespace.tenant.metadata[0].name
  }
  spec {
    hard = {
      "requests.cpu"    = "500m"
      "requests.memory" = "512Mi"
      "limits.cpu"      = var.cpu_limit
      "limits.memory"   = var.ram_limit
      "pods"            = "6"
    }
  }
}

resource "kubernetes_network_policy" "default_deny_cross_tenant" {
  metadata {
    name      = "deny-cross-tenant"
    namespace = kubernetes_namespace.tenant.metadata[0].name
  }
  spec {
    pod_selector {}
    policy_types = ["Ingress", "Egress"]
    ingress {
      from {
        namespace_selector {
          match_labels = { "kubernetes.io/metadata.name" = "kube-system" }
        }
      }
    }
    egress {
      to {
        namespace_selector {
          match_labels = { "kubernetes.io/metadata.name" = "platform-data" }
        }
      }
      to {
        namespace_selector {
          match_labels = { "kubernetes.io/metadata.name" = "platform-core" }
        }
      }
    }
  }
}
```

#### Politique Kyverno Zero-Trust & Tags FinOps Obligatoires (`infra/kyverno/enforce-finops-security.yaml`)

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: enforce-finops-labels-and-nonroot
spec:
  validationFailureAction: Enforce
  background: true
  rules:
    - name: require-finops-labels
      match:
        any:
          - resources:
              kinds: ["Pod"]
              namespaces: ["tenant-*", "ai-platform", "finops-ml"]
      validate:
        message: "Labels finops.cloud/tenant et finops.cloud/cost-center obligatoires."
        pattern:
          metadata:
            labels:
              finops.cloud/tenant: "?*"
              finops.cloud/cost-center: "?*"
    - name: require-limits-and-nonroot
      match:
        any:
          - resources:
              kinds: ["Pod"]
              namespaces: ["tenant-*"]
      validate:
        message: "Execution non-root et limits CPU/RAM obligatoires."
        pattern:
          spec:
            securityContext:
              runAsNonRoot: true
            containers:
              - resources:
                  limits:
                    cpu: "?*"
                    memory: "?*"
```

---

## 4. Architecture IA Tri-Modale : Deep Learning, IA Agentique et Machine Learning FinOps

### 4.1 Pilier Deep Learning : Valorisation Multimodale, DLP ONNX INT8 et RAG Hybride

#### Flux Événementiel d'Ingestion, Classification, DLP et Indexation RAG

```mermaid
sequenceDiagram
    autonumber
    participant User as Utilisateur (Tenant)
    participant MinIO as MinIO S3 (Bucket Hot)
    participant RMQ as RabbitMQ (Exchange doc.events)
    participant Worker as Worker DL (OCR + CLIP + ONNX INT8)
    participant Qdrant as Qdrant (Index Hybride)
    participant HITL as Queue HITL & Postgres

    User->>MinIO: PUT objet (PDF, DOCX ou Image)
    MinIO->>RMQ: Notification s3:ObjectCreated:Put (CloudEvent)
    RMQ->>Worker: Consommation asynchrone (prefetch=2)
    Worker->>MinIO: Lecture flux binaire (zero-disk temp)
    Worker->>Worker: Extraction multimodale (PyMuPDF / RapidOCR / OpenCLIP)
    Worker->>Worker: Classification domaine/sensibilite + NER PII (ONNX INT8)

    alt Confiance max p < 0.80 (Incertitude)
        Worker->>MinIO: Tagging status=pending_hitl
        Worker->>HITL: Publication sur dl.hitl.review + log PostgreSQL
    else PII Critique detecte (C3 non autorise)
        Worker->>MinIO: Deplacement atomique vers tenant-quarantine + tags DLP
        Worker->>HITL: Journalisation incident RGPD / Loi 09-08
    else Document conforme (C0 / C1 / C2 autorise)
        Worker->>MinIO: Tagging S3 (domain, sensitivity, storage_tier=hot)
        Worker->>Worker: Chunking semantique + Embeddings Dense & BM25
        Worker->>Qdrant: Upsert vecteurs avec payload tenant_id verrouille
    end
```

#### Spécification des 4 Modules Deep Learning

1. **Extraction et Classification Multimodale :**
   - **Pipeline Texte & Mise en Page :** `PyMuPDF` (`fitz`) et `python-docx` extraient texte, titres et tableaux en conservant le numéro de page et la hiérarchie de sections.
   - **Pipeline Vision & Documents Scannés :** les images (`PNG`, `JPG`) et pages PDF non sélectionnables passent par **RapidOCR (ONNX)** pour extraire le texte embarqué, couplé à **OpenCLIP ViT-B/32 (ONNX)** pour produire un vecteur multimodal permettant de classer visuellement le document (`Facture`, `Schéma d'architecture`, `Pièce d'identité`, `Capture dashboard`, `Contrat`) et d'activer la recherche sémantique texte-vers-image.
   - **Taxonomie Double Axe :** chaque artefact reçoit un label métier (`Finance`, `Technique`, `RH`, `Audit/Juridique`) et un niveau de confidentialité (`C0 Public`, `C1 Interne`, `C2 Confidentiel`, `C3 Critique`).

2. **DLP Sémantique, Détection PII (RGPD / Loi 09-08) et Quantification ONNX INT8 :**
   - Un modèle Transformer NER léger (ex. `camembert-ner` ou `distilbert-base-multilingual-cased-ner` enrichi de validateurs déterministes pour les identifiants marocains et européens : CIN marocaine, RIB/IBAN 24 chiffres, email, téléphone, carte bancaire par algorithme de Luhn) est exporté en **ONNX** puis quantifié en **INT8 dynamique** via `optimum.onnxruntime`.
   - **Évaluation MLOps dans MLflow :** chaque version de modèle enregistre systématiquement le benchmark **FP32 vs INT8 sur CPU** selon 4 métriques : F1-Score macro PII, latence P50/P95 par document, pic RSS mémoire (MiB) et **coût FinOps virtuel par 10 000 documents** (calculé à partir des vCPU-secondes consommées).
   - **Routage d'Incertitude (HITL) :** à partir de la distribution softmax de classification $P(y \mid x)$, on calcule la confiance maximale $p_{\max} = \max_c P(y=c \mid x)$ et l'entropie normalisée :
     $$H_{\text{norm}}(x) = -\frac{1}{\ln K} \sum_{c=1}^{K} P(y=c \mid x)\,\ln P(y=c \mid x)$$
     Tout document vérifiant $p_{\max} < 0.80$ ou $H_{\text{norm}}(x) > 0.45$ est acheminé vers la file `dl.hitl.review` pour arbitrage humain avant indexation RAG ou quarantaine définitive.

3. **Recherche Sémantique RAG Hybride Isolée Multi-Tenant :**
   - **Chunking Hiérarchique :** découpage sémantique de `400 tokens` (overlap `60 tokens`) rattaché à un bloc parent (`1 200 tokens`) afin de combiner précision vectorielle et contexte suffisant pour la synthèse.
   - **Indexation Hybride Qdrant :** chaque chunk est représenté simultanément par un vecteur dense (`intfloat/multilingual-e5-small` en ONNX, 384 dimensions, quantifié scalaire INT8 dans Qdrant) et un vecteur creux lexical (`BM25 / FastEmbed sparse`).
   - **Fusion RRF + Reranking :** les classements dense et lexical sont fusionnés par **Reciprocal Rank Fusion** :
     $$\text{Score}_{\text{RRF}}(d) = \frac{1}{60 + r_{\text{dense}}(d)} + \frac{1}{60 + r_{\text{sparse}}(d)}$$
     Les 20 meilleurs candidats sont ensuite réordonnés par un *Cross-Encoder* léger ONNX (`ms-marco-MiniLM-L-6-v2`) pour retenir le **Top-5**.

```python
from qdrant_client import QdrantClient, models

def search_tenant_hybrid_rag(
    client: QdrantClient,
    tenant_id: str,
    dense_vec: list[float],
    sparse_indices: list[int],
    sparse_values: list[float],
    top_k: int = 5,
) -> list[dict]:
    """Recherche RAG hybride (Dense + Sparse RRF) strictement isolee par tenant_id."""
    tenant_filter = models.Filter(
        must=[
            models.FieldCondition(key="tenant_id", match=models.MatchValue(value=tenant_id)),
            models.FieldCondition(key="quarantined", match=models.MatchValue(value=False)),
        ]
    )

    result = client.query_points(
        collection_name="saas_documents",
        prefetch=[
            models.Prefetch(query=dense_vec, using="dense", filter=tenant_filter, limit=20),
            models.Prefetch(
                query=models.SparseVector(indices=sparse_indices, values=sparse_values),
                using="sparse",
                filter=tenant_filter,
                limit=20,
            ),
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=top_k,
        with_payload=True,
    )
    return [
        {
            "score": pt.score,
            "doc_id": pt.payload["doc_id"],
            "filename": pt.payload["filename"],
            "page": pt.payload.get("page", 1),
            "text": pt.payload["text"],
        }
        for pt in result.points
    ]
```

4. **Synthèse Documentaire Multi-Documents Citée :**
   - Pour les documents longs ou multi-sources, un pipeline **Map-Reduce structuré** résume d'abord chaque document sélectionné en points clés horodatés, puis génère une synthèse exécutive assortie de citations strictes `[filename#p.X]` et d'un score de fidélité automatisé (*Context Grounding Check* par similarité cosinus entre phrases générées et chunks sources).

---

### 4.2 Pilier IA Agentique : Orchestration Multi-Agents Gouvernée (LangGraph + MCP)

#### Graphe d'Orchestration Agentique et Garde-Fous

```mermaid
stateDiagram-v2
    [*] --> IngressGuard: Requete JWT (tenant_id + role)
    IngressGuard --> PromptShield: Verification RBAC & Quota tokens
    PromptShield --> Blocked: Injection detectee ou hors-role
    PromptShield --> Supervisor: Intention validee

    Supervisor --> KnowledgeAgent: Recherche RAG / Synthese / Multimodal
    Supervisor --> ComplianceAgent: Revue HITL / Audit DLP RGPD-09-08
    Supervisor --> FinOpsAgent: Diagnostic Anomalie / Prevision / Tiering S3

    KnowledgeAgent --> ToolMCP: search_tenant_qdrant / summarize_docs
    ComplianceAgent --> ToolMCP: inspect_hitl_queue / draft_audit
    FinOpsAgent --> ToolMCP: query_prometheus / get_ml_forecast / draft_tofu_patch

    ToolMCP --> PolicyGate: Evaluation risque action
    PolicyGate --> Synthesize: Action Read-Only (auto-executee)
    PolicyGate --> HumanApproval: Action Mutation (Quota K8s / ILM / Quarantaine)

    HumanApproval --> ExecuteAction: Approbation Operateur (API / Jira)
    HumanApproval --> RejectLog: Rejet Operateur (journalise)
    ExecuteAction --> Synthesize
    RejectLog --> Synthesize
    Synthesize --> [*]: Reponse citee + Trace PostgreSQL
    Blocked --> [*]
```

#### Architecture des 3 Agents Spécialisés et Catalogue d'Outils MCP

L'orchestrateur est implémenté avec **LangGraph** (graphe d'états cyclique borné à `recursion_limit = 6` et persisté dans PostgreSQL) et expose les outils métiers via le protocole standard **Model Context Protocol (MCP)**. L'inférence LLM s'appuie par défaut sur **Ollama local** (`qwen2.5:3b` Q4_K_M) afin de préserver la souveraineté complète des données sensibles, avec bascule optionnelle vers une API gratuite (**Groq Free** ou **Google AI Studio Free**) **uniquement** pour les requêtes sans PII (`C0/C1`) filtrées par un middleware d'anonymisation.

| Agent | Périmètre & Rôle | Outils MCP Autorisés | Niveau d'Autonomie |
|---|---|---|---|
| **1. Knowledge & RAG Agent (`doc-agent`)** | Répond aux questions collaboratives multi-documents, produit des synthèses exécutives sourcées et recherche des schémas/images indexés. | `search_tenant_qdrant`, `get_document_metadata`, `summarize_document_set`, `compare_doc_versions` | **Lecture seule autonome** (strictement cloisonnée au `tenant_id` du JWT). |
| **2. Compliance & HITL Agent (`dlp-agent`)** | Assiste l'officier de conformité : explique pourquoi un fichier est en quarantaine ou en file HITL, génère un rapport d'incident RGPD/Loi 09-08. | `list_hitl_queue`, `inspect_pii_spans`, `draft_compliance_report`, `propose_quarantine_release` | **Assisté (HITL obligatoire)** : aucune sortie de quarantaine sans validation signée. |
| **3. FinOps & SRE Agent (`finops-agent`)** | Analyse les alertes ML (Noisy Neighbor, dérive budgétaire J+30, stockage froid), génère un patch OpenTofu de *Right-Sizing*, propose une règle ILM MinIO et crée un ticket Jira. | `query_prometheus_finops`, `get_cost_forecast_j30`, `get_s3_tiering_candidates`, `generate_opentofu_diff`, `propose_minio_ilm_rule`, `create_jira_issue` | **Closed-Loop Gouverné** : diagnostic & ticket Jira automatiques ; application patch K8s/S3 après approbation humaine (`POST /finops/recommendations/approve`). |

#### Sécurité Agentique (Alignement OWASP Top 10 for LLM & Agentic Applications)

- **Défense contre le *Prompt Injection* indirect (LLM01) :** tout contenu extrait d'un fichier utilisateur est encapsulé dans des délimiteurs de données non fiables et filtré par un détecteur d'expressions impératives avant d'être injecté dans le contexte système.
- **Moindre privilège des outils (LLM06) :** chaque outil MCP reçoit le contexte authentifié serveur (`tenant_id`, `role`), jamais un identifiant de locataire généré par le LLM.
- **Budget et Circuit-Breaker :** plafond par locataire de `20 requêtes agentiques/heure`, timeout strict `45 s`, et journalisation immuable de chaque appel d'outil (entrée, sortie, latence, tokens) dans `agent_executions`.

---

### 4.3 Pilier Machine Learning : Gouvernance FinOps Prédictive, Anti-Noisy Neighbor et Tiering S3 Intelligent

#### Modèle Économique Virtuel Aligné FinOps FOCUS

Afin de simuler une gouvernance FinOps industrielle sur une infrastructure locale à **0 €**, le moteur d'attribution (alimenté par **Prometheus**, **cAdvisor**, **kube-state-metrics** et **OpenCost**) applique un barème Cloud unitaire public transparent (équivalent tarifs standards hyperscalers) à chaque namespace locataire $t$ pour chaque heure $h$ :

$$C_t(h) = \alpha_{\text{cpu}} \cdot \max\!\left(R^{\text{cpu}}_{t,h},\, U^{\text{cpu}}_{t,h}\right) + \alpha_{\text{ram}} \cdot \max\!\left(R^{\text{ram}}_{t,h},\, U^{\text{ram}}_{t,h}\right) + \sum_{k \in \{\text{hot, warm, cold}\}} \beta_k \cdot S_{t,k,h} + \gamma_{\text{ai}} \cdot N^{\text{inf}}_{t,h}$$

où $R$ représente les ressources réservées (*requests* Kubernetes), $U$ les ressources réellement consommées, $S_{t,k,h}$ le volume stocké (en Go) dans la classe S3 $k$, et $N^{\text{inf}}_{t,h}$ les unités d'inférence DL/LLM. Le **gaspillage FinOps (Idle / Slack Cost)** est quantifié séparément pour piloter le *Right-Sizing* :

$$W_t(h) = \alpha_{\text{cpu}}\!\left(R^{\text{cpu}}_{t,h} - U^{\text{cpu}}_{t,h}\right)^+ + \alpha_{\text{ram}}\!\left(R^{\text{ram}}_{t,h} - U^{\text{ram}}_{t,h}\right)^+$$

| Ressource FinOps (Unité) | Paramètre | Tarif Virtuel de Référence (USD) | Source Télémétrie Prometheus |
|---|---|---|---|
| **Compute vCPU** | $\alpha_{\text{cpu}}$ | `0.0316 \$ / vCPU-heure` | `container_cpu_usage_seconds_total` & `kube_pod_container_resource_requests` |
| **Mémoire RAM** | $\alpha_{\text{ram}}$ | `0.0042 \$ / GiB-heure` | `container_memory_working_set_bytes` |
| **Stockage S3 — Classe HOT** | $\beta_{\text{hot}}$ | `0.0230 \$ / Go-mois` | `minio_bucket_usage_total_bytes{tier="hot"}` |
| **Stockage S3 — Classe WARM (IA)** | $\beta_{\text{warm}}$ | `0.0125 \$ / Go-mois` | `minio_bucket_usage_total_bytes{tier="warm"}` |
| **Stockage S3 — Classe COLD / Archive** | $\beta_{\text{cold}}$ | `0.0040 \$ / Go-mois` | `minio_bucket_usage_total_bytes{tier="cold"}` |
| **Inférence IA (DL/Agentic)** | $\gamma_{\text{ai}}$ | `0.0005 \$ / document ou 1k tokens` | `ai_inference_requests_total` & `ai_inference_duration_seconds` |

#### Cas d'Usage ML #1 — Détection d'Anomalies Budgétaires & Anti-Noisy Neighbor (Benchmark 3 Modèles)

Le service ML interroge Prometheus toutes les 5 minutes pour construire un vecteur multivarié par locataire (utilisation CPU, ratio de throttling CFS `container_cpu_cfs_throttled_periods_total`, mémoire working set %, taux d'erreurs HTTP 5xx/429, débit PUT/GET MinIO, dérivée du coût horaire $\Delta C_t / \Delta h$). Trois familles de modèles non supervisés sont entraînées et comparées dans **MLflow** sur un jeu de données normal + injections d'anomalies contrôlées (stress CPU, fuite mémoire, flood S3) :

| Modèle | Force Principale | Limite Connue | Hyperparamètres Clés |
|---|---|---|---|
| **Isolation Forest (IF)** | Rapide sur CPU, robuste aux features hétérogènes et aux pics soudains | Moins sensible aux anomalies locales subtiles de densité | `n_estimators=200`, `contamination=0.03` |
| **Local Outlier Factor (LOF)** | Détecte finement les dérives locales propres à un locataire spécifique | Coût mémoire/calcul en $O(n^2)$ sur grands historiques | `n_neighbors=20`, `novelty=True` |
| **Autoencoder (PyTorch → ONNX)** | Capture les corrélations non-linéaires entre CPU, I/O S3 et trafic IA | Nécessite calibrage du seuil d'erreur de reconstruction (P99) | Architecture `12 → 6 → 3 → 6 → 12`, perte MSE |

Le meilleur modèle selon le **PR-AUC** et le **F1-Score** (à taux de faux positifs `< 3 %`) est promu en stage `Production` dans MLflow et alimente en temps réel les alertes Grafana ainsi que l'**Agent FinOps**.

#### Cas d'Usage ML #2 — Prévision des Coûts FinOps par Locataire (J+30) et Right-Sizing

- **Prévision Budgétaire :** benchmark entre **Prophet** (saisonnalité hebdomadaire + tendance) et **LightGBM Régression Quantile** (features retardées `lag_1d`, `lag_7d`, moyenne mobile, volume documentaire) pour produire la trajectoire journalière $\hat{C}_t(d)$ jusqu'à **J+30** avec enveloppe de confiance à 90 % ($q_{0.05}, q_{0.95}$).
- **Alerte *Burn-Rate* :** si la projection cumulée mensuelle dépasse le plafond budgétaire virtuel du locataire (`budget_cap_usd`), une alerte `FinOpsBudgetOverrunPredicted` déclenche l'**Agent FinOps**.
- **Algorithme de Right-Sizing Kubernetes :** pour chaque déploiement locataire observé sur une fenêtre glissante, les nouvelles requêtes recommandées sont calculées à partir du 95e centile augmenté d'une marge de sécurité de 20 % :
  $$R^{\text{opt}}_t = 1.20 \times \text{Percentile}_{95}\!\left(U_t\right)$$
  Si $|R^{\text{opt}}_t - R^{\text{curr}}_t| / R^{\text{curr}}_t > 0.20$, un diff OpenTofu/Helm est généré et soumis pour approbation HITL.

#### Cas d'Usage ML #3 — Gestion Intelligente des Classes de Stockage Objet (ML-Driven ILM Tiering)

Au lieu d'appliquer des règles statiques arbitraires (ex. déplacer tout fichier après 90 jours), un classifieur **LightGBM** analyse les logs d'audit d'accès MinIO et les métadonnées documentaires pour prédire la probabilité $P(\text{access}_{t+30} \mid x_{\text{obj}})$ qu'un objet soit consulté dans les 30 prochains jours :

- **Features RFM & Sémantiques :** récence du dernier `GET` (jours), fréquence d'accès sur 7j et 30j, ratio consultations RAG / téléchargements directs, taille en octets, extension/MIME, département locataire, niveau de sensibilité DL.
- **Politique de Décision Économique (Seuil de Rentabilité) :** une transition de la classe $k_1$ vers une classe plus froide $k_2$ n'est recommandée que si l'économie mensuelle espérée dépasse le coût de transition et de réhydratation éventuel :
  $$S_{\text{obj}} \cdot (\beta_{k_1} - \beta_{k_2}) > c_{\text{transition}} + P(\text{access}_{t+30} \mid x_{\text{obj}}) \cdot S_{\text{obj}} \cdot c_{\text{retrieval}}$$
- **Mapping des Tiers sur MinIO S3 (ILM) :**

| Probabilité d'Accès J+30 | Classe Cible | Action MinIO S3 (0 € Local) | Économie Virtuelle vs HOT |
|---|---|---|---|
| $P \ge 0.40$ ou âge `< 7 j` | **HOT (`Standard`)** | Maintien dans `tenant-<id>-hot`, tag `storage_tier=hot` | `0 %` (référence) |
| $0.10 \le P < 0.40$ | **WARM (`Standard-IA`)** | Application tag `storage_tier=warm` + politique ILM dédiée | **`-45.6 %`** |
| $P < 0.10$ et taille `>= 128 KiB` | **COLD (`Archive`)** | Transition ILM vers `tenant-<id>-cold` (compression Zstd) | **`-82.6 %`** |

#### Surveillance du Data Drift et Observabilité MLOps (Evidently AI + Grafana)

- **Evidently AI** génère un rapport hebdomadaire (et à la demande en démo) mesurant la dérive statistique (*Population Stability Index* et test de Kolmogorov-Smirnov) sur : (1) la distribution des métriques FinOps entrantes et (2) les scores de confiance et la répartition des classes du worker DL.
- **3 Dashboards Grafana** versionnés en JSON (provisionnement automatique au démarrage du cluster) :
  1. **FinOps & Tiering S3 :** coût virtuel journalier/mensuel par tenant, gaspillage *Idle*, prévision J+30 vs budget, répartition Go Hot/Warm/Cold et économies ILM réalisées.
  2. **DL, DLP, RAG & Agentic AI :** volume de documents traités, ratio quarantaine PII, file HITL en attente, latence ONNX INT8 vs FP32, latence et taux d'approbation des agents LangGraph.
  3. **SRE & Isolation Multi-Tenant :** statut des pods, CPU throttling, score d'anomalie ML *Noisy Neighbor*, profondeur des files RabbitMQ & DLQ, conformité des politiques Kyverno.

---

## 5. Contrats de Données, Événements Asynchrones et Spécification d'API

### 5.1 Modèle de Données Relationnel Multi-Tenant (PostgreSQL 16 + RLS)

```mermaid
erDiagram
    TENANTS ||--o{ DOCUMENTS : owns
    TENANTS ||--o{ FINOPS_FORECASTS : tracks
    TENANTS ||--o{ AGENT_EXECUTIONS : initiates
    DOCUMENTS ||--o| HITL_REVIEWS : triggers
    DOCUMENTS ||--o{ S3_ACCESS_EVENTS : generates

    TENANTS {
        uuid id PK
        string slug UK
        string cost_center
        decimal monthly_budget_usd
        string cpu_quota
        string ram_quota
        timestamp created_at
    }

    DOCUMENTS {
        uuid id PK
        uuid tenant_id FK
        string bucket_name
        string object_key
        string mime_type
        bigint size_bytes
        string storage_tier
        string domain_label
        string sensitivity_level
        float confidence_score
        boolean pii_detected
        boolean quarantined
        boolean rag_indexed
        timestamp updated_at
    }

    HITL_REVIEWS {
        uuid id PK
        uuid document_id FK
        uuid tenant_id FK
        string reason
        string status
        string reviewer_sub
        string final_label
        timestamp resolved_at
    }

    S3_ACCESS_EVENTS {
        bigint id PK
        uuid document_id FK
        uuid tenant_id FK
        string action_type
        string source_channel
        timestamp occurred_at
    }

    FINOPS_FORECASTS {
        uuid id PK
        uuid tenant_id FK
        date forecast_date
        decimal predicted_cost_usd
        decimal lower_bound_p05
        decimal upper_bound_p95
        decimal idle_waste_usd
        decimal projected_ilm_saving_usd
    }

    AGENT_EXECUTIONS {
        uuid id PK
        uuid tenant_id FK
        string agent_name
        string actor_sub
        string action_risk
        string approval_status
        string jira_issue_key
        int total_tokens
        int latency_ms
        timestamp created_at
    }
```

### 5.2 Contrat Événementiel RabbitMQ (CloudEvents v1.0) et Politique DLQ

Tous les échanges entre `MinIO`, les workers `DL/RAG`, le moteur `ML FinOps` et les `Agents` transitent par un *Topic Exchange* durable `clia.events` avec routage par clé (`doc.uploaded`, `doc.classified`, `dl.hitl.review`, `finops.anomaly.detected`, `finops.action.proposed`). Chaque file consommatrice est adossée à une **Dead-Letter Exchange (`clia.dlx`)** et une **Dead-Letter Queue (`clia.dlq`)** avec politique de 3 tentatives en backoff exponentiel (`5 s`, `30 s`, `120 s`), garantissant `0 %` de perte de message en cas de crash pod.

```json
{
  "specversion": "1.0",
  "id": "evt-9f3c7e12-4a2b-4d88-9a51-20261205001",
  "source": "minio://tenant-finance-hot",
  "type": "clia.doc.uploaded.v1",
  "time": "2026-12-05T14:22:10Z",
  "datacontenttype": "application/json",
  "data": {
    "tenant_id": "finance",
    "cost_center": "cc-fin-01",
    "bucket": "tenant-finance-hot",
    "object_key": "reports/2026/bilan_q4_scan.pdf",
    "etag": "8d777f385d3dfec8815d20f7496026dc",
    "size_bytes": 1843200,
    "mime_type": "application/pdf",
    "uploader_sub": "oidc|finance-analyst-04"
  }
}
```

### 5.3 Requêtes PromQL de Référence (Attribution FinOps & Détection Noisy Neighbor)

```promql
# 1. Cout horaire virtuel compute (CPU + RAM) par tenant
sum by (label_finops_cloud_tenant) (
  max by (pod, label_finops_cloud_tenant) (
    rate(container_cpu_usage_seconds_total{namespace=~"tenant-.*"}[5m])
  ) * 0.0316
  +
  max by (pod, label_finops_cloud_tenant) (
    container_memory_working_set_bytes{namespace=~"tenant-.*"} / 1073741824
  ) * 0.0042
)

# 2. Ratio de throttling CPU (signal cle Noisy Neighbor) par namespace locataire
sum by (namespace) (
  rate(container_cpu_cfs_throttled_periods_total{namespace=~"tenant-.*"}[5m])
) /
clamp_min(
  sum by (namespace) (
    rate(container_cpu_cfs_periods_total{namespace=~"tenant-.*"}[5m])
  ), 1
)
```

### 5.4 Spécification des Endpoints API REST Clés

**URL de base locale :** `https://api.localtest.me/api/v1`  
**Authentification obligatoire :** En-tête `Authorization: Bearer <JWT_KEYCLOAK>` (le `tenant_id` est extrait de la signature JWT).

#### `POST /api/v1/rag/query` — Recherche Sémantique RAG Hybride, Synthèse & Agent Documentaire

**Corps de requête :**

| Champ | Type | Requis | Description |
|---|---|---|---|
| `query` | `string` | Oui | Question métier ou demande de synthèse multi-documents |
| `mode` | `string` | Non | `rag_qa` (défaut), `summarize` ou `multimodal_search` |
| `top_k` | `integer` | Non | Nombre de chunks retenus après reranking (`1` à `10`, défaut : `5`) |
| `include_images` | `boolean` | Non | Inclure les embeddings visuels OpenCLIP dans la fusion (défaut : `true`) |

**Exemple de requête :**

```bash
curl -X POST https://api.localtest.me/api/v1/rag/query \
  -H "Authorization: Bearer $KEYCLOAK_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Synthetise les risques budgetaires identifies dans nos rapports Q4 et cite les pages.",
    "mode": "summarize",
    "top_k": 5,
    "include_images": true
  }'
```

**Réponse (`200 OK`) :**

```json
{
  "tenant_id": "finance",
  "agent": "doc-agent",
  "answer": "Trois risques budgetaires ressortent des rapports Q4 : la derive des couts de stockage froid (+28 % en 60 jours) [bilan_q4_scan.pdf#p.4], la sur-allocation de 45 % des quotas CPU [audit_infra_q4.docx#p.2] et l absence de compression des archives comptables [bilan_q4_scan.pdf#p.7].",
  "grounding_score": 0.94,
  "citations": [
    {
      "doc_id": "d48f19c0-9b33-4a99-9a77-8812ae310012",
      "filename": "bilan_q4_scan.pdf",
      "page": 4,
      "rrf_score": 0.0328
    }
  ],
  "model_used": "ollama/qwen2.5:3b-q4_k_m",
  "latency_ms": 1420
}
```

**Codes d'erreur :**

| Code HTTP | Signification |
|---|---|
| `401` | Jeton JWT Keycloak absent, expiré ou signature invalide |
| `403` | Tentative d'injection de prompt détectée ou rôle RBAC insuffisant |
| `429` | Plafond de requêtes agentiques dépassé pour le locataire (`20 req/h`) |

#### `GET /api/v1/tenants/{tenant_id}/finops/forecast` — Prévision J+30 & Recommandations Tiering S3

**Exemple de requête :**

```bash
curl -X GET "https://api.localtest.me/api/v1/tenants/finance/finops/forecast?horizon_days=30" \
  -H "Authorization: Bearer $KEYCLOAK_TOKEN"
```

**Réponse (`200 OK`) :**

```json
{
  "tenant_id": "finance",
  "horizon_days": 30,
  "monthly_budget_usd": 120.0,
  "predicted_cost_usd": 134.8,
  "confidence_interval_90": [121.4, 148.2],
  "budget_overrun_risk": true,
  "idle_waste_usd": 24.6,
  "recommended_rightsizing": {
    "cpu_request": "350m",
    "ram_request": "384Mi",
    "estimated_monthly_saving_usd": 18.9
  },
  "s3_tiering_summary": {
    "objects_to_warm": 42,
    "objects_to_cold": 118,
    "estimated_monthly_saving_usd": 11.4
  },
  "linked_jira_issue": "CLIA-42"
}
```

#### `POST /api/v1/finops/recommendations/approve` — Porte d'Approbation HITL de l'Agent FinOps

**Exemple de requête :**

```bash
curl -X POST https://api.localtest.me/api/v1/finops/recommendations/approve \
  -H "Authorization: Bearer $FINOPS_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "execution_id": "exec-7712b8e0-f123-41aa-9191-0092af11b201",
    "decision": "APPROVED",
    "comment": "Validation Right-Sizing et transition ILM Cold apres revue FinOps."
  }'
```

**Réponse (`200 OK`) :**

```json
{
  "execution_id": "exec-7712b8e0-f123-41aa-9191-0092af11b201",
  "status": "APPLIED",
  "applied_actions": [
    "minio_ilm_policy_updated:tenant-finance-hot",
    "opentofu_patch_branch_created:finops/rightsize-finance-202612"
  ],
  "jira_comment_posted": "CLIA-42"
}
```

---

## 6. Exigences Non-Fonctionnelles, Sécurité Zero-Trust, Conformité et Chaos Engineering

### 6.1 Matrice des Exigences Non-Fonctionnelles (NFR)

| Catégorie | ID | Exigence Vérifiable | Mécanisme de Garantie |
|---|---|---|---|
| **Sécurité Zero-Trust** | `NFR-SEC-01` | Aucune communication réseau inter-tenants, aucun conteneur privilégié (`root`), chiffrement TLS en transit et SSE-S3 au repos. | `NetworkPolicy` Default-Deny, `Kyverno` en mode `Enforce`, `Traefik` TLS, MinIO SSE-S3. |
| **Conformité Données** | `NFR-CMP-01` | Conformité **RGPD** et **Loi marocaine n° 09-08** : détection PII systématique avant indexation RAG, quarantaine automatique des données `C3`, inférence locale souveraine. | Worker DLP ONNX INT8, bucket `quarantine`, `Ollama` local, audit log PostgreSQL immuable. |
| **Performance** | `NFR-PRF-01` | Ingestion + DLP ONNX INT8 `< 3 s` par PDF (5 pages) sur CPU ; requête RAG hybride + synthèse `< 4 s` (P95). | Quantification INT8 ONNX, index Qdrant scalaire INT8, `qwen2.5:3b` Q4_K_M. |
| **Résilience** | `NFR-RES-01` | Tolérance totale à la coupure temporaire d'un worker DL/ML ou du LLM sans perte de fichier ni d'événement. | Queues durables RabbitMQ + DLQ + `acks_late=True` + retries exponentiels. |
| **Observabilité** | `NFR-OBS-01` | Corrélation de bout en bout (infra, S3, DLP, RAG, agents, FinOps) via labels `tenant` et `cost_center`. | `Prometheus`, `OpenCost`, `MLflow`, `Evidently AI`, 3 dashboards `Grafana`. |
| **Portabilité & Coût** | `NFR-FIN-01` | Reproductibilité complète sur un poste étudiant (16 Go RAM) via `make up` à `0 €` et portabilité Cloud via OpenTofu/Helm. | `k3d`, `OpenTofu`, `Helm`, compatibilité S3 (MinIO / Cloudflare R2) et Qdrant OSS/Cloud. |
| **Sobriété (GreenOps)** | `NFR-GRN-01` | Réduction mesurable des vCPU-secondes d'inférence IA et du volume de stockage chaud inactif. | Quantification INT8 (benchmark MLflow), `OLLAMA_KEEP_ALIVE=5m`, tiering S3 prédictif. |

### 6.2 Plan de Recette et Chaos Engineering (5 Scénarios Live de Soutenance)

Chaque scénario constitue une preuve empirique démontrée en direct devant le jury et validée automatiquement dans la pipeline de recette :

| Scénario | Objectif Prouvé | Action Exécutée en Live | Résultat Attendu (Critère de Succès) |
|---|---|---|---|
| **S1 — Onboarding & Zero-Trust** | Provisioning déclaratif `< 2 min` et isolation stricte | Déploiement de `tenant-audit` via `make onboard-tenant TENANT=audit`, tentative `curl` depuis `tenant-finance` vers `tenant-tech` et soumission d'un pod `root` sans label FinOps. | `tenant-audit` opérationnel `< 120 s` ; trafic inter-tenant bloqué (`timeout`) ; pod non conforme rejeté par **Kyverno**. |
| **S2 — Pipeline DL Multimodal, DLP & HITL** | Valorisation, conformité RGPD/09-08 et gestion d'incertitude | Upload dans `tenant-finance` de 3 fichiers : (1) rapport Q4 PDF propre, (2) facture scannée contenant CIN + IBAN (`C3`), (3) document ambigu ($p_{\max} < 0.80$). | (1) indexé Qdrant + taggé `C1` ; (2) déplacé atomiquement vers `tenant-finance-quarantine` ; (3) routé vers `dl.hitl.review` + visible dans Grafana DLP. |
| **S3 — RAG Hybride, Synthèse & Isolation Vectorielle** | Zéro fuite sémantique cross-tenant et réponses sourcées | Question via `doc-agent` depuis `tenant-finance` sur le rapport Q4, puis requête identique depuis `tenant-tech` (qui ne possède pas le document) + test d'injection de prompt dans un PDF. | `tenant-finance` obtient la synthèse citée `[rapport#p.X]` ; `tenant-tech` reçoit `0` source financière ; l'injection de prompt est bloquée et tracée. |
| **S4 — Chaos Résilience Asynchrone (DLQ)** | Tolérance aux pannes (`0 %` perte de message) | Arrêt forcé du worker DL (`kubectl scale deploy/dl-worker --replicas=0 -n ai-platform`), upload de 5 fichiers, puis redémarrage du worker. | Les 5 messages restent durables dans RabbitMQ (ou basculent en DLQ après retries) puis sont tous traités automatiquement dès le retour du pod. |
| **S5 — Attaque Noisy Neighbor & FinOps Closed-Loop** | Anti-Noisy Neighbor, prévision ML et autonomie gouvernée | Injection d'un pic CPU + flood d'uploads S3 sur `tenant-tech` (`stress-ng` + script batch). | `tenant-finance` reste stable (isolation `ResourceQuota`) ; le modèle ML déclenche l'alerte Grafana ; **FinOps Agent** génère un patch OpenTofu + politique ILM Cold + crée automatiquement un ticket **Jira**, puis applique après clic d'approbation HITL. |

---

## 7. Gouvernance Agile Scrum sous Jira Cloud Free (4 Étudiants — 3 Semaines)

### 7.1 Répartition des Rôles et Matrice RACI (Équipe de 4 Étudiants)

Pour éviter les goulots d'étranglement sur un horizon compressé de **21 jours**, les responsabilités sont cloisonnées par domaine technique tout en imposant des interfaces contractuelles dès le Jour 2 :

| Membre | Rôle Principal & Casquette Agile | Périmètre Technique Propriétaire |
|---|---|---|
| **M1** | **Lead Cloud Architect & Scrum Master** | Cluster `k3d`, `Traefik`, modules IaC `OpenTofu` / `Helm`, `Kyverno`, `NetworkPolicy`, CI/CD `GitHub Actions`, administration Jira & Chaos réseau. |
| **M2** | **Lead SecOps, Stockage S3 & Plateforme SaaS** | `Keycloak` OIDC/RBAC, `MinIO S3` (buckets, SSE, quarantaine, ILM, sync optionnelle Cloudflare R2), `RabbitMQ` + DLQ, `PostgreSQL` RLS, déploiement apps `FileBrowser` par tenant. |
| **M3** | **Lead Deep Learning, RAG Multimodal & Agentic AI** | Extraction multimodale (`PyMuPDF` + `RapidOCR` + `OpenCLIP`), DLP/NER PII quantifié **ONNX INT8**, `MLflow`, `Qdrant` Hybrid RAG, synthèse citée, orchestrateur **LangGraph + MCP + Ollama** & file HITL. |
| **M4** | **Lead Machine Learning, FinOps Prédictif & Observabilité** | `Prometheus` + `cAdvisor` + `kube-state-metrics` + `OpenCost`, benchmark 3 modèles ML *Noisy Neighbor*, prévision coûts J+30, ML Tiering S3 (RFM), **Agent FinOps** (pont Jira/OpenTofu/MinIO), 3 dashboards `Grafana` & `Evidently AI`. |

**Matrice RACI** (`R` = Réalise, `A` = Approuve/Responsable final, `C` = Consulté, `I` = Informé) :

| Livrable / Chantier | M1 (Cloud/SM) | M2 (SecOps/S3) | M3 (DL/Agentic) | M4 (ML/FinOps) |
|---|---|---|---|---|
| Socle Kubernetes `k3d`, OpenTofu, Kyverno & CI/CD | **R / A** | C | I | C |
| Keycloak OIDC, MinIO S3/ILM, RabbitMQ DLQ & SaaS | C | **R / A** | C | C |
| Contrats JSON CloudEvents & Taxonomie Labels FinOps | C | C | **R** | **R / A** |
| Pipeline DL Multimodal, DLP ONNX INT8, Qdrant RAG & HITL | I | C | **R / A** | C |
| Orchestrateur Agentique LangGraph + MCP (RAG & Compliance) | I | C | **R / A** | C |
| Moteur ML FinOps (Anomalies, J+30, Tiering S3) & Agent FinOps | C | C | C | **R / A** |
| Dashboards Grafana, MLflow & Rapports Evidently AI | I | I | C | **R / A** |
| Tests Chaos Engineering, Rapport d'Audit IGOV & Soutenance | **R / A** | **R** | **R** | **R** |

### 7.2 Configuration Optimale de Jira Cloud Free

Conformément aux quotas vérifiés du plan **Jira Cloud Free** (**10 utilisateurs max**, **2 Go stockage**, **150 automation steps/mois**, **100 e-mails/jour**), la configuration suivante maximise la rigueur Agile sans jamais franchir les seuils gratuits :

1. **Projet & Clé :** projet Scrum nommé `Cloud-IA Multi-Tenant FinOps`, clé `CLIA`, 5 comptes actifs (M1, M2, M3, M4 + encadrant en lecture/commentaire).
2. **Colonnes du Tableau Scrum (Workflow) :**
   `To Do` → `In Progress` → `In Review (PR + CI)` → `QA / Chaos Test` → `Done` (+ indicateur `Flagged / Blocked`).
3. **Composants Jira :** `CaaS-IaC-Networking`, `Security-IAM-Storage`, `DL-RAG-Multimodal`, `Agentic-AI-MCP`, `ML-FinOps-Observability`, `Chaos-Audit-Demo`.
4. **Intégration GitHub for Jira (Gratuite) & Smart Commits :** liaison du dépôt GitHub au site Jira Free ; chaque branche et commit référence la clé Jira (`feat/CLIA-14-dlp-onnx-int8`, commit `CLIA-14 #comment Benchmark INT8 logge dans MLflow #time 3h`).
5. **Budget d'Automatisation Jira (Plafond `150 steps/mois`) :** n'activer que **2 règles ciblées** pour consommer `< 90 steps` sur les 3 semaines :
   - *Règle 1 (GitOps)* : Lorsqu'une Pull Request liée est fusionnée dans `main` → transition automatique de la Story vers `QA / Chaos Test` (~25–30 steps/mois).
   - *Règle 2 (AIOps FinOps)* : Lorsqu'un ticket de type `Incident` labellisé `finops-agent` avec priorité `Highest` est créé via l'API REST Jira par l'Agent FinOps → assignation automatique à `M4` et ajout d'un commentaire de checklist d'approbation HITL (~15–20 steps/mois).

### 7.3 Workflow Agile Scrum & CI/CD sur 3 Semaines (21 Jours)

```mermaid
flowchart LR
    subgraph S1["Sprint 1 - Semaine 1 (J1-J7): Socle Cloud, Zero-Trust & Contrats (36 SP)"]
        S1A["M1: Cluster k3d + Traefik + OpenTofu Multi-Tenant (10 SP)"]
        S1B["M2: Keycloak OIDC + MinIO S3 + RabbitMQ DLQ + Postgres RLS (10 SP)"]
        S1C["M3/M4: Contrats JSON + Qdrant + API JWT + Prometheus/OpenCost (16 SP)"]
        S1G(("Gate J7: 2 Tenants isoles + Flux S3->RMQ + Metriques live"))
        S1A --> S1G
        S1B --> S1G
        S1C --> S1G
    end

    subgraph S2["Sprint 2 - Semaine 2 (J8-J14): Pipelines DL/RAG & ML FinOps (38 SP)"]
        S2A["M1/M2: Kyverno + CI GitHub + Apps SaaS SSO/S3 + ILM/R2 (16 SP)"]
        S2B["M3: Multimodal OCR/CLIP + DLP ONNX INT8 + HITL + Qdrant RAG (11 SP)"]
        S2C["M4: Benchmark 3 ML Anomalies + Prevision J+30 + ML Tiering S3 (11 SP)"]
        S2G(("Gate J14: RAG hybride isole + Benchmark MLflow + Prevision J+30"))
        S2A --> S2G
        S2B --> S2G
        S2C --> S2G
    end

    subgraph S3["Sprint 3 - Semaine 3 (J15-J21): IA Agentique, Chaos & Soutenance (32 SP)"]
        S3A["M3: LangGraph + MCP + Ollama (Agents RAG/DLP) + Chaos S3 (8 SP)"]
        S3B["M4: Agent FinOps (OpenTofu/ILM/Jira) + 3 Dashboards + Evidently (8 SP)"]
        S3C["M1/M2: Chaos S1/S2/S4/S5 + Audit IGOV + Makefile + Demo Live (16 SP)"]
        S3G(("Gate J21: Soutenance Live 0 Euro Reproductible"))
        S3A --> S3G
        S3B --> S3G
        S3C --> S3G
    end

    S1G --> S2
    S2G --> S3
```

### 7.4 Cadencement des Cérémonies Scrum (Format Intensif 3 Semaines)

| Cérémonie Scrum | Fréquence & Horaires | Durée | Participants | Sortie Concrète dans Jira |
|---|---|---|---|---|
| **Sprint Planning** | J1, J8, J15 (matin) | `45 min` | Équipe complète | Sprint Backlog verrouillé, capacités vérifiées, dépendances mappées. |
| **Daily Stand-up** | Quotidien (09h15, synchrone ou asynchrone Discord) | `10 min` | M1, M2, M3, M4 | Mise à jour statuts Board Jira, levée immédiate des blocages (`Flagged`). |
| **Point d'Intégration Technique** | J4, J11, J18 (mi-sprint) | `30 min` | Binômes dépendants | Validation des contrats inter-services (S3 → RMQ → DL, Prom → ML → Agent). |
| **Sprint Review & Démo Interne** | J7, J14, J20 (fin d'après-midi) | `45 min` | Équipe (+ encadrant) | Démonstration fonctionnelle sur `make up`, mesure burndown chart Jira. |
| **Sprint Retrospective** | J7, J14 (après Review) | `20 min` | Équipe complète | 2 actions d'amélioration concrètes ajoutées au sprint suivant. |

### 7.5 Definition of Ready (DoR) et Definition of Done (DoD)

- **Definition of Ready (DoR) :**
  - Story rattachée à une Epic, assignée à un propriétaire (`M1`–`M4`), estimée en Story Points (suite de Fibonacci : `2, 3, 5, 8`).
  - Critères d'acceptation testables rédigés et dépendances amont identifiées dans Jira.
  - Contrat d'interface (schéma JSON, labels Prometheus ou variables OpenTofu) validé si la Story traverse deux composants.
- **Definition of Done (DoD) :**
  - Code, manifests Helm/OpenTofu ou notebooks versionnés sur une branche nommée `feat/CLIA-<id>-...` et fusionnés via Pull Request relue par au moins 1 pair.
  - Pipeline CI `GitHub Actions` au vert (lint `ruff`/`tflint`, scan sécurité `Trivy`, tests unitaires/intégration passants).
  - Déploiement vérifié sur le cluster local `k3d` dans les limites du budget RAM (`<= 12 Go`) et labels FinOps conformes à **Kyverno**.
  - Capture de preuve ou métrique loggée (MLflow / Grafana / logs Chaos) attachée au ticket Jira avant passage en `Done`.

### 7.6 Backlog Produit Complet et Équilibrage de Charge (6 Epics — 26 Tickets — 106 SP)

Tous les tickets opérationnels suivent strictement la suite de Fibonacci adaptée aux sprints d'une semaine (`3` ou `5` SP par ticket afin qu'aucune tâche ne dépasse 2 à 3 jours de réalisation) et garantissent un équilibrage quasi parfait (±1 SP) entre les 4 étudiants.

#### Répartition de la Charge par Membre et par Sprint

| Membre | Sprint 1 (J1–J7) | Sprint 2 (J8–J14) | Sprint 3 (J15–J21) | Total Individuel | Part d'Équipe |
|---|---|---|---|---|---|
| **M1 (Cloud / SM)** | 10 SP | 8 SP | 8 SP | **26 SP** | `24.5 %` |
| **M2 (SecOps / S3)** | 10 SP | 8 SP | 8 SP | **26 SP** | `24.5 %` |
| **M3 (DL / Agentic)** | 8 SP | 11 SP | 8 SP | **27 SP** | `25.5 %` |
| **M4 (ML / FinOps)** | 8 SP | 11 SP | 8 SP | **27 SP** | `25.5 %` |
| **Total Équipe** | **36 SP** | **38 SP** | **32 SP** | **106 SP** | **`100 %`** |

#### Inventaire Détaillé des Epics et Tickets Jira (Synchronisé avec `jira_backlog_3semaines.csv`)

| Clé | Type | Sprint | Owner | Priorité | SP | Résumé & Critères d'Acceptation Clés |
|---|---|---|---|---|---|---|
| `CLIA-1` | **Epic** | S1–S2 | M1 | Highest | 18 | **Socle Cloud-Native, Migration Multi-Tenant & Policy-as-Code** |
| `CLIA-2` | **Epic** | S1–S2 | M2 | Highest | 18 | **Sécurité Zero-Trust, Stockage Objet S3 Sécurisé & Bus Asynchrone** |
| `CLIA-3` | **Epic** | S1–S2 | M3 | Highest | 19 | **Pipeline Deep Learning Multimodal, DLP ONNX INT8 & RAG Hybride** |
| `CLIA-4` | **Epic** | S3 | M3/M4 | Highest | 10 | **Couche IA Agentique Gouvernée (LangGraph + MCP + HITL)** |
| `CLIA-5` | **Epic** | S1–S3 | M4 | High | 22 | **ML FinOps Prédictif, Tiering S3 Intelligent & Observabilité** |
| `CLIA-6` | **Epic** | S3 | M1 | Highest | 19 | **Chaos Engineering, Audit IGOV & Soutenance Live** |
| `CLIA-7` | Task | Sprint 1 | M1 | Highest | 5 | **Cluster `k3d` multi-nœuds + Traefik Ingress TLS** — Cluster reproductible via `make up`, routage `*.localtest.me` opérationnel. |
| `CLIA-8` | Story | Sprint 1 | M1 | Highest | 5 | **Module OpenTofu/Helm d'onboarding multi-tenant** — Création déclarative Namespace, `ResourceQuota`, `LimitRange`, `NetworkPolicy` Default-Deny pour `tenant-finance` et `tenant-tech` en `< 120 s`. |
| `CLIA-9` | Story | Sprint 1 | M2 | Highest | 5 | **Déploiement MinIO S3 (Hot/Cold/Quarantine) + RabbitMQ avec DLQ** — Buckets isolés par tenant, SSE-S3 activé, notifications `PutObject` routées vers `clia.events` avec DLQ testée. |
| `CLIA-10` | Story | Sprint 1 | M2 | High | 5 | **Keycloak OIDC SSO Multi-Locataires + PostgreSQL 16 RLS** — Realms/groupes Finance & Tech, claims JWT `tenant_id`/`cost_center`, schéma PostgreSQL avec politiques RLS vérifiées. |
| `CLIA-11` | Task | Sprint 1 | M3 | Highest | 5 | **Contrats JSON CloudEvents + Déploiement Qdrant OSS partitionné** — Schémas événementiels figés, collection `saas_documents` configurée en Dense+Sparse avec index `is_tenant: true`. |
| `CLIA-12` | Task | Sprint 1 | M3 | High | 3 | **Service API Gateway FastAPI (Validation JWT & extraction `tenant_id`)** — Middleware vérifiant les signatures Keycloak et bloquant tout accès sans claim locataire valide. |
| `CLIA-13` | Story | Sprint 1 | M4 | Highest | 5 | **Stack Prometheus, cAdvisor, kube-state-metrics & OpenCost** — Collecte métriques CPU/RAM/S3 labellisées `finops.cloud/tenant` et requêtes PromQL validées. |
| `CLIA-14` | Task | Sprint 1 | M4 | High | 3 | **Générateur de métriques & dataset synthétique FinOps / S3 RFM** — Historique synthétique réaliste 60 jours (cycles métier + anomalies injectées + accès S3) pour entraîner les modèles ML. |
| `CLIA-15` | Story | Sprint 2 | M1 | Highest | 5 | **Activation Kyverno Policy-as-Code Zero-Trust & FinOps** — Rejet automatique (mode `Enforce`) de tout pod `root`, sans `limits` ou sans labels `finops.cloud/tenant` et `cost-center`. |
| `CLIA-16` | Task | Sprint 2 | M1 | High | 3 | **Pipeline CI/CD GitHub Actions (Lint, Trivy, Tests & Jira sync)** — Exécution automatique sur PR : `ruff`, `tflint`, `trivy config/image`, tests pytest et liaison Smart Commits Jira. |
| `CLIA-17` | Story | Sprint 2 | M2 | Highest | 5 | **Connexion instances Mini-SaaS (`FileBrowser`) à Keycloak & MinIO** — Chaque tenant accède à son espace collaboratif dédié en SSO avec stockage S3 isolé. |
| `CLIA-18` | Story | Sprint 2 | M2 | Medium | 3 | **Politiques ILM MinIO & passerelle hybride optionnelle Cloudflare R2 Free** — Règles de transition Hot/Warm/Cold testées localement + script de réplication S3 sans egress vers R2 Free. |
| `CLIA-19` | Story | Sprint 2 | M3 | Highest | 5 | **Worker DL Multimodal (PDF/DOCX/RapidOCR/OpenCLIP) + DLP PII** — Extraction texte/images, classification domaine/sensibilité, détection PII RGPD/Loi 09-08 et quarantaine S3 active. |
| `CLIA-20` | Story | Sprint 2 | M3 | Highest | 3 | **Quantification ONNX INT8, Benchmark MLflow & Routage HITL** — Comparaison FP32 vs INT8 CPU loggée dans MLflow (`>= 1.8x` vitesse) + routage incertitude ($p_{\max} < 0.80$) vers `dl.hitl.review`. |
| `CLIA-21` | Story | Sprint 2 | M3 | High | 3 | **Moteur RAG Hybride Multi-Tenant (Dense + BM25 + RRF + Rerank)** — Indexation chunks hiérarchiques, recherche `POST /rag/query` avec preuve `0` fuite cross-tenant et `Recall@5 >= 0.85`. |
| `CLIA-22` | Story | Sprint 2 | M4 | Highest | 5 | **Benchmark 3 modèles ML Anti-Noisy Neighbor (IF vs LOF vs Autoencoder)** — Évaluation comparative loggée dans MLflow sur pics CPU/S3, promotion du modèle gagnant (`F1 >= 0.88`). |
| `CLIA-23` | Story | Sprint 2 | M4 | High | 3 | **Prévision FinOps J+30 (Prophet/LightGBM) & Right-Sizing K8s** — Endpoint `/finops/forecast` avec intervalle 90 %, alerte *Burn-Rate* et calcul automatique `P95 * 1.20`. |
| `CLIA-24` | Story | Sprint 2 | M4 | High | 3 | **Modèle ML de Tiering S3 Prédictif (RFM → Hot / Warm / Cold)** — Prédiction $P(\text{access}_{t+30})$ via LightGBM, calcul seuil de rentabilité et simulation des économies mensuelles. |
| `CLIA-25` | Story | Sprint 3 | M3 | Highest | 5 | **Orchestrateur Agentique LangGraph + MCP + Ollama (`doc-agent` & `dlp-agent`)** — Synthèse multi-documents citée, explication HITL/DLP, détection *Prompt Injection* et traçabilité `agent_executions`. |
| `CLIA-26` | Story | Sprint 3 | M4 | Highest | 5 | **Agent FinOps & SRE Autonome (`finops-agent`) avec porte HITL & Jira** — Génération diff OpenTofu Right-Sizing + règle ILM MinIO + création ticket Jira Free via API REST + approbation `POST /approve`. |
| `CLIA-27` | Story | Sprint 3 | M4 | High | 3 | **3 Dashboards Grafana provisionnés & Rapports Data Drift Evidently AI** — Vues FinOps/ILM, DLP/RAG/Agentic et SRE/Anomalies versionnées en JSON + rapport drift HTML. |
| `CLIA-28` | Task | Sprint 3 | M1 | Highest | 5 | **Chaos S1 & S5 : Isolation Zero-Trust, Onboarding Live & Attaque Noisy Neighbor** — Scripts reproductibles validant onboarding `tenant-audit < 120 s`, blocage réseau et alerte ML sous charge. |
| `CLIA-29` | Task | Sprint 3 | M2 | Highest | 5 | **Chaos S2 & S4 : Quarantaine PII & Panne Worker DL (Résilience DLQ)** — Preuve empirique `0 %` perte de message sur coupure worker et intégrité quarantaine/audit S3. |
| `CLIA-30` | Task | Sprint 3 | M3 | High | 3 | **Chaos S3 : Isolation Vectorielle RAG Cross-Tenant & Test *Prompt Injection*** — Suite automatisée vérifiant `0` fuite sémantique inter-tenants et blocage des instructions malveillantes dans un PDF. |
| `CLIA-31` | Task | Sprint 3 | M1 | High | 3 | **Reproductibilité `Makefile`, Nettoyage Monorepo & Répétition Démo Live** — Validation `make up` à froid sur poste vierge 16 Go RAM et répétition chronométrée des 5 scénarios. |
| `CLIA-32` | Task | Sprint 3 | M2 | High | 3 | **Rapport d'Audit IGOV (Sécurité, RGPD/Loi 09-08, FinOps) & Support Soutenance** — Compilation preuves Grafana/MLflow/Chaos, synthèse conformité et slides de soutenance. |

### 7.7 Registre des Risques Projet (3 Semaines) et Plans de Mitigation

| Risque | Probabilité | Impact | Stratégie de Mitigation Opérationnelle |
|---|---|---|---|
| **Saturation RAM locale (> 16 Go hôte)** lors de l'exécution simultanée d'Ollama + K8s | Élevée | Critique | Quantification stricte (`ONNX INT8`, `qwen2.5:3b Q4_K_M`), `OLLAMA_KEEP_ALIVE=5m`, utilisation de `FileBrowser` (64 MiB/tenant) au lieu de Nextcloud lourd, profil `make up-lite` disponible. |
| **Blocage inter-équipe entre Sprint 1 et Sprint 2** (dépendance S3/RMQ → DL) | Moyenne | Élevé | Contrats JSON CloudEvents et schémas de métriques figés dès **J3** (`CLIA-11`/`CLIA-14`) ; mocks RabbitMQ/Prometheus fournis pour développer M3 et M4 en parallèle dès S1. |
| **Hallucination LLM ou *Prompt Injection* sur démo RAG/Agentic** | Moyenne | Élevé | Filtrage strict `tenant_id` côté serveur, citations obligatoires vérifiées par grounding cosinus, `recursion_limit = 6` et validation humaine obligatoire sur toute action de mutation. |
| **Dépassement des 150 automation steps/mois Jira Free** | Faible | Modéré | Limitation stricte à 2 règles d'automatisation ciblées ; création de tickets FinOps limitée par cooldown (`1 ticket / tenant / 24h`). |
| **Panne réseau ou latence API externe le jour de la soutenance** | Moyenne | Élevé | Architecture **100 % offline-capable** (images Docker pré-pullées localement, Ollama local, MinIO local, Qdrant local) ; Cloudflare R2 et Jira Cloud sont démontrés en mode connecté avec fallback simulé documenté. |

---

## 8. Arborescence du Dépôt, Reproductibilité et Importation Jira

### 8.1 Structure Cible du Monorepo Git

```text
cloud-ia-minisaas/
├── Makefile                          # Orchestration 1-commande (make up, onboard, chaos, down)
├── README.md                         # Guide rapide d'installation et demonstration
├── CAHIER_DES_CHARGES_CLOUD_IA.md    # Present cahier des charges technique et fonctionnel
├── jira/
│   └── jira_backlog_3semaines.csv    # Backlog Scrum 3 semaines pret a l'import Jira Cloud Free
├── infra/
│   ├── k3d/cluster-config.yaml       # Cluster 1 server + 2 agents + mapping ports Traefik
│   ├── opentofu/
│   │   ├── main.tf                   # Socle plateforme + instanciation tenants
│   │   └── modules/tenant/           # Namespace, ResourceQuota, NetworkPolicy, MinIO bucket
│   ├── kyverno/                      # ClusterPolicies Zero-Trust & labels FinOps
│   └── helm/                         # Values allégées (Keycloak, MinIO, RabbitMQ, Qdrant, Prom)
├── services/
│   ├── api-gateway/                  # FastAPI + validation JWT Keycloak + endpoints RAG/FinOps
│   ├── dl-worker/                    # PyMuPDF, RapidOCR, OpenCLIP, DLP ONNX INT8, HITL
│   ├── rag-engine/                   # Chunking hierarchique, Qdrant Hybrid RRF, Reranker
│   ├── agentic-orchestrator/         # LangGraph StateGraph + serveur MCP + Guardrails OWASP
│   └── finops-ml/                    # Anomalies (IF/LOF/AE), Prevision J+30, Tiering S3 RFM
├── observability/
│   ├── prometheus/                   # Scrape configs, regles d'alerte Burn-Rate & Noisy Neighbor
│   ├── grafana/dashboards/           # 3 dashboards JSON provisionnes automatiquement
│   └── evidently/                    # Scripts de generation de rapports Data Drift HTML
├── tests/
│   ├── security/                     # Tests isolation reseau, Kyverno, RLS & cross-tenant RAG
│   └── chaos/                        # 5 scripts reproductibles pour les scenarios de soutenance
└── .github/workflows/ci.yml          # Lint, Trivy IaC/Container scan, pytest & checks PR
```

### 8.2 Commandes de Reproductibilité (`Makefile`)

**Prérequis poste local :** Docker Desktop / Engine `>= 24.0` (10–12 Go RAM alloués), `k3d >= 5.6`, `kubectl`, `helm >= 3.14`, `opentofu >= 1.7`, `python >= 3.11`, `ollama` (optionnel en natif ou conteneurisé).

```makefile
.PHONY: up onboard-tenant demo-chaos verify-isolation down

up: ## Demarre le cluster k3d, deploie le socle Zero-Trust, les 2 tenants initiaux, l'IA et Grafana
	k3d cluster create --config infra/k3d/cluster-config.yaml
	tofu -chdir=infra/opentofu init && tofu -chdir=infra/opentofu apply -auto-approve
	kubectl apply -f infra/kyverno/
	kubectl wait --for=condition=Ready pods --all -n platform-core --timeout=180s

onboard-tenant: ## Provisionne un nouveau tenant en < 120s (ex: make onboard-tenant TENANT=audit)
	tofu -chdir=infra/opentofu apply -auto-approve -var="extra_tenants=[\"$(TENANT)\"]"

verify-isolation: ## Execute la suite de tests Zero-Trust reseau, Kyverno et RAG cross-tenant
	pytest tests/security/ -v

demo-chaos: ## Lance les 5 scenarios de Chaos Engineering et FinOps Closed-Loop
	bash tests/chaos/run_all_scenarios.sh

down: ## Detruit proprement le cluster local et libere la RAM
	k3d cluster delete clia-minisaas
```

### 8.3 Procédure d'Importation du Backlog dans Jira Cloud Free

Le fichier prêt à l'emploi [jira_backlog_3semaines.csv](./jira_backlog_3semaines.csv) accompagne ce cahier des charges. Pour initialiser le projet Scrum en moins de 2 minutes dans **Jira Cloud Free** :

1. Créer un projet **Scrum** avec la clé `CLIA` dans votre site Atlassian Free.
2. Aller dans **Paramètres Jira (icône engrenage) → Système → Importation à partir d'un système externe → CSV** (ou depuis **Issues → Import issues from CSV**).
3. Sélectionner `jira_backlog_3semaines.csv`, encodage `UTF-8`, séparateur `,`.
4. Mapper les colonnes (`Issue Type`, `Summary`, `Description`, `Epic Name`, `Epic Link`, `Priority`, `Story Points`, `Sprint`, `Component`, `Labels`, `Owner Role` → champ personnalisé ou `Assignee`) puis valider l'import.
5. Activer le **Sprint 1** (durée : `1 week`) dans la vue **Backlog** et connecter le dépôt GitHub via **Apps → GitHub for Jira**.

### 8.4 Références Normatives et Documentation Officielle

- **Atlassian Jira Cloud Pricing (Free Plan)** : [https://www.atlassian.com/software/jira/pricing](https://www.atlassian.com/software/jira/pricing)
- **Cloudflare R2 Pricing (Free Tier & Zero Egress)** : [https://developers.cloudflare.com/r2/pricing/](https://developers.cloudflare.com/r2/pricing/)
- **Qdrant Vector Search Pricing (OSS & Cloud Free Tier)** : [https://qdrant.tech/pricing/](https://qdrant.tech/pricing/)
- **FinOps Foundation — FOCUS Specification** : [https://focus.finops.org/](https://focus.finops.org/)
- **NIST SP 800-207 — Zero Trust Architecture** : [https://csrc.nist.gov/publications/detail/sp/800-207/final](https://csrc.nist.gov/publications/detail/sp/800-207/final)
- **OWASP Top 10 for LLM & Agentic Applications** : [https://genai.owasp.org/](https://genai.owasp.org/)
- **CNCF Cloud Native Landscape & OpenCost** : [https://www.opencost.io/](https://www.opencost.io/)
- **Loi marocaine n° 09-08 relative à la protection des personnes physiques à l'égard du traitement des données à caractère personnel (CNDP)** : [https://www.cndp.ma/](https://www.cndp.ma/)
