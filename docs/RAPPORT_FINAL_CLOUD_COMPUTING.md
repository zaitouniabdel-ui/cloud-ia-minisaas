# Rapport Final de Mini-Projet — Cloud Computing

## Migration et Déploiement Cloud-Native d'une Plateforme Collaborative Multi-Locataires (Mini-SaaS) Augmentée par l'IA et Gouvernance FinOps Prédictive (`CLIA`)

| Champ | Information |
|---|---|
| **Module** | Cloud Computing — Semestre 3 |
| **Intitulé du projet** | Plateforme Collaborative Multi-Locataires (`CLIA Mini-SaaS`) : Architecture Cloud-Native, Stockage Objet Sécurisé, IA (ML, DL, Agentic) et Gouvernance FinOps Prédictive |
| **Équipe projet** | 4 étudiants (`M1`, `M2`, `M3`, `M4`) |
| **Dépôt GitHub (Public)** | [zaitouniabdel-ui/cloud-ia-minisaas](https://github.com/zaitouniabdel-ui/cloud-ia-minisaas) |
| **Suivi Agile Jira Cloud** | [abdelilah-zaitouni.atlassian.net (`CLIA`)](https://abdelilah-zaitouni.atlassian.net/jira/software/c/projects/CLIA/summary) — `32/32` tickets `Done` (`100 %`) |
| **Budget constaté** | **0,00 € / 0,00 MAD** (100 % Open-Source & Free Tiers vérifiés) |
| **Version & Date** | Version Finale `1.0` — 14 décembre 2026 |

---

## Sommaire

1. [Introduction et problématique](#1-introduction-et-problématique)
2. [Objectifs du projet](#2-objectifs-du-projet)
3. [Présentation des concepts Cloud Computing et technologies utilisées](#3-présentation-des-concepts-cloud-computing-et-technologies-utilisées)
4. [Conception et architecture de la solution](#4-conception-et-architecture-de-la-solution)
5. [Description de la réalisation et des choix techniques](#5-description-de-la-réalisation-et-des-choix-techniques)
6. [Tests, résultats et analyse](#6-tests-résultats-et-analyse)
7. [Difficultés rencontrées, analyse critique et limites](#7-difficultés-rencontrées-analyse-critique-et-limites)
8. [Conclusion générale](#8-conclusion-générale)

---

## 1. Introduction et problématique

L'adoption du Cloud Computing par les organisations repose souvent, dans une première phase, sur une migration *Lift-and-Shift* (**Rehost**) consistant à déplacer une application monolithique existante vers des machines virtuelles sans refonte architecturale. Cette approche reproduit dans le Cloud les limites structurelles des systèmes hérités : couplage fort au système de fichiers POSIX local, absence d'isolation fine entre départements ou clients (*tenants*), vulnérabilité à l'effet *Noisy Neighbor* (un locataire saturant les ressources partagées), sous-exploitation des volumes documentaires et dérive incontrôlée des coûts d'infrastructure.

La problématique centrale de ce mini-projet est la suivante :

> **Comment concevoir, déployer et gouverner une plateforme collaborative multi-locataires (Mini-SaaS) Cloud-Native, reproductible à coût financier nul (`0 €`) sur un poste étudiant tout en étant portable vers le Cloud public, garantissant une isolation *Zero-Trust* stricte entre locataires, la conformité RGPD / Loi marocaine n° 09-08 et une optimisation prédictive des ressources (FinOps) assistée par l'IA ?**

Pour y répondre, notre équipe a conçu et mis en œuvre **CLIA Mini-SaaS** selon une stratégie **Replatform + Refactor Cloud-Native** : séparation du plan de contrôle mutualisé et des espaces locataires isolés, stockage objet S3, bus événementiel asynchrone, gouvernance *Policy-as-Code*, observabilité Prometheus/Grafana et intégration d'une chaîne IA tri-modale (Machine Learning FinOps, Deep Learning/RAG sécurisé et IA Agentique gouvernée par validation humaine).

---

## 2. Objectifs du projet

Le projet poursuit quatre objectifs principaux, déclinés en indicateurs mesurables (**KPI / SLO**) vérifiés tout au long de la réalisation :

1. **Concevoir une architecture Cloud-Native multi-locataires reproductible :** provisionnement déclaratif par *Infrastructure as Code* (`OpenTofu` + `Helm`) sur un cluster Kubernetes local multi-nœuds (`k3d`), calibré sous un budget strict de **12 Go de RAM** et portable sans modification applicative vers des offres Cloud gratuites.
2. **Garantir une isolation *Zero-Trust* et la conformité réglementaire (RGPD / Loi 09-08) :** défense en profondeur sur cinq couches (réseau `NetworkPolicy`, admission `Kyverno`, identité OIDC `Keycloak`, base `PostgreSQL 16 FORCE RLS`, partitionnement vectoriel `Qdrant`) complétée par un scanner DLP des données personnelles sensibles (CIN, IBAN marocain, cartes bancaires).
3. **Intégrer l'IA et le FinOps prédictif au cycle de vie Cloud :** détection d'anomalies *Noisy Neighbor*, prévision de consommation à J+30, *Right-Sizing* Kubernetes, classification prédictive des classes de stockage S3 (Hot/Warm/Cold) et orchestration d'agents sous contrôle humain (*Human-in-the-Loop*).
4. **Démontrer la solution par la pratique :** déploiement réel sur Kubernetes, pipeline CI/CD DevSecOps automatisé (`GitHub Actions` + `Trivy`), suite de tests E2E et scénarios de *Chaos Engineering*.

| Domaine | Indicateur (KPI / SLO) | Cible Initiale | Résultat Mesuré | Statut |
|---|---|---:|---:|---|
| **Empreinte Cloud Locale** | RAM réelle du cluster Kubernetes 3 nœuds (`24` pods) | `<= 12.0 GiB` | **`3.01`–`4.10 GiB`** (`kubectl top nodes`) | **Atteint** |
| **Isolation Réseau L3/L4** | Flux cross-tenant `tenant-finance` → `tenant-tech` en live | `0` fuite | **Bloqué en direct** (`Connection refused`) | **Atteint** |
| **Isolation Base SQL** | Accès croisé sous `PostgreSQL 16 FORCE RLS` en live | `0` ligne | `finance: 1` / **`tech: 0` ligne** | **Atteint** |
| **Admission *Zero-Trust*** | Rejet pod non conforme (`:latest`, root, sans labels) | `100 %` bloqué | **Bloqué en live** par 3 `ClusterPolicy` Kyverno | **Atteint** |
| **Qualité & Sécurité CI/CD** | Tests unitaires/E2E, Ruff, OpenTofu, Trivy `CRITICAL/HIGH` | `100 %` / `0 CVE` | **`33 / 33 OK`**, **`0` CVE**, `16+` runs CI verts | **Atteint** |
| **ML Anti-*Noisy Neighbor*** | Meilleur F1-Score parmi 3 modèles (`IF`, `LOF`, `Autoencoder`) | `>= 0.88` | **`0.9231`** (`PR-AUC = 1.0000`, `0.246 ms`) | **Dépassé** |
| **ML FinOps J+30 & S3** | Erreur `MAPE` prévision & économie Tiering S3 (RFM) | `<= 15 %` / `>= 25 %` | **`3.72 %` MAPE** / **`-32.63 %`** (`AUC = 0.905`) | **Dépassé** |
| **DL ONNX INT8 & Chaos** | Réduction poids RAM / accélération P95 / perte messages DLQ | `-40 %` / `>= 1.8x` / `0 %` | **`-74.74 %`** / **`2.04x`** / **`0.0 %` perte (5/5 PASS)** | **Dépassé** |
| **Coût Financier Total** | Dépense Cloud, licences et outils Agile | `0.00 €` | **`0.00 €`** (100 % OSS & Free Tiers) | **Atteint** |

---

## 3. Présentation des concepts Cloud Computing et technologies utilisées

### 3.1 Concepts fondamentaux du Cloud Computing mobilisés

Le projet met en pratique les piliers structurants de l'ingénierie Cloud moderne :

- **Modèles de service (`IaaS` / `CaaS` / `PaaS` / `SaaS`) :** le socle Docker/WSL2 émule la couche matérielle virtualisée ; `k3d` (`k3s` certifié CNCF) fournit une couche **CaaS** (*Container-as-a-Service*) ; `PostgreSQL`, `MinIO`, `RabbitMQ`, `Keycloak` et `Qdrant` composent les services managés **PaaS** de données ; enfin, chaque locataire dispose de son portail collaboratif isolé **SaaS** (`FileBrowser` + API IA).
- **Modèle de déploiement hybride « *Local-First, Cloud-Portable* » :** plutôt que de dépendre d'un fournisseur propriétaire payant, la plateforme utilise exclusivement des API ouvertes standards (Kubernetes, S3, OIDC, AMQP, PromQL). Les mêmes manifests `OpenTofu` et `Helm` peuvent cibler un cluster local `k3d` ou des offres gratuites Cloud (Oracle Cloud OKE Always Free, Cloudflare R2 Free, Qdrant Cloud Free).
- **Architecture Multi-Tenant hybride (*Bridge-Silo*) :** entre le modèle *Silo* pur (1 cluster par client, trop coûteux) et le modèle *Pool* pur (risque élevé de fuite de données), CLIA retient un compromis *Bridge-Silo* : un plan de contrôle mutualisé, mais un cloisonnement strict par locataire dans chaque couche (`Namespace`, `NetworkPolicy`, `ResourceQuota`, `Bucket S3`, groupe `OIDC`, `FORCE RLS` SQL et filtre `is_tenant` Qdrant).
- ***Infrastructure as Code* (IaC) & *Policy-as-Code* :** l'état cible de l'infrastructure est versionné dans Git (`OpenTofu`, `Helm`), garantissant reproductibilité et idempotence, tandis que `Kyverno` applique automatiquement les règles de sécurité et de gouvernance dès l'admission des pods.
- **Sécurité *Zero-Trust* (NIST SP 800-207) :** aucun flux réseau, aucun pod ni aucun appel d'outil IA n'est présumé fiable par défaut ; l'identité `tenant_id` est systématiquement vérifiée côté serveur depuis un jeton JWT signé.
- **Observabilité & FinOps (`FOCUS`) :** les métriques techniques (`cAdvisor`, `kube-state-metrics`) étiquetées par `finops.cloud/tenant` et `finops.cloud/cost-center` sont traduites en coûts virtuels par locataire (`OpenCost` + règles PromQL) afin de piloter le *Right-Sizing* et le tiering S3.
- **Découplage asynchrone & Résilience :** les traitements lourds (extraction documentaire, DLP, anomalies) transitent par `RabbitMQ` avec *Dead Letter Exchange/Queue* (`clia.dlq`) afin de tolérer les pannes sans perte de message.

### 3.2 Stack technologique retenue (100 % Open-Source / 0 €)

| Couche | Technologie Retenue | Licence | Rôle dans la Plateforme | Alternative Cloud Free Portable |
|---|---|---|---|---|
| **Orchestration CaaS** | `k3d v5.9.0` (`k3s v1.31.4`) | Apache-2.0 | Cluster Kubernetes 3 nœuds (1 server + 2 agents) + Traefik Ingress | Oracle Cloud OKE Always Free |
| **IaC & Packaging** | `OpenTofu v1.13` + `Helm v4.3` | MPL-2.0 / Apache-2.0 | Provisioning déclaratif des namespaces, quotas, réseaux et services | Identique (providers K8s/Helm) |
| **Policy-as-Code** | `Kyverno 3.3.7` | Apache-2.0 | Admission webhook *Zero-Trust* (`Enforce` sur 3 `ClusterPolicy`) | Identique sur tout cluster K8s |
| **Identité & SSO** | `Keycloak 26.0.7` (OIDC) | Apache-2.0 | Authentification OIDC/PKCE, claims `tenant_id` et `cost_center` | Auth0 Free Tier |
| **Application SaaS** | `FileBrowser v2.32.0` + `FastAPI` | Apache-2.0 / MIT | Portail collaboratif par locataire (`~64 Mi` req) + API Gateway Section 5.4 | Déploiement identique |
| **Stockage Objet S3** | `MinIO` (`bitnamilegacy`) | AGPL-3.0 | Buckets isolés Hot/Warm/Cold/Quarantine, ILM et sync DR R2 | Cloudflare R2 Free (`10 Go`, `0 \$` egress) |
| **Bus Événementiel** | `RabbitMQ 4.0.5` (AMQP + DLQ) | MPL-2.0 | Exchange `clia.events`, 4 files métier + `clia.dlq` quorum | CloudAMQP Little Lemur Free |
| **Bases de Données** | `PostgreSQL 16.6` (`FORCE RLS`) + `Qdrant v1.13.2` | PostgreSQL / Apache-2.0 | Métadonnées isolées par RLS + recherche vectorielle hybride `is_tenant` | Neon/Supabase Free + Qdrant Cloud Free |
| **IA (ML / DL / Agentic)** | `scikit-learn`, `NumPy/SciPy`, `ONNX INT8`, `LangGraph/MCP` | BSD / MIT | Anti-*Noisy Neighbor*, Forecast J+30, S3 RFM, DLP 09-08, RAG, HITL | Containers Python CPU portables |
| **Observabilité & FinOps** | `Prometheus`, `Grafana v13.3`, `OpenCost 1.121.5`, Drift KS/PSI | Apache-2.0 | Télémétrie, attribution des coûts FOCUS, 3 dashboards CLIA, Data Drift | Grafana Cloud Free Tier |
| **DevSecOps & Agile** | `GitHub Actions`, `Trivy v0.36.0`, `Ruff`, `Codespaces`, `Jira Free` | Free Public | CI 5 jobs, scan IaC/Docker `0 CVE`, devcontainer 1-clic, Scrum `CLIA` | — |

---

## 4. Conception et architecture de la solution

### 4.1 Architecture globale en 7 couches

L'architecture est structurée en sept couches logiques découplées, déployées dans des namespaces Kubernetes dédiés (`platform-core`, `platform-data`, `ai-platform`, `finops-ml`, `monitoring`, `kyverno`, `tenant-finance`, `tenant-tech`).

```mermaid
flowchart TB
    subgraph L1["Couche 1-2 — Locataires, Edge & Zero-Trust"]
        U1["Locataire Finance<br/>tenant-finance.localtest.me<br/>(FileBrowser 64Mi)"]
        U2["Locataire Tech<br/>tenant-tech.localtest.me<br/>(FileBrowser 64Mi)"]
        KC["Keycloak 26 SSO<br/>OIDC JWT (tenant_id, cost_center)"]
        TR["Traefik Ingress + API Gateway FastAPI<br/>api.localtest.me/docs (Alpine 0 CVE)"]
        KY["Kyverno Admission Controller<br/>3 ClusterPolicies en mode Enforce"]
    end

    subgraph L2["Couche 3-4 — Stockage Objet, Bus & Données Isolées"]
        MN["MinIO S3 + ILM<br/>Hot / Warm / Cold / Quarantine<br/>(+ script DR Cloudflare R2)"]
        RMQ["RabbitMQ 4.0.5<br/>clia.events + 4 files + clia.dlq"]
        PG["PostgreSQL 16.6<br/>ENABLE + FORCE RLS (pgaudit)"]
        QD["Qdrant Vector DB<br/>INT8 + m=0 / is_tenant=True"]
    end

    subgraph L3["Couche 5-6 — Intelligence Artificielle Tri-Modale"]
        DL["Worker DL ONNX INT8 & DLP<br/>RGPD / Loi 09-08 (CIN, IBAN MA)"]
        ML["Moteur ML FinOps<br/>Autoencoder + Forecast J+30 + S3 RFM"]
        AG["Orchestrateur Agentic MCP<br/>StateGraph <=6 + PromptShield + Porte HITL"]
    end

    subgraph L4["Couche 7 — Observabilité, FinOps, IaC & Gouvernance"]
        OBS["Prometheus + OpenCost + Grafana<br/>3 Dashboards CLIA + Drift KS/PSI"]
        GOV["OpenTofu + GitHub Actions CI + Jira CLIA<br/>17 ressources K8s · Trivy 0 CVE · 32/32 Done"]
    end

    U1 --> TR
    U2 --> TR
    KC -.->|"JWT RS256"| TR
    KY -.->|"Contrôle Admission"| L1
    TR --> MN
    TR --> PG
    TR --> AG
    MN -->|"AMQP doc.uploaded"| RMQ
    RMQ --> DL
    DL -->|"Quarantaine C3"| MN
    DL --> PG
    DL --> QD
    QD --> AG
    OBS --> ML
    ML -->|"Anomalies / ILM"| RMQ
    ML --> AG
    AG -->|"Approbation HITL"| GOV
```

*Figure 1 — Architecture Cloud-Native globale en 7 couches de la plateforme CLIA Mini-SaaS.*

### 4.2 Flux End-to-End sécurisé (Ingestion, DLP, RAG et Boucle FinOps HITL)

```mermaid
sequenceDiagram
    participant T as Locataire (JWT OIDC)
    participant GW as API Gateway (FastAPI)
    participant DLP as DL ONNX INT8 / DLP 09-08
    participant S3 as MinIO S3 & RabbitMQ DLQ
    participant DB as PostgreSQL RLS & Qdrant
    participant AG as Agent MCP + Porte HITL

    T->>GW: POST /api/v1/documents/ingest (Bearer JWT tenant_id=finance)
    GW->>DLP: Extraction + Scan PII (CIN, IBAN MA 28 car., Luhn)
    alt PII Critique détectée (Classe C3)
        DLP->>S3: Bascule bucket tenant-finance-quarantine + CloudEvent dl.hitl.review
        DLP-->>GW: Statut QUARANTINED (exclu de l'index RAG)
    else Document sain (C0-C2)
        DLP->>DB: Insert sous FORCE RLS + Indexation Qdrant (is_tenant=True)
        DLP-->>GW: Statut INDEX_RAG
    end
    T->>GW: POST /api/v1/rag/query (PromptShield OWASP LLM01)
    GW->>AG: Outil MCP rag_search (tenant_id vérifié serveur)
    AG->>DB: Fusion Hybride Dense + BM25 (RRF k=60, quarantined=False)
    DB-->>T: Réponse sourcée [fichier#page] — 0 fuite cross-tenant
    T->>GW: POST /api/v1/finops/recommendations/propose
    GW->>AG: Pause obligatoire WAITING_APPROVAL (0 mutation autonome)
    T->>GW: POST /api/v1/finops/recommendations/approve (Role finops_admin)
    AG-->>S3: CloudEvent finops.action + Diff OpenTofu + Pont Jira (cooldown 24h)
```

*Figure 2 — Séquence End-to-End : ingestion documentaire DLP, RAG isolé et boucle agentique FinOps sous porte HITL.*

Pour faciliter l'exploration visuelle des flux en soutenance, un **studio interactif 3D autonome** ([workflow-3d-e2e.html](./workflow-3d-e2e.html)) anime ces 5 scénarios End-to-End à travers les 14 composants de la plateforme :

![Panorama 3D End-to-End de l'architecture CLIA Mini-SaaS](./assets/01-workflow-3d-panorama.png)

*Figure 3 — Studio interactif 3D End-to-End (Panorama complet des 7 couches et flux animés).*

### 4.3 Décisions d'architecture clés (ADR)

| ID | Décision Retenue | Alternative Écartée | Justification |
|---|---|---|---|
| **ADR-01** | `k3d` (`k3s`) + `OpenTofu` + `Helm` | AWS EKS / GKE (~73 \$/mois) ou Docker Compose seul | Offre les vraies primitives Kubernetes (`NetworkPolicy`, `ResourceQuota`, `Kyverno`) à `0 €` hors-ligne. |
| **ADR-02** | Multi-Tenancy hybride *Bridge-Silo* | Silo 1 cluster/tenant ou Pool sans RLS | Équilibre entre empreinte RAM (`<= 12 Go`) et cloisonnement strict vérifié sur 5 couches. |
| **ADR-03** | `FileBrowser v2.32.0` (`64 Mi` req) par locataire | Nextcloud + Collabora (`> 3 Go`/tenant) | Permet d'exécuter plusieurs locataires isolés en parallèle sur un poste étudiant 16 Go. |
| **ADR-04** | Quantification `ONNX INT8` & moteurs déterministes en CI | Inférence FP32 lourde / API cloud payante | Réduit la mémoire de `-74,74 %` et permet une CI complète en `~1 min 20 s` sans GPU. |
| **ADR-05** | Orchestrateur borné (`recursion_limit=6`) + Porte HITL | Agent autonome écrivant sans validation | Empêche toute boucle infinie et toute modification d'infrastructure non approuvée. |
| **ADR-06** | Taxonomie FinOps `FOCUS` + `OpenCost` | Métriques brutes CPU/RAM sans coûts | Convertit la télémétrie Kubernetes en indicateurs financiers (`USD/h`, gaspillage idle, J+30). |

---

## 5. Description de la réalisation et des choix techniques

### 5.1 Étapes chronologiques de mise en œuvre

La réalisation a été structurée en trois Sprints Scrum (`CLIA-1` à `CLIA-32`, `106 Story Points` sur Jira Cloud) suivis d'une phase de déploiement live `k3d` et de durcissement :

1. **Cluster Kubernetes `k3d` ([cluster-config.yaml](../infra/k3d/cluster-config.yaml)) :** création d'un cluster `clia-minisaas` composé d'un nœud control-plane (`server-0`) et de deux nœuds workers (`agent-0`, `agent-1`) sous `rancher/k3s:v1.31.4-k3s1`, avec routage Traefik sur les ports `80`/`443` (`*.localtest.me`) et seuils d'éviction kubelet protecteurs.
2. **Provisioning déclaratif multi-tenant OpenTofu ([infra/opentofu/](../infra/opentofu/)) :** exécution de `tofu init` et `tofu apply` créant **17 ressources Kubernetes** : les 5 namespaces plateforme (`platform-core`, `platform-data`, `ai-platform`, `finops-ml`, `monitoring`) et les 2 locataires isolés (`tenant-finance`, `tenant-tech`), chacun doté d'un `ResourceQuota`, d'un `LimitRange`, d'un `ServiceAccount`, d'un `ConfigMap` et d'une `NetworkPolicy` Default-Deny (`zero-trust-tenant-isolation`).
3. **Gouvernance *Policy-as-Code* Kyverno ([infra/kyverno/](../infra/kyverno/)) :** déploiement de `Kyverno 3.3.7` en profil mono-réplica et application de 3 `ClusterPolicy` en mode **`Enforce`** (`clia-require-finops-labels`, `clia-require-nonroot-and-limits`, `clia-disallow-latest-tag`).
4. **Déploiement du socle de données & d'observabilité Helm ([infra/helm/](../infra/helm/)) :** génération aléatoire des secrets Kubernetes (zéro mot de passe en dur dans Git), montage du schéma `01_schema_rls.sql`, des définitions `RabbitMQ` et des 3 dashboards `Grafana` (`ConfigMap` étiqueté `grafana_dashboard=1`), puis déploiement idempotent de `kube-prometheus-stack`, `PostgreSQL 16`, `Keycloak 26`, `RabbitMQ 4.0.5`, `MinIO`, `Qdrant` et `OpenCost` (`install-platform.sh`).
5. **Déploiement applicatif multi-tenant & API Gateway :** construction de l'image multi-stage non-root `clia/api-gateway:1.0.0` (`python:3.13-alpine`, UID `10001`, `38 Mi` RAM), import dans `k3d`, déploiement dans `ai-platform` (`api-gateway-k8s.yaml`) et déploiement des deux portails collaboratifs `FileBrowser` isolés (`tenant-filebrowser-template.yaml` et `tenant-tech-filebrowser.yaml`).
6. **Implémentation des piliers IA & Contrats :**
   - **ML FinOps ([services/finops-ml/](../services/finops-ml/)) :** générateur de données 60 jours (`2 880` points horaires + `400` objets S3 RFM), benchmark comparatif de 3 modèles anti-*Noisy Neighbor*, prévision J+30 avec diff OpenTofu `P95 × 1.20` et classifieur `HistGradientBoostingClassifier` de tiering S3.
   - **DL, DLP & RAG Hybride ([services/dl-rag/](../services/dl-rag/)) :** scanner PII RGPD / Loi 09-08 (`CIN`, `IBAN MA` 28 car., Luhn, `redact_pii`, quarantaine), benchmark de quantification `ONNX INT8`, routage HITL par entropie de Shannon, et recherche hybride Dense + BM25 (`RRF k=60`) filtrée par `tenant_id` et `quarantined=False`.
   - **IA Agentique Gouvernée ([services/agentic-orchestrator/](../services/agentic-orchestrator/)) :** orchestrateur borné (`recursion_limit=6`), `PromptShield` (OWASP LLM01), registre d'outils MCP à vérification serveur du `tenant_id` (OWASP LLM06), porte HITL obligatoire et pont Jira REST v3 protégé par un cooldown de 24 h.
7. **DevSecOps CI/CD & Partage Équipe :** pipeline 5 jobs [.github/workflows/ci.yml](../.github/workflows/ci.yml) (`Ruff`, `33` tests + smoke-tests IA/Chaos, `tofu validate`, `Trivy v0.36.0`, build + smoke test HTTP live du conteneur Docker) et environnement 1-clic **GitHub Codespaces** ([.devcontainer/devcontainer.json](../.devcontainer/devcontainer.json) + [.vscode/tasks.json](../.vscode/tasks.json)).

### 5.2 Transparence sur le périmètre « Live Kubernetes » vs « Déterministe Python/CI »

Par souci de rigueur scientifique, le tableau suivant distingue clairement ce qui tourne en tant que pods réels dans le cluster `k3d` de ce qui s'exécute via des moteurs Python déterministes :

| Couche | Mode d'Exécution Réel Actuel | Justification |
|---|---|---|
| **Infra K8s, Isolation, Données & Observabilité** (`k3d`, `OpenTofu`, `Kyverno`, `PostgreSQL 16 RLS`, `Keycloak 26`, `MinIO`, `RabbitMQ DLQ`, `Qdrant`, `Prometheus`, `Grafana`, `OpenCost`, `FileBrowser` ×2, `API Gateway` Swagger/santé) | **100 % Live dans `k3d`** (`24` pods actifs, `3.01`–`4.10 GiB` RAM mesurés) | Démonstration réelle de bout en bout sur un cluster Kubernetes fonctionnel. |
| **Pipelines IA/ML/DL/RAG/Agentic & Chaos** (`services/finops-ml`, `services/dl-rag`, `services/agentic-orchestrator`, `local_server.py`, `tests/chaos/`) | **Exécution Python réelle (`numpy`/`scipy`/`pandas`/`scikit-learn`) en mémoire / CI & `local_server.py`** (données synthétiques 60 j, sans téléchargement de plusieurs Go de poids Ollama/OpenCLIP) | Maintient l'empreinte du pod API Gateway à `38 Mi`, exécute la CI complète en `~1m 20s` à `0 €` et garantit la reproductibilité exacte des benchmarks. |
| **Cibles Cloud externes** (Oracle OKE, Cloudflare R2, Qdrant Cloud) | **Scripts et manifests portables prêts** (`sync-cloudflare-r2.sh`, `init_collection.py`, OpenTofu), non provisionnés sur comptes tiers | Respect strict de la contrainte `0 €` sans carte bancaire. |

---

## 6. Tests, résultats et analyse

### 6.1 Preuves d'exécution réelles sur le cluster Kubernetes `k3d`

Toutes les vérifications ci-dessous ont été exécutées en direct sur le cluster `clia-minisaas` (`k3s v1.31.4`, 3 nœuds `Ready`, `24` pods workloads actifs) :

| Test Live Exécuté | Protocole de Test | Résultat Observé | Analyse |
|---|---|---|---|
| **Isolation Réseau L3/L4 (`NetworkPolicy`)** | Sonde conforme `netpol-probe-finance` dans `tenant-finance` interrogeant `filebrowser-saas.tenant-finance` puis `filebrowser-saas.tenant-tech` | Intra-tenant : `{"status":"OK"}` (**ALLOWED**)<br>Cross-tenant : `Connection refused` (**BLOCKED**) | Preuve directe que le contrôleur `kube-router` de `k3s` applique la `NetworkPolicy` Default-Deny provisionnée par OpenTofu. |
| **Admission *Zero-Trust* (`Kyverno Enforce`)** | `kubectl run rogue-pod -n tenant-finance --image=nginx:latest --dry-run=server` | **Refusé en direct** par `validate.kyverno.svc-fail` sur les 3 `ClusterPolicy` simultanément | Bloque en amont toute dérive de sécurité (root, tag mutable, absence de tags FinOps). |
| **Isolation SQL (`PostgreSQL 16 FORCE RLS`)** | Insertion d'un document sous `app.current_tenant='finance'`, puis `SELECT count(*)` sous `'finance'` puis `'tech'` | `AS_FINANCE_VISIBLE_ROWS = 1`<br>**`AS_TECH_CROSS_TENANT_ROWS = 0`** | Garantit l'isolation au niveau du moteur SGBD même en cas d'erreur applicative. |
| **Bus & Tolérance aux Pannes (`RabbitMQ 4.0.5`)** | `rabbitmqctl list_queues` dans `platform-data/rabbitmq-0` | 5 files actives chargées : `dl.ingest`, `dl.hitl.review`, `finops.anomalies`, `finops.actions`, `clia.dlq` | Topologie asynchrone avec *Dead Letter Queue* opérationnelle dès le démarrage. |
| **Portails Web & Ingress Traefik** | Vérification navigateur sur les 5 hôtes `*.localtest.me` | `tenant-finance.localtest.me`, `tenant-tech.localtest.me`, `api.localtest.me/docs`, `grafana.localtest.me`, `auth.localtest.me/auth/admin/` tous **`200 OK`** | Routage L7 multi-tenant fonctionnel pour 2 locataires simultanés et 3 interfaces plateforme. |
| **Empreinte Mémoire FinOps** | `kubectl top nodes` sur les 3 nœuds | `server-0`: `1705`–`2122 Mi`, `agent-1`: `890`–`1427 Mi`, `agent-0`: `487`–`649 Mi` (**`3.01`–`4.10 GiB` total**) | Largement inférieur au plafond local de `12 GiB` (`~66 %` de marge disponible). |

![Dashboard Grafana CLIA 01 live dans k3d](./assets/02-grafana-clia01-live.png)

*Figure 4 — Dashboard Grafana `CLIA 01` auto-provisionné dans `k3d`, affichant les métriques temps réel de `tenant-finance` (`0.1000` vCPU idle, projection `\$0.0149`).*

### 6.2 Benchmarks ML FinOps, Deep Learning ONNX INT8 et Data Drift

#### Benchmark anti-*Noisy Neighbor* (`2 880` points horaires multi-tenants, `24` anomalies injectées)

| Modèle Évalué | Precision | Recall | F1-Score | PR-AUC | FPR | Latence (1 008 pts) | Décision |
|---|---:|---:|---:|---:|---:|---:|---|
| `Isolation Forest` (`n=200`) | `0.4000` | `0.6667` | `0.5000` | `0.7218` | `2.44 %` | `38.396 ms` | Écarté |
| `LOF` (`novelty=True`, `k=25`) | `0.5854` | `1.0000` | `0.7385` | `1.0000` | `1.73 %` | `16.072 ms` | Challenger |
| **`Autoencoder ONNX`** (`6→4→2→4→6`, P99.5) | **`0.8571`** | **`1.0000`** | **`0.9231`** | **`1.0000`** | **`0.41 %`** | **`0.246 ms`** | **Promu** |

**Analyse :** l'autoencodeur surpasse nettement les approches basées sur la densité/arbres car les incidents *Noisy Neighbor* se manifestent par une rupture conjointe de corrélation entre throttling CPU, consommation RAM et rafales S3. Son inférence (`0.246 ms`) est `65×` plus rapide que LOF tout en maintenant les faux positifs sous `0.5 %`.

#### Prévision FinOps J+30, *Right-Sizing* et Tiering S3 ML

- **Prévision budgétaire J+30 :** erreur `MAPE` moyenne de **`3.72 %`** (`finance: 3.18 %`, `tech: 4.26 %`, cible `<= 15 %`), identifiant un gaspillage idle cumulé de `16.32 \$` sur 30 jours et générant des diffs OpenTofu (`P95 × 1.20`) économisant `3.90 \$/mois` sur la base simulée.
- **Tiering S3 prédictif (`400` objets, `5.18 Go`) :** le modèle `HistGradientBoostingClassifier` atteint un **`ROC-AUC` de `0.9050`** (Brier Score `0.1329`), reclassant `41` objets en *Warm* et `87` en *Cold*, soit **`-32.63 %` d'économie mensuelle** (`0.11910 \$` → `0.08024 \$`).
- **Quantification Deep Learning `FP32` → `ONNX INT8` :** réduction de **`-74.74 %`** de la taille des poids (`1 552 Ko` → `392 Ko`), accélération **`2.04×`** de la latence CPU P95 (`49.77 ms` → `24.38 ms`) et fidélité cosinus de **`0.99988`** (perte `< 0.012 %`).
- **Détection de Data Drift (KS + PSI) :** sur la dérive organique J1–J30 vs J31–J60, 5 features restent `STABLE` (`PSI < 0.025`) et `hourly_cost_usd` signale une dérive `MODERATE` (`PSI = 0.0814`) ; lors d'une injection de dérive sévère (`+90 %`), le drapeau `dataset_drift_detected` bascule bien à `True`.

### 6.3 Tests automatisés (`33/33`), Chaos Engineering (`5/5`) et gouvernance CI/Jira

- **Suite automatisée (`python -m unittest discover -s tests -p "test_*.py" -v`) :** **33/33 tests `OK`** incluant les contrats IaC/Helm/Kyverno/RLS/Codespaces, les 3 piliers IA, et **3 tests E2E HTTP live** sur tous les endpoints REST Section 5.4 (rejet `401` sans JWT, blocage `403` cross-tenant et *Prompt Injection*, quarantaine PII, approbation HITL).
- **5 scénarios de Chaos Engineering (`tests/chaos/run_all_scenarios.py`) :** **5/5 `PASS`** — S1 (Onboarding & Zero-Trust), S2 (DLP CIN/IBAN → Quarantaine + HITL), S3 (RAG isolé + blocage OWASP LLM01), S4 (Panne worker → `5/5` messages préservés dans `clia.dlq`, `0.0 %` perte), S5 (*Noisy Neighbor* → Agent FinOps → blocage auto-approbation non-admin → validation admin + ticket Jira).
- **CI/CD GitHub Actions & Jira Cloud :** **`16+` runs CI consécutifs verts** (lint `Ruff`, 33 tests, `tofu validate`, `Trivy v0.36.0` `0 CVE`, build + **démarrage réel du conteneur Docker FastAPI et probes HTTP `curl` en ligne**) synchronisés avec **Jira Cloud `CLIA` (`32/32 Done`, 3 Sprints clôturés)**.

![Pipeline CI/CD GitHub Actions vert](./assets/03-github-actions-ci-green.png)

*Figure 5 — Pipeline CI/CD GitHub Actions (Lint, 33 tests, OpenTofu, Trivy et build/smoke test HTTP Docker live).*

![Récapitulatif Jira Cloud CLIA 32/32 Done](./assets/04-jira-clia-32-done.png)

*Figure 6 — Gouvernance Agile Jira Cloud (`CLIA`) : 32/32 tickets clôturés (`100 %`) sur 3 Sprints.*

---

## 7. Difficultés rencontrées, analyse critique et limites

### 7.1 Difficultés techniques rencontrées et solutions apportées

La mise en œuvre réelle sur Kubernetes et en CI/CD a soulevé **six difficultés concrètes d'ingénierie Cloud** qui ont nécessité un diagnostic méthodique :

| # | Difficulté Rencontrée | Cause Racine Diagnostiquée | Solution Technique Appliquée |
|---|---|---|---|
| **1** | **Échec du scan CI `Trivy` et CVE dans l'image Docker** | Révocation des tags flottants `aquasecurity/trivy-action@0.29.0` (incident supply-chain mars 2026) et CVE OS/pip dans `python:3.11-slim`. | Épinglage sur le SHA immuable `v0.36.0` (`a9c7b0f...`) + refonte vers un build multi-stage `python:3.13-alpine` patché, purgé de `pip`/`setuptools` et exécuté en `USER 10001` → **`0 CVE CRITICAL/HIGH`**. |
| **2** | **Connexion `kubectl` / `OpenTofu` refusée sous Windows + `k3d`** | `k3d` écrivait `https://host.docker.internal:52280` dans `~/.kube/config`, résolu vers une ancienne IP LAN (`192.168.1.2`) au lieu de la boucle locale. | Redirection du contexte sur `https://127.0.0.1:52280` (présent dans le SAN TLS de `k3s`), rétablissant instantanément `kubectl` et `tofu apply`. |
| **3** | **Rejets stricts `Helm 4` (*Server-Side Apply*)** | `Helm v4.3.2` valide strictement les schémas OpenAPI Kubernetes 1.31 : doublons de variables d'environnement (`MINIO_PROMETHEUS_AUTH_TYPE`, `KC_HEALTH_ENABLED`, `KC_CACHE`) et `allowPrivilegeEscalation` placé dans `PodSecurityContext` sur `kube-state-metrics`. | Déplacement de `allowPrivilegeEscalation: false` dans `containerSecurityContext` et suppression des variables déjà injectées nativement par les charts. |
| **4** | **Changements de registres publics (2025–2026) & erreur `Keycloak 26`** | Passage payant de `bitnami/*` (erreurs `ImagePullBackOff`), `quay.io/minio` en `401 Unauthorized`, migration d'OpenCost vers `ghcr.io`, et erreur `Keycloak 26` (`ISPN000540: No such JGroups stack 'jdbc-ping'` + redirection `/admin/` en `404`). | Bascule vers les tags épinglés gratuits `bitnamilegacy/*` (`PostgreSQL`, `RabbitMQ`, `MinIO`) et `ghcr.io/opencost/opencost:1.121.5` ; configuration `cache.stack: custom`, `KC_CACHE: local` et `KC_HOSTNAME: http://auth.localtest.me/auth`. |
| **5** | **Crash `FileBrowser` sous `readOnlyRootFilesystem: true`** | En mode *Zero-Trust* système de fichiers en lecture seule, `FileBrowser` échouait à créer `/database.db` et écoutait par défaut sur le port `80` au lieu de `8080`. | Montage de volumes `emptyDir` bornés (`/tmp`, `/srv`) avec `FB_DATABASE=/tmp/filebrowser.db` et `FB_PORT=8080`, préservant `readOnlyRootFilesystem: true` et `UID 10001`. |
| **6** | **Contraintes RAM locale (`<= 12 Go`) et quotas Free Tier** | Limites Jira Free (`150 automation steps/mois`, ajout d'utilisateurs uniquement via `admin.atlassian.com`), R2 Free limité à la classe *Standard*, et empreinte lourde des libs scientifiques. | Calibrage fin des `requests/limits` Helm (`3.01`–`4.10 GiB` réels), cooldown 24 h dans `jira_bridge.py`, et découplage d'une image `api-gateway` légère (`38 Mi`) pour `k3d`. |

### 7.2 Analyse critique : avantages de la solution

- **Reproductibilité et coût nul maîtrisé (`0 €`) :** toute la pile est versionnée dans Git, testable en 1 clic via **GitHub Codespaces** (`.devcontainer/`) ou en local via `k3d`, sans dépendance à des crédits Cloud temporaires.
- **Défense en profondeur démontrée par les faits :** les barrières de sécurité ne sont pas théoriques — elles ont été validées en direct (`NetworkPolicy` cross-tenant, `Kyverno Enforce`, `PostgreSQL FORCE RLS`, `PromptShield`, porte `HITL`, `Trivy 0 CVE`).
- **Portabilité Cloud-Native :** l'usage exclusif de standards CNCF/S3/OIDC/AMQP/FOCUS évite le verrouillage fournisseur (*vendor lock-in*) et permet une migration directe vers un Cloud public.
- **Couplage vertueux Cloud + IA + FinOps :** la télémétrie Kubernetes alimente directement la détection d'anomalies, le dimensionnement des quotas et la gouvernance budgétaire, tout en maintenant un contrôle humain obligatoire.

### 7.3 Limites actuelles

Une analyse honnête met en évidence cinq limites à considérer avant un passage en production industrielle :

1. **Haute disponibilité mono-poste :** le cluster `k3d` simule 3 nœuds sur une seule machine physique (pas de tolérance à une panne matérielle multi-AZ) et les bases (`PostgreSQL`, `MinIO`, `RabbitMQ`, `Qdrant`) tournent en mono-réplica pour tenir dans le budget RAM local.
2. **Découplage des moteurs IA et des pods de données :** si l'infrastructure Kubernetes tourne réellement en live, les pipelines ML/DL/RAG/Agentic et le pod léger `clia-api-gateway` (`38 Mi`) ne sont pas encore connectés en réseau temps réel à un serveur `Ollama` (`qwen2.5:3b`) ni aux pods `postgresql-0`/`qdrant-0` à l'intérieur du cluster.
3. **Jeux de données synthétiques :** les métriques FinOps (60 jours) et logs S3 RFM sont générés de façon contrôlée ; en production, les distributions réelles présentent davantage de saisonnalités atypiques et de bruit opérationnel.
4. **Chiffrement TLS et gestion des secrets en local :** les Ingress locaux `*.localtest.me` fonctionnent en HTTP sur le port 80 (sans `cert-manager` + Let's Encrypt), et les secrets Kubernetes locaux devraient être remplacés par un gestionnaire dédié (`HashiCorp Vault` ou `External Secrets Operator`).
5. **Absence d'hébergement PaaS permanent 24h/24 :** l'accessibilité en ligne repose sur GitHub, GitHub Actions, GitHub Codespaces et Jira Cloud, plutôt que sur un cluster Cloud managé allumé en continu.

### 7.4 Perspectives d'amélioration (Feuille de route V2)

- **Déploiement multi-AZ Cloud :** porter les modules OpenTofu/Helm tels quels sur **Oracle Cloud OKE Always Free** (ARM 4 OCPU / 24 Go) avec `cert-manager` (TLS automatique) et réplication DR asynchrone vers **Cloudflare R2**.
- **Intégration IA live complète dans le cluster :** déployer les workers `dl-rag` et `finops-ml` en tant que `Deployment`/`CronJob` Kubernetes connectés nativement à `postgresql-0`, `minio`, `rabbitmq-0`, `qdrant-0` et à un backend d'inférence `Ollama` / `ONNX Runtime`.
- **Évaluation continue MLOps / LLMOps :** ajouter un pipeline **RAGAS** sur un corpus documentaire réel annoté, un serveur **MLflow Model Registry** persistant et le ré-entraînement automatique sur déclenchement du détecteur de *Data Drift* (`PSI > 0.25`).

---

## 8. Conclusion générale

Ce mini-projet démontre qu'il est possible de concevoir, déployer et valider de bout en bout une **plateforme collaborative multi-locataires Cloud-Native augmentée par l'IA et gouvernée en FinOps** pour un budget strictement nul (`0 €`). Au-delà d'une étude théorique, la mise en œuvre réelle sur Kubernetes (`k3d v1.31.4`, `24` pods actifs dans `3.01`–`4.10 GiB` de RAM) et en CI/CD (`33/33` tests, `0 CVE`, `5/5` scénarios Chaos, `32/32` tickets Jira) a permis d'éprouver concrètement les mécanismes d'isolation *Zero-Trust* (`NetworkPolicy`, `Kyverno Enforce`, `PostgreSQL 16 FORCE RLS`), d'affronter de vraies problématiques de terrain (Helm 4, supply-chain Trivy, registres d'images, `readOnlyRootFilesystem`) et d'aboutir à une architecture portable, mesurable et prête pour une évolution vers la production.

---

## Annexes — Reproduction et Livrables

| Livrable | Emplacement | Rôle |
|---|---|---|
| **Rapport Final (Word & Markdown)** | [RAPPORT_FINAL_CLOUD_COMPUTING.docx](./RAPPORT_FINAL_CLOUD_COMPUTING.docx) / [RAPPORT_FINAL_CLOUD_COMPUTING.md](./RAPPORT_FINAL_CLOUD_COMPUTING.md) | Livrable académique complet conforme aux consignes |
| **Cahier des Charges** | [CAHIER_DES_CHARGES_CLOUD_IA.md](../CAHIER_DES_CHARGES_CLOUD_IA.md) | Spécification détaillée initiale et quotas vérifiés |
| **Rapport d'Audit IGOV** | [RAPPORT_AUDIT_IGOV.md](./RAPPORT_AUDIT_IGOV.md) | Synthèse sécurité, conformité RGPD/09-08 et benchmarks |
| **Trame de Soutenance Live** | [TRAME_SOUTENANCE_LIVE.md](./TRAME_SOUTENANCE_LIVE.md) | Conducteur oral chronométré et questions jury |
| **Studio Workflow 3D** | [workflow-3d-e2e.html](./workflow-3d-e2e.html) | Visualisation interactive 3D des 5 flux End-to-End |
| **Codespaces 1-Clic** | [.devcontainer/devcontainer.json](../.devcontainer/devcontainer.json) | Environnement cloud complet prêt à tester pour les 4 membres |
