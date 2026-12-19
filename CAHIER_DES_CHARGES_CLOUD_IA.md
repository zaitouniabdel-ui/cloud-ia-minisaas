# Cahier des Charges Technique et Fonctionnel — Plateforme Mini-SaaS Collaborative Multi-Locataires Augmentée par l'IA (ML & DL) et Gouvernance FinOps Prédictive

> **Intitulé officiel :** Migration et Déploiement Cloud-Native d'une Plateforme Collaborative Multi-Locataires (Mini-SaaS) augmentée par une **IA Bi-Modale** (**Machine Learning FinOps** et **Deep Learning Multimodal/DLP**), avec Stockage Objet Sécurisé et Gouvernance FinOps Prédictive.

---

## 1. Fiche Signalétique, Contexte et Positionnement Stratégique

### 1.1 Métadonnées du Projet

| Attribut | Spécification |
|---|---|
| **Code Projet / Clé Jira** | `CLIA` (Cloud-Native Intelligent Platform & FinOps) |
| **Nature du Projet** | Migration Cloud-Native, Ingénierie Multi-Tenant, IA Bi-Modale (Deep Learning & Machine Learning) & FinOps |
| **Équipe Projet** | 4 ingénieurs-étudiants (`M1`, `M2`, `M3`, `M4`) |
| **Durée & Cadence Agile** | **3 semaines** (21 jours calendaires / 3 Sprints Scrum de 7 jours) |
| **Contrainte Budgétaire** | **0 € / 0 MAD** — 100 % Open-Source, Auto-hébergé Local-First & Free Tiers vérifiés (aucune carte bancaire requise pour l'exécution locale) |
| **Référentiels & Conformité** | CNCF Cloud-Native, FinOps Foundation (FOCUS), NIST SP 800-207 (Zero-Trust), RGPD (UE 2016/679), Loi marocaine n° 09-08 (CNDP) |
| **Date de Spécification** | Décembre 2026 — Version `3.0-RELEASE` (Périmètre ML & DL) |

### 1.2 Contexte et Problématique

Les organisations qui migrent une application collaborative interne (gestion documentaire, partage de fichiers, espaces d'équipes) vers le Cloud se limitent souvent à une approche *Lift-and-Shift* (**Rehost**). Cette approche transpose les limites du système hérité vers le Cloud : couplage fort au stockage POSIX local, absence d'isolation stricte entre départements ou clients (*tenants*), vulnérabilité à l'effet *Noisy Neighbor*, absence de gouvernance automatisée des données personnelles et dérive incontrôlée des dépenses d'infrastructure.

Ce projet propose une transformation architecturale complète (**Replatform + Refactor Cloud-Native**) convertissant une application collaborative monolithique en une **plateforme Mini-SaaS multi-locataires intelligente**. L'intelligence artificielle y opère sur **deux axes complémentaires** :

1. **Deep Learning (DL) — Valorisation Multimodale et Sécurisation des Contenus :** extraction multimodale (PDF natifs, DOCX, documents scannés et images via OCR et encodeurs vision-texte OpenCLIP), classification domaine/sensibilité, détection PII (*Personally Identifiable Information* RGPD / Loi 09-08) quantifiée **ONNX INT8**, remédiation S3 active (tagging ou quarantaine atomique) et routage *Human-in-the-Loop* (HITL) sur incertitude softmax ($p_{\max} < 0.80$ ou entropie $H_{\text{norm}} > 0.45$).
2. **Machine Learning (ML) — Gouvernance FinOps Prédictive et Résilience :** attribution fine des coûts virtuels par locataire (modèle aligné **FinOps FOCUS**), benchmark de 3 algorithmes de détection d'anomalies et d'effets *Noisy Neighbor* (`IsolationForest`, `LOF`, `Autoencoder`), prévision budgétaire à **J+30**, recommandation déterministe de *Right-Sizing* Kubernetes (diffs OpenTofu `P95 × 1.20`), **gestion prédictive des classes de stockage objet** (Hot / Warm / Cold) et surveillance statistique du *Data Drift* (KS + PSI).

### 1.3 Objectifs Mesurables (KPI & SLO Cibles)

| Domaine | Indicateur (KPI / SLO) | Cible Minimale | Méthode de Mesure |
|---|---|---|---|
| **Provisioning Cloud** | Temps d'onboarding déclaratif d'un nouveau tenant (`tenant-audit`) | `< 120 s` | Chronométrage `tofu apply` + readiness probes Kubernetes |
| **Isolation Sécurité** | Fuites réseau inter-tenants, SQL RLS & accès API cross-tenant | `0` (100 % bloqué) | Tests `NetworkPolicy`, `PostgreSQL FORCE RLS` & tests HTTP `403` |
| **Résilience Bus** | Perte de messages lors d'une panne simulée du worker DL | `0 %` | Chaos test (`replicas=0`) + inspection file RabbitMQ & `clia.dlq` |
| **Performance DL (ONNX)** | Réduction empreinte mémoire poids & fidélité cosinus (`INT8` vs `FP32`) | `-40 %` RAM, `>= 0.99` fidélité | Benchmark automatisé `onnx_int8_hitl.py` loggé dans **MLflow** |
| **Qualité DLP / PII** | Détection déterministe & multimodale (RGPD / Loi 09-08 : CIN, IBAN, Luhn) | `100 %` quarantaine C3 | Tests unitaires & Scénario Chaos S2 |
| **Supervision DL (HITL)** | Routage des cas ambigus ($p_{\max} < 0.80$ ou $H_{\text{norm}} > 0.45$) | `100 %` vers `dl.hitl.review` | Validation CloudEvent `dl-hitl-review.schema.json` |
| **ML Anti-Noisy Neighbor** | Meilleur F1-Score parmi 3 modèles (IF / LOF / Autoencoder) | `>= 0.88` | Benchmark chronologique sur injections contrôlées CPU/RAM/S3 |
| **ML FinOps & Tiering S3** | Erreur `MAPE` prévision J+30 & économie simulée via ILM ML | `MAPE <= 15 %` / `>= 25 %` gain | Backtesting 14 j + simulation économique S3 Hot/Warm/Cold |
| **Budget Réel** | Dépense monétaire totale sur les 3 semaines | `0.00 €` | 100 % pile OSS locale reproductible + Free Tiers vérifiés |

### 1.4 Périmètre du Projet (In-Scope / Out-of-Scope)

| Inclus dans le Périmètre (In-Scope — 3 Semaines) | Exclu du Périmètre (Out-of-Scope — Trajectoire V2) |
|---|---|
| Cluster Kubernetes local `k3d` multi-nœuds + portabilité manifests OpenTofu/Helm vers Cloud public | Déploiement multi-régions actif-actif haute disponibilité en production payante |
| 2 tenants initiaux (`tenant-finance`, `tenant-tech`) + onboarding live du 3e (`tenant-audit`) | Portail commercial de facturation Stripe ou paiement en ligne réel |
| Stockage objet S3 isolé MinIO (buckets Hot/Cold/Quarantine + ILM) + réplication hybride Cloudflare R2 Free | Chiffrement matériel HSM dédié (remplacé par SSE-S3 local) |
| Extraction multimodale (PDF, DOCX, images OCR + OpenCLIP), classification, DLP PII ONNX INT8 & HITL DL | Entraînement *from scratch* de modèles de fondation ou moteur génératif externe |
| ML FinOps (3 modèles anomalies, prévision J+30, Right-Sizing OpenTofu, tiering S3 RFM), Grafana & Evidently AI | Remplacement de l'ordonnanceur natif Kubernetes par un contrôleur Go custom |

---

## 2. Stack Technologique 100 % Gratuite et Arbitrages Architecturaux (ADR)

### 2.1 Principe « Local-First Reproducible, Cloud-Portable »

Pour éliminer tout risque de blocage lié à une carte bancaire, à l'expiration de crédits étudiants ou à un dépassement de quota Cloud durant la soutenance, l'architecture repose sur un **jumeau Cloud-Native local complet** exécuté via `k3d` (Kubernetes `k3s` conteneurisé dans Docker). Tous les composants utilisent strictement les **API standards Cloud-Native** (Kubernetes, S3, OIDC, AMQP, Prometheus) : la migration vers un fournisseur Cloud gratuit (Oracle Cloud Always Free, Cloudflare R2 Free Tier) s'effectue uniquement en changeant les variables d'environnement OpenTofu, sans modifier le code applicatif.

### 2.2 Inventaire Complet de la Stack Zéro Coût

| Couche | Technologie Retenue | Licence / Modèle | Rôle dans la Plateforme | Alternative Cloud Free Portable |
|---|---|---|---|---|
| **Orchestration CaaS** | `k3d` (`k3s` CNCF) | Apache-2.0 | Cluster Kubernetes multi-nœuds léger (1 server + 2 agents) | Oracle Cloud OKE Always Free (ARM 4 OCPU / 24 Go) |
| **Ingress & Routage** | `Traefik v3` | MIT | Routage multi-tenant par hôte (`*.localtest.me`), TLS, rate-limiting | Cloudflare Tunnel (Zero Trust Free) |
| **IaC & Packaging** | `OpenTofu` + `Helm` | MPL-2.0 / Apache-2.0 | Provisioning déclaratif reproductible des tenants et des 6 charts plateforme | Identique (providers Kubernetes, Helm, MinIO, Cloudflare) |
| **Policy-as-Code** | `Kyverno` | Apache-2.0 | Garde-fous admission Zero-Trust & tags FinOps obligatoires | Identique sur tout cluster Kubernetes |
| **IAM & SSO** | `Keycloak` (OIDC) | Apache-2.0 | Authentification SSO, RBAC, injection claims `tenant_id` / `cost_center` | Auth0 Free Tier (jusqu'à 25 000 MAU) |
| **App Collaborative** | `FileBrowser` + `FastAPI` | Apache-2.0 / MIT | Espace collaboratif multi-tenant connecté en SSO + API Gateway Zero-Trust | Déploiement identique sur cluster Cloud |
| **Stockage Objet S3** | `MinIO` (S3 + ILM + Events) | AGPL-3.0 | Buckets isolés, notifications upload, quarantaine, tiering Hot/Cold | **Cloudflare R2 Free Tier** (0 \$ egress) |
| **Bus Événementiel** | `RabbitMQ` (AMQP + DLQ) | MPL-2.0 | Découplage asynchrone, tolérance aux pannes, files HITL DL, anomalies & DLQ | CloudAMQP Little Lemur (Free) |
| **Base Métadonnées** | `PostgreSQL 16` (RLS) | PostgreSQL | Métadonnées documents, audits DLP/HITL, journal S3 RFM, prévisions FinOps | Neon / Supabase Free Tier |
| **Deep Learning CPU** | `ONNX Runtime INT8`, `PyMuPDF`, `RapidOCR`, `OpenCLIP` | MIT / Apache-2.0 | Extraction multimodale, classification, NER/DLP PII, routage HITL d'incertitude | Containers Python CPU portables |
| **Machine Learning** | `scikit-learn`, `NumPy/SciPy`, `Pandas` | BSD / MIT | Anti-Noisy Neighbor (IF/LOF/Autoencoder), prévision J+30, tiering S3 RFM | Identique (containers Python batch/API) |
| **MLOps & Drift** | `MLflow` + `Evidently AI` | Apache-2.0 | Versioning modèles/métriques FP32 vs INT8, rapports Data Drift KS/PSI | DagsHub Free Tier |
| **Observabilité & FinOps** | `Prometheus`, `cAdvisor`, `kube-state-metrics`, `OpenCost`, `Grafana` | Apache-2.0 | Télémétrie par namespace, calcul coûts virtuels FOCUS, 3 dashboards | Grafana Cloud Free Tier |
| **CI/CD & Qualité** | `GitHub Actions` + `Trivy` + `Ruff` | Free Public Repo | Lint, scans vulnérabilités IaC/images, tests unitaires/E2E, build images | GitHub Actions Free (illimité dépôts publics) |
| **Agilité & Projet** | `Jira Cloud Free` | Free Forever | Gestion Scrum 3 semaines, Backlog, Board, Timeline, GitHub sync | — |

### 2.3 Quotas Officiels Vérifiés des Offres Gratuites (Relevé Décembre 2026)

| Plateforme | Plan Gratuit | Quotas et Limites Vérifiés | Contraintes & Stratégie d'Usage dans le Projet |
|---|---|---|---|
| **Atlassian Jira Cloud** ([pricing](https://www.atlassian.com/software/jira/pricing)) | **Free** (*Free forever*) | Jusqu'à **10 utilisateurs**, **1 site**, **2 Go** de stockage fichiers, **150 étapes d'automatisation (automation steps) / mois**, **100 e-mails / jour**. | Équipe de 4 étudiants + 1 encadrant (`5/10` sièges). Suivi Scrum et synchronisation bidirectionnelle GitHub for Atlassian sous les seuils gratuits. |
| **Cloudflare R2** ([pricing](https://developers.cloudflare.com/r2/pricing/)) | **Free Tier** | **10 Go-mois / mois** (classe *Standard* uniquement), **1 million d'opérations Classe A / mois**, **10 millions d'opérations Classe B / mois**, **0 \$ de frais d'egress**. | Utilisé en option hybride de réplication/DR S3 externe depuis MinIO (`sync-cloudflare-r2.sh`). Le tiering Hot/Warm/Cold est démontré nativement sur **MinIO ILM** local. |

### 2.4 Architecture Decision Records (ADR)

| ID | Décision Architecturale | Alternatives Écartées | Justification Technique |
|---|---|---|---|
| **ADR-01** | **Cluster local `k3d` + OpenTofu/Helm** comme environnement principal | AWS EKS / GKE (~73 \$/mois) ; Docker Compose seul | `k3d` offre de vraies primitives Kubernetes (`NetworkPolicy`, `ResourceQuota`, `Kyverno`, `kube-state-metrics`) à 0 € avec reproductibilité garantie hors-ligne. |
| **ADR-02** | **Isolation Multi-Tenant Hybride (Bridge-Silo)** | Silo complet (1 cluster/tenant : trop coûteux en RAM) ; Pool pur (risque fuite données) | Control plane mutualisé (Keycloak, MinIO, RabbitMQ, Prometheus), mais isolation stricte par tenant via `Namespace` K8s, `NetworkPolicy`, `Bucket` S3, `OIDC` et `FORCE RLS` Postgres. |
| **ADR-03** | **FileBrowser v2.32.0** comme interface SaaS par tenant | Nextcloud full-stack avec Collabora/OnlyOffice par tenant (> 3 Go RAM/tenant) | Une instance `FileBrowser` connectée OIDC + S3 consomme `~64 MiB` RAM par tenant, permettant d'exécuter plusieurs tenants isolés + ML/DL + observabilité sur un poste 16 Go RAM. |
| **ADR-04** | **Inférence DL CPU quantifiée ONNX INT8** | Inférence PyTorch FP32 lourde ; API Cloud payante | ONNX INT8 réduit l'empreinte des poids de `-74,74 %` tout en préservant une fidélité cosinus de `0.99988` et en garantissant la souveraineté locale RGPD/Loi 09-08. |
| **ADR-05** | **Routage HITL d'incertitude Deep Learning (`dl.hitl.review`)** | Classification entièrement automatique sur cas ambigus | Tout document présentant $p_{\max} < 0.80$ ou $H_{\text{norm}} > 0.45$ émet un CloudEvent validé vers `dl.hitl.review` pour arbitrage humain avant validation finale. |
| **ADR-06** | **Barème FinOps virtuel unifié (OpenCost + FOCUS)** | Suivi des métriques CPU/RAM brutes sans traduction économique | Convertir les métriques cAdvisor/MinIO en unités monétaires standardisées (vCPU-h, GiB-h, Go-mois par tier) rend les prévisions J+30 et les gains ILM directement exploitables. |

### 2.5 Budget de Ressources Locales (Dimensionnement PC 16 Go RAM / 8 vCPU)

Grâce à une architecture centrée exclusivement sur **ML FinOps** et **DL ONNX INT8 CPU** (sans base vectorielle ni serveur de grand modèle local), l'empreinte mémoire est fortement réduite et confortable sur un poste étudiant 16 Go :

| Composant / Namespace | Replicas | CPU Request / Limit | RAM Request / Limit | Remarque d'Optimisation |
|---|---|---|---|---|
| `k3s` + `Traefik` + `Kyverno` (`kube-system`, `kyverno`) | 1 chacun | `350m` / `1000m` | `550 Mi` / `1.1 Gi` | Kyverno en mode single-replica local |
| `Keycloak` + `PostgreSQL 16` (`platform-core`) | 1 chacun | `300m` / `1000m` | `640 Mi` / `1.15 Gi` | Keycloak démarré avec `-Xmx512m` |
| `MinIO S3` + `RabbitMQ` (`platform-data`) | 1 chacun | `300m` / `1000m` | `512 Mi` / `1.0 Gi` | MinIO single-node multi-buckets + ILM activé |
| `API Gateway` + `Worker DL (Multimodal + DLP ONNX INT8)` (`ai-platform`) | 1 chacun | `400m` / `1400m` | `512 Mi` / `1.0 Gi` | API Gateway Alpine (`38 Mi` réels) + modèles ONNX INT8 |
| `ML FinOps Service` + `MLflow` (`finops-ml`) | 1 chacun | `250m` / `1000m` | `450 Mi` / `900 Mi` | Jobs d'entraînement/prévision planifiés (CronJob) |
| `Prometheus` + `Grafana` + `OpenCost` (`monitoring`) | 1 chacun | `350m` / `1200m` | `640 Mi` / `1.35 Gi` | Rétention Prometheus réglée à `7d` en démo |
| `3 Tenants SaaS` (`tenant-finance`, `tech`, `audit`) | 1/tenant | `300m` / `900m` | `192 Mi` / `384 Mi` | `ResourceQuota` strict par namespace (`64 Mi` req/tenant) |
| **Total Cluster Cible** | — | **`~2.25 vCPU` req** | **`~3.5 Gi` req / `~6.9 Gi` pic** | **Large marge dans 12 Go Docker / 16 Go RAM hôte** |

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
        TR["Traefik Ingress TLS + API Gateway FastAPI"]
        KC["Keycloak OIDC SSO (JWT tenant_id + cost_center)"]
        KY["Kyverno Admission Controller (Policy-as-Code)"]
    end

    subgraph Tenants["Couche Mini-SaaS Multi-Locataires (Namespaces K8s Isoles)"]
        T1["ns: tenant-finance (FileBrowser + NetworkPolicy + Quota)"]
        T2["ns: tenant-tech (FileBrowser + NetworkPolicy + Quota)"]
        T3["ns: tenant-audit (Onboarding OpenTofu < 2 min)"]
    end

    subgraph DataBus["Couche Stockage Objet S3 & Bus Asynchrone"]
        MINIO["MinIO S3 (Buckets Hot / Warm / Cold / Quarantine + ILM)"]
        R2["Cloudflare R2 Free Tier (Replication Hybride 0 Egress)"]
        RMQ["RabbitMQ (clia.events + 3 files + clia.dlq)"]
        PG["PostgreSQL 16 (FORCE RLS Multi-Tenant)"]
    end

    subgraph AI["Couche IA Bi-Modale (Deep Learning & Machine Learning)"]
        DL["Pipeline DL ONNX INT8 (OCR/OpenCLIP + DLP PII + HITL DL)"]
        ML["Moteur ML FinOps (Anomalies IF/LOF/AE + Prevision J+30 + Tiering S3)"]
        MLF["MLflow + Evidently AI (Benchmarks & Data Drift)"]
    end

    subgraph Obs["Couche Observabilite, FinOps & Agile"]
        PROM["Prometheus + cAdvisor + kube-state-metrics + OpenCost"]
        GRAF["Grafana (3 Dashboards: FinOps/S3, DL/DLP/ONNX, SRE)"]
        JIRA["Jira Cloud Free (Scrum CLIA & Suivi DevOps)"]
    end

    U1 --> TR
    U2 --> TR
    U3 --> TR
    TR --> KC
    TR --> T1
    TR --> T2
    TR --> T3
    KY -.->|Validation deploiements| Tenants

    T1 --> MINIO
    T2 --> MINIO
    T3 --> MINIO
    MINIO -.->|Sync DR optionnel| R2
    MINIO -->|Bucket Notifications| RMQ

    RMQ --> DL
    DL -->|Tagging & Quarantaine| MINIO
    DL -->|Audit & HITL DL| PG
    DL --> MLF

    Tenants -->|Metriques| PROM
    MINIO -->|Logs & Stats S3| PROM
    PROM --> ML
    PROM --> GRAF
    ML -->|Alertes finops.anomaly| RMQ
    ML -->|Drift & Metriques| MLF
    ML --> GRAF
    ML -->|Diffs OpenTofu & Tags ILM| MINIO
```

### 3.2 Stratégie de Migration Cloud-Native (Trajectoire en 4 Phases)

| Phase | Pattern Cloud | Transformations Techniques Concrètes | Critère de Sortie (Gate) |
|---|---|---|---|
| **Phase 1 — Audit & Découplage** | *Assess & 12-Factor* | Inventaire des flux documentaires, classification RGPD/Loi 09-08, externalisation de la configuration (ConfigMaps/Secrets) et des sessions utilisateurs. | Matrice des données et contrats JSON/Prometheus validés. |
| **Phase 2 — Replatforming Stockage & IAM** | *Replatform* | Remplacement du système de fichiers local par **MinIO S3** (API S3 standard, versioning, chiffrement SSE) ; migration de l'authentification vers **Keycloak OIDC**. | Upload/download S3 opérationnel avec SSO OIDC fonctionnel. |
| **Phase 3 — Refactoring Multi-Tenant Déclaratif** | *Refactor (IaC)* | Packaging de chaque tenant en module **OpenTofu + Helm** créant automatiquement Namespace, `ResourceQuota`, `LimitRange`, `NetworkPolicy`, Bucket S3 et rôles IAM, contrôlés par **Kyverno**. | Onboarding reproductible d'un tenant vierge en `< 120 s` et isolation réseau prouvée. |
| **Phase 4 — Augmentation IA Bi-Modale (DL & ML FinOps)** | *Cloud-Native AI* | Branchement non intrusif par événements (MinIO → RabbitMQ) du pipeline DL Multimodal/DLP ONNX INT8 et activation des modèles ML FinOps (Anomalies, J+30, Tiering S3, Data Drift). | Les 4 scénarios Chaos/Démo validés sans régression. |

### 3.3 Modèle d'Isolation Multi-Locataires (Defense-in-Depth sur 4 Couches)

1. **Isolation Réseau (L3/L4/L7) :** chaque namespace locataire démarre avec une politique `NetworkPolicy` **Default-Deny** en ingress et egress, n'autorisant explicitement que le trafic depuis `Traefik`, les résolutions DNS (`kube-dns`) et l'accès vers `platform-data` / `platform-core`. Toute communication directe `tenant-finance` ↔ `tenant-tech` est rejetée au niveau du CNI.
2. **Isolation Compute (Anti-Noisy Neighbor) :** chaque locataire dispose d'un `ResourceQuota` (plafond agrégé CPU/RAM/Pods) et d'un `LimitRange` (bornes par conteneur) empêchant un pic applicatif de saturer le nœud Kubernetes.
3. **Isolation Identitaire (Zero-Trust OIDC) :** les jetons JWT émis par Keycloak contiennent les claims signés `tenant_id`, `cost_center` et `realm_access.roles`. Aucune requête vers les API DL ou FinOps n'accepte un `tenant_id` non vérifié provenant du corps HTTP : la valeur est extraite exclusivement de la signature JWT.
4. **Isolation Stockage Objet S3 & Base SQL (`PostgreSQL 16 FORCE RLS`) :** chaque tenant dispose de buckets cloisonnés (`tenant-<id>-hot`, `tenant-<id>-cold`, `tenant-<id>-quarantine`) protégés par des politiques IAM MinIO et SSE-S3 ; dans PostgreSQL 16, la politique **Row-Level Security (`ENABLE` + `FORCE`)** filtre chaque requête selon `current_setting('app.current_tenant', true)`.

### 3.4 Infrastructure-as-Code et Policy-as-Code (Extraits Opérationnels)

#### Module OpenTofu d'Onboarding Multi-Tenant (`infra/opentofu/modules/tenant/main.tf`)

```hcl
resource "kubernetes_namespace" "this" {
  metadata {
    name   = local.namespace_name
    labels = local.common_labels
  }
}

resource "kubernetes_resource_quota" "this" {
  metadata {
    name      = "quota-${var.tenant_id}"
    namespace = kubernetes_namespace.this.metadata[0].name
    labels    = local.common_labels
  }
  spec {
    hard = {
      "requests.cpu"    = var.cpu_request
      "requests.memory" = var.ram_request
      "limits.cpu"      = var.cpu_limit
      "limits.memory"   = var.ram_limit
      "pods"            = tostring(var.max_pods)
    }
  }
}
```

#### Politique Kyverno Zero-Trust & Tags FinOps Obligatoires (`infra/kyverno/01-require-finops-labels.yaml`)

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: clia-require-finops-labels
spec:
  validationFailureAction: Enforce
  background: true
  rules:
    - name: require-finops-tenant-and-cost-center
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
```

---

## 4. Architecture IA Bi-Modale : Deep Learning Multimodal et Machine Learning FinOps

### 4.1 Pilier Deep Learning : Classification Multimodale, DLP ONNX INT8 et Routage HITL

#### Flux Événementiel d'Ingestion, Classification, DLP et Routage HITL DL

```mermaid
sequenceDiagram
    autonumber
    participant User as Utilisateur (Tenant)
    participant MinIO as MinIO S3 (Bucket Hot)
    participant RMQ as RabbitMQ (Exchange clia.events)
    participant Worker as Worker DL (OCR + OpenCLIP + ONNX INT8)
    participant HITL as Queue dl.hitl.review & Postgres RLS

    User->>MinIO: PUT objet (PDF, DOCX ou Image)
    MinIO->>RMQ: Notification s3:ObjectCreated:Put (CloudEvent doc.uploaded)
    RMQ->>Worker: Consommation asynchrone (prefetch=2)
    Worker->>MinIO: Lecture flux binaire (zero-disk temp)
    Worker->>Worker: Extraction multimodale (PyMuPDF / RapidOCR / OpenCLIP)
    Worker->>Worker: Classification domaine/sensibilite + Scan DLP PII (ONNX INT8)

    alt PII Critique detectee (Classe C3 : CIN, IBAN MA, Carte Luhn)
        Worker->>MinIO: Deplacement atomique vers tenant-quarantine + tags DLP
        Worker->>HITL: Journalisation incident RGPD / Loi 09-08 (quarantined=true)
    else Incertitude modele DL (p_max < 0.80 ou H_norm > 0.45)
        Worker->>MinIO: Tagging status=pending_hitl
        Worker->>HITL: Publication CloudEvent clia.dl.hitl.review.v1 + table hitl_reviews
    else Document conforme (C0 / C1 / C2)
        Worker->>MinIO: Tagging S3 (domain, sensitivity, storage_tier=hot, status=classified)
        Worker->>HITL: Enregistrement metadonnees (dl_classified=true) sous FORCE RLS
    end
```

#### Spécification des 3 Modules Deep Learning (`services/dl-multimodal/`)

1. **Extraction et Classification Multimodale (`dlp_multimodal.py`) :**
   - **Pipeline Texte & Vision :** prise en charge des documents texte natifs (`PDF`, `DOCX`, `MD`) ainsi que des scans/images via `OCR` et tags visuels **OpenCLIP**.
   - **Taxonomie Double Axe :** chaque artefact reçoit un label métier (`Finance`, `Technique`, `RH`, `Juridique`, `General`) et un niveau de sensibilité (`C0 Public`, `C1 Interne`, `C2 Confidentiel`, `C3 Critique`).
2. **DLP Sémantique & Détection PII (RGPD / Loi marocaine n° 09-08) :**
   - Détection native de la **CIN marocaine** (`[A-Z]{1,2}\d{5,6}`), des **RIB/IBAN** (24 chiffres, `MA` 28 car., `FR`), des numéros de téléphone marocains (`+212`), des adresses email et des numéros de cartes bancaires validés par l'**algorithme de Luhn**.
   - **Remédiation S3 Active :** confinement automatique vers `tenant-<id>-quarantine` pour tout document `C3`, ou validation taguée `STORE_CLASSIFIED` (`status=classified`) pour les documents sains.
   - **Anonymisation :** `redact_pii()` masque les spans sensibles en `[REDACTED_<TYPE>]` avant tout traitement aval.
3. **Quantification ONNX INT8 & Routage d'Incertitude HITL DL (`onnx_int8_hitl.py`) :**
   - **Quantification Symétrique par Canal FP32 → INT8 :** mesure empirique de la réduction mémoire des poids (`-74,74 %`), latence P50/P95 CPU, fidélité cosinus des logits (`0.99988`) et coût FinOps virtuel pour `10 000` documents.
   - **Routage d'Incertitude Softmax (HITL DL) :** à partir de la distribution de probabilités $P(y \mid x)$, calcul de la confiance maximale $p_{\max} = \max_c P(y=c \mid x)$ et de l'entropie normalisée de Shannon :
     $$H_{\text{norm}}(x) = -\frac{1}{\ln K} \sum_{c=1}^{K} P(y=c \mid x)\,\ln P(y=c \mid x)$$
     Tout document vérifiant $p_{\max} < 0.80$ ou $H_{\text{norm}}(x) > 0.45$ émet un CloudEvent `clia.dl.hitl.review.v1` vers `dl.hitl.review` pour arbitrage humain.

```python
from services.dl_multimodal.onnx_int8_hitl import benchmark_fp32_vs_int8, evaluate_hitl_routing

bench = benchmark_fp32_vs_int8(batch_docs=64, runs=15, seed=42)
routing = evaluate_hitl_routing(
    tenant_id="finance",
    document_id="doc-99887766",
    bucket="tenant-finance-hot",
    object_key="notes/ambigu.pdf",
    class_probs={"C0": 0.20, "C1": 0.45, "C2": 0.25, "C3": 0.10},
)
```

---

### 4.2 Pilier Machine Learning : Gouvernance FinOps Prédictive, Anti-Noisy Neighbor et Tiering S3 Intelligent

#### Modèle Économique Virtuel Aligné FinOps FOCUS

Afin de simuler une gouvernance FinOps industrielle sur une infrastructure locale à **0 €**, le moteur d'attribution (alimenté par **Prometheus**, **cAdvisor**, **kube-state-metrics** et **OpenCost**) applique un barème Cloud unitaire transparent à chaque namespace locataire $t$ pour chaque heure $h$ :

$$C_t(h) = \alpha_{\text{cpu}} \cdot \max\!\left(R^{\text{cpu}}_{t,h},\, U^{\text{cpu}}_{t,h}\right) + \alpha_{\text{ram}} \cdot \max\!\left(R^{\text{ram}}_{t,h},\, U^{\text{ram}}_{t,h}\right) + \sum_{k \in \{\text{hot, warm, cold}\}} \beta_k \cdot S_{t,k,h} + \gamma_{\text{ai}} \cdot N^{\text{inf}}_{t,h}$$

où $R$ représente les ressources réservées (*requests* Kubernetes), $U$ les ressources réellement consommées, $S_{t,k,h}$ le volume stocké (en Go) dans la classe S3 $k$, et $N^{\text{inf}}_{t,h}$ les unités d'inférence DL. Le **gaspillage FinOps (Idle / Slack Cost)** est quantifié séparément pour piloter le *Right-Sizing* :

$$W_t(h) = \alpha_{\text{cpu}}\!\left(R^{\text{cpu}}_{t,h} - U^{\text{cpu}}_{t,h}\right)^+ + \alpha_{\text{ram}}\!\left(R^{\text{ram}}_{t,h} - U^{\text{ram}}_{t,h}\right)^+$$

| Ressource FinOps (Unité) | Paramètre | Tarif Virtuel de Référence (USD) | Source Télémétrie Prometheus |
|---|---|---|---|
| **Compute vCPU** | $\alpha_{\text{cpu}}$ | `0.0316 \$ / vCPU-heure` | `container_cpu_usage_seconds_total` & `kube_pod_container_resource_requests` |
| **Mémoire RAM** | $\alpha_{\text{ram}}$ | `0.0042 \$ / GiB-heure` | `container_memory_working_set_bytes` |
| **Stockage S3 — Classe HOT** | $\beta_{\text{hot}}$ | `0.0230 \$ / Go-mois` | `minio_bucket_usage_total_bytes{tier="hot"}` |
| **Stockage S3 — Classe WARM (IA)** | $\beta_{\text{warm}}$ | `0.0125 \$ / Go-mois` | `minio_bucket_usage_total_bytes{tier="warm"}` |
| **Stockage S3 — Classe COLD / Archive** | $\beta_{\text{cold}}$ | `0.0040 \$ / Go-mois` | `minio_bucket_usage_total_bytes{tier="cold"}` |
| **Inférence Deep Learning** | $\gamma_{\text{ai}}$ | `0.0005 \$ / document` | `clia_dl_documents_classified_total` & `clia_dl_inference_duration_seconds` |

#### Cas d'Usage ML #1 — Détection d'Anomalies Budgétaires & Anti-Noisy Neighbor (`noisy_neighbor_benchmark.py`)

Trois familles de modèles non supervisés sont entraînées sur le régime normal chronologique (65 %) et comparées sur le holdout (35 %) incluant des anomalies injectées (`NOISY_NEIGHBOR_CPU`, `NOISY_NEIGHBOR_S3`, `RAM_LEAK`) :

| Modèle | Force Principale | Limite Connue | Hyperparamètres Clés |
|---|---|---|---|
| **Isolation Forest (IF)** | Rapide sur CPU, robuste aux pics isolés | Moins sensible aux anomalies locales subtiles | `n_estimators=200`, `contamination=0.015` |
| **Local Outlier Factor (LOF)** | Détecte finement les dérives de densité locales | Coût mémoire/calcul en $O(n^2)$ | `n_neighbors=25`, `novelty=True` |
| **Autoencoder (`MLPRegressor` / ONNX)** | Capture les corrélations non-linéaires CPU + RAM + S3 | Nécessite calibrage du seuil MSE (P99.5) | Architecture `6 → 4 → 2 → 4 → 6`, perte MSE |

Le modèle gagnant selon `(F1-Score, PR-AUC)` est promu automatiquement et émet les alertes CloudEvent `clia.finops.anomaly.v1` sur RabbitMQ (`finops.anomalies`) ainsi que vers Grafana.

#### Cas d'Usage ML #2 — Prévision des Coûts FinOps (J+30) et Right-Sizing OpenTofu (`forecast_and_rightsizing.py`)

- **Prévision Budgétaire :** régression quantile `HistGradientBoostingRegressor` ($q_{0.05}, q_{0.50}, q_{0.95}$) avec features calendaires et retardées (`lag_1d`, `lag_7d`, `rolling_7d`, `storage_gb`), backtestée sur 14 jours (`MAPE <= 15 %`) et projetée sur 30 jours avec alerte *Burn-Rate* (`budget_overrun_risk`).
- **Algorithme de Right-Sizing Kubernetes :** calcul déterministe des requêtes optimales sur trafic normal :
  $$R^{\text{opt}}_t = 1.20 \times \text{Percentile}_{95}\!\left(U_t\right)$$
  Génération directe d'un diff OpenTofu (`opentofu_diff`) et de l'économie mensuelle estimée, exposés via `GET /api/v1/tenants/{tenant_id}/finops/forecast`.

#### Cas d'Usage ML #3 — Gestion Intelligente des Classes de Stockage Objet (`s3_tiering_ml.py`)

Un classifieur `HistGradientBoostingClassifier` analyse les features **RFM** des objets MinIO (`age_days`, `recency_days`, `freq_7d`, `freq_30d`, `api_get_hits_30d`, `size_kb`, `mime_type`, `sensitivity_level`) pour prédire $P(\text{access}_{t+30} \mid x_{\text{obj}})$ et appliquer le critère économique de rentabilité de transition ILM :

$$S_{\text{obj}} \cdot (\beta_{k_1} - \beta_{k_2}) > c_{\text{transition}} + P(\text{access}_{t+30} \mid x_{\text{obj}}) \cdot S_{\text{obj}} \cdot c_{\text{retrieval}}$$

| Probabilité d'Accès J+30 | Classe Cible | Action MinIO S3 (0 € Local) | Économie Virtuelle vs HOT |
|---|---|---|---|
| $P \ge 0.40$ ou âge `< 7 j` | **HOT (`Standard`)** | Maintien dans `tenant-<id>-hot`, tag `storage_tier=hot` | `0 %` (référence) |
| $0.10 \le P < 0.40$ | **WARM (`Standard-IA`)** | Application tag `storage_tier=warm` + politique ILM dédiée | **`-45.6 %`** |
| $P < 0.10$ et taille `>= 128 KiB` | **COLD (`Archive`)** | Transition ILM vers `tenant-<id>-cold` | **`-82.6 %`** |

#### Surveillance du Data Drift et Observabilité MLOps (`observability/`)

- **Evidently Data Drift (`observability/evidently/drift_report.py`) :** calcule le test de **Kolmogorov-Smirnov (KS)** et le **Population Stability Index (PSI)** entre fenêtre de référence et fenêtre courante, et génère un rapport JSON + HTML autonome.
- **3 Dashboards Grafana JSON** auto-provisionnés :
  1. `01-finops-s3-tiering.json` : coût virtuel par tenant, gaspillage *Idle*, prévision J+30 et répartition S3 Hot/Warm/Cold.
  2. `02-dl-dlp-onnx.json` : latence DL ONNX INT8 vs FP32, quarantaine PII `09-08`, profondeur file HITL DL `dl.hitl.review`, débit de classification et entropie moyenne softmax.
  3. `03-sre-noisy-neighbor.json` : throttling CPU, anomalies ML *Noisy Neighbor*, profondeur des files RabbitMQ & `clia.dlq`.

---

## 5. Contrats de Données, Événements Asynchrones et Spécification d'API

### 5.1 Modèle de Données Relationnel Multi-Tenant (PostgreSQL 16 + FORCE RLS)

```mermaid
erDiagram
    TENANTS ||--o{ DOCUMENTS : owns
    TENANTS ||--o{ FINOPS_FORECASTS : tracks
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
        boolean dl_classified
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
```

### 5.2 Contrat Événementiel RabbitMQ (CloudEvents v1.0) et Politique DLQ

Tous les échanges entre `MinIO`, le worker `DL Multimodal` et le moteur `ML FinOps` transitent par le *Topic Exchange* durable `clia.events` avec routage par clé (`doc.uploaded`, `dl.hitl.review`, `finops.anomaly.detected`) sur 3 files métier (`dl.ingest`, `dl.hitl.review`, `finops.anomalies`) adossées à une **Dead-Letter Exchange (`clia.dlx`)** et une **Dead-Letter Queue quorum (`clia.dlq`)**, garantissant `0 %` de perte de message en cas de panne pod.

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
sum by (namespace) (
  max by (pod, namespace) (
    rate(container_cpu_usage_seconds_total{namespace=~"tenant-.*"}[5m])
  ) * 0.0316
  +
  max by (pod, namespace) (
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

**URL de base locale :** `http://api.localtest.me/api/v1` (ou `http://127.0.0.1:8000/api/v1` via `local_server.py`)  
**Authentification obligatoire :** En-tête `Authorization: Bearer <JWT_KEYCLOAK>` (`tenant_id` extrait exclusivement de la signature JWT).

#### `POST /api/v1/documents/ingest` — Classification DL Multimodale, DLP PII & Routage HITL DL

**Corps de requête :**

| Champ | Type | Requis | Description |
|---|---|---|---|
| `filename` | `string` | Oui | Nom du fichier soumis |
| `mime_type` | `string` | Non | Type MIME (défaut : `"application/pdf"`) |
| `text` | `string` | Non | Texte natif extrait du document |
| `ocr_text` | `string` | Non | Texte issu de l'OCR pour images / scans |
| `visual_tags` | `array<string>` | Non | Tags visuels issus d'OpenCLIP |

**Exemple de requête :**

```bash
curl -X POST http://127.0.0.1:8000/api/v1/documents/ingest \
  -H "Authorization: Bearer $KEYCLOAK_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "bilan_q4_2026.pdf",
    "mime_type": "application/pdf",
    "text": "Analyse budget finops et bilan trimestriel comptable."
  }'
```

**Réponse (`200 OK`) :**

```json
{
  "doc_id": "doc-a1b2c3d4e5",
  "tenant_id": "finance",
  "filename": "bilan_q4_2026.pdf",
  "mime_type": "application/pdf",
  "modality": "text_document",
  "domain_label": "Finance",
  "sensitivity_level": "C1",
  "confidence_score": 0.9,
  "pii_detected": false,
  "pii_types": [],
  "pii_matches": [],
  "quarantined": false,
  "remediation_action": "STORE_CLASSIFIED",
  "target_bucket": "tenant-finance-hot",
  "s3_tags": {
    "domain": "Finance",
    "sensitivity": "C1",
    "pii_detected": "false",
    "storage_tier": "hot",
    "status": "classified"
  }
}
```

#### `GET /api/v1/tenants/{tenant_id}/finops/forecast` — Prévision ML J+30, Right-Sizing OpenTofu & Tiering S3

**Exemple de requête :**

```bash
curl -X GET "http://127.0.0.1:8000/api/v1/tenants/finance/finops/forecast" \
  -H "Authorization: Bearer $KEYCLOAK_TOKEN"
```

**Réponse (`200 OK`) :**

```json
{
  "tenant_id": "finance",
  "horizon_days": 30,
  "backtest_mape_pct": 3.18,
  "monthly_budget_usd": 12.5,
  "predicted_cost_usd": 15.67,
  "confidence_interval_90": [15.13, 16.81],
  "budget_overrun_risk": true,
  "idle_waste_30d_usd": 8.15,
  "recommended_rightsizing": {
    "current_cpu_request": "500m",
    "recommended_cpu_request": "425m",
    "current_ram_request": "512Mi",
    "recommended_ram_request": "418Mi",
    "estimated_monthly_saving_usd": 1.98,
    "opentofu_diff": "--- infra/opentofu/variables.tf (tenant=finance)\n- cpu_request = \"500m\"\n+ cpu_request = \"425m\"\n- ram_request = \"512Mi\"\n+ ram_request = \"418Mi\""
  },
  "s3_tiering_summary": {
    "objects_hot": 272,
    "objects_to_warm": 41,
    "objects_to_cold": 87,
    "estimated_saving_pct": 32.63,
    "roc_auc": 0.905
  }
}
```

**Codes d'erreur API :** `401` (JWT absent/invalide), `403` (tentative d'accès cross-tenant sur `/context` ou `/finops/forecast`), `400` (payload invalide).

---

## 6. Exigences Non-Fonctionnelles, Sécurité Zero-Trust, Conformité et Chaos Engineering

### 6.1 Matrice des Exigences Non-Fonctionnelles (NFR)

| Catégorie | ID | Exigence Vérifiable | Mécanisme de Garantie |
|---|---|---|---|
| **Sécurité Zero-Trust** | `NFR-SEC-01` | Aucune communication réseau inter-tenants, aucun conteneur privilégié (`root`), chiffrement SSE-S3 au repos et JWT obligatoire. | `NetworkPolicy` Default-Deny, `Kyverno` en mode `Enforce`, `Keycloak` OIDC, MinIO SSE-S3. |
| **Conformité Données** | `NFR-CMP-01` | Conformité **RGPD** et **Loi marocaine n° 09-08** : détection PII systématique, quarantaine automatique `C3`, inférence DL locale souveraine. | Worker DLP ONNX INT8, bucket `quarantine`, `redact_pii()`, audit PostgreSQL `FORCE RLS`. |
| **Performance** | `NFR-PRF-01` | Quantification CPU ONNX INT8 réduisant l'empreinte des poids de `>= 40 %` à fidélité `>= 0.99` ; inférence ML anti-*Noisy Neighbor* `< 1 ms`. | Quantification symétrique INT8 par canal, Autoencoder léger CPU. |
| **Résilience** | `NFR-RES-01` | Tolérance totale à la coupure temporaire du worker DL sans perte de fichier ni d'événement (`0 %` perte). | Queues durables RabbitMQ + `clia.dlx` + quorum `clia.dlq` + retries. |
| **Observabilité** | `NFR-OBS-01` | Corrélation de bout en bout (infra, S3, DLP/ONNX, FinOps) via labels `finops.cloud/tenant` et `cost-center`. | `Prometheus`, `OpenCost`, `MLflow`, `Evidently AI`, 3 dashboards `Grafana`. |
| **Portabilité & Coût** | `NFR-FIN-01` | Reproductibilité complète sur poste étudiant (16 Go RAM) via `make up` à `0 €` et portabilité Cloud via OpenTofu/Helm. | `k3d`, `OpenTofu`, `Helm`, compatibilité S3 (MinIO / Cloudflare R2). |
| **Sobriété (GreenOps)** | `NFR-GRN-01` | Réduction mesurable de la RAM d'inférence DL (`-74,74 %` poids) et du volume de stockage chaud inactif (`-32,63 %`). | Quantification ONNX INT8, Right-Sizing `P95 × 1.20` et tiering S3 ML. |

### 6.2 Plan de Recette et Chaos Engineering (4 Scénarios Live de Soutenance)

| Scénario | Objectif Prouvé | Action Exécutée en Live | Résultat Attendu (Critère de Succès) |
|---|---|---|---|
| **S1 — Onboarding & Zero-Trust** | Provisioning déclaratif `< 2 min` et isolation stricte | Validation module `extra_tenants` OpenTofu, `NetworkPolicy` Default-Deny, `ResourceQuota` et `3` ClusterPolicies **Kyverno** `Enforce`. | Onboarding prêt `< 120 s` ; trafic inter-tenant bloqué ; pod non conforme rejeté par Kyverno. |
| **S2 — Pipeline DL Multimodal, DLP & HITL DL** | Classification, conformité RGPD/09-08 et gestion d'incertitude | Soumission de 3 fichiers : (1) rapport Q4 propre, (2) facture scannée CIN + IBAN (`C3`), (3) document ambigu ($p_{\max} < 0.80$). | (1) `STORE_CLASSIFIED` ; (2) déplacé vers `tenant-finance-quarantine` ; (3) CloudEvent `dl.hitl.review` validé JSON Schema. |
| **S3 — Chaos Résilience Asynchrone (DLQ)** | Tolérance aux pannes (`0 %` perte de message) | Simulation panne worker DL (`replicas=0`), envoi de 5 messages sur `dl.ingest`, bascule après 3 échecs vers `clia.dlq`, puis reprise. | `5/5` messages préservés dans `clia.dlq` puis rejoués intégralement (**`0.0 %` perte**). |
| **S4 — Attaque Noisy Neighbor & Pipeline ML FinOps** | Détection ML, prévision J+30, Right-Sizing & Tiering S3 | Injection d'anomalies CPU/RAM/S3 → benchmark 3 modèles ML → émission CloudEvent `finops.anomaly` → prévision J+30 OpenTofu + Tiering S3 ML. | `autoencoder_onnx` (`F1 >= 0.85`), CloudEvent `finops-anomaly` valide, `MAPE <= 15 %`, diff OpenTofu prêt et économie S3 `>= 25 %`. |

---

## 7. Gouvernance Agile Scrum sous Jira Cloud Free (4 Étudiants — 3 Semaines)

### 7.1 Répartition des Rôles et Matrice RACI (Équipe de 4 Étudiants)

| Membre | Rôle Principal & Casquette Agile | Périmètre Technique Propriétaire |
|---|---|---|
| **M1** | **Lead Cloud Architect & Scrum Master** | Cluster `k3d`, `Traefik`, modules IaC `OpenTofu` / `Helm`, `Kyverno`, `NetworkPolicy`, CI/CD `GitHub Actions`, administration Jira & Chaos réseau. |
| **M2** | **Lead SecOps, Stockage S3 & Plateforme SaaS** | `Keycloak` OIDC/RBAC, `MinIO S3` (buckets, SSE, quarantaine, ILM, sync optionnelle Cloudflare R2), `RabbitMQ` + DLQ, `PostgreSQL` RLS, déploiement apps `FileBrowser`. |
| **M3** | **Lead Deep Learning Multimodal, DLP & ONNX** | API Gateway FastAPI/JWT, contrats CloudEvents, extraction multimodale (`PyMuPDF`/`RapidOCR`/`OpenCLIP`), DLP PII RGPD/Loi 09-08, quantification **ONNX INT8**, `MLflow` & file HITL DL. |
| **M4** | **Lead Machine Learning, FinOps Prédictif & Observabilité** | `Prometheus` + `cAdvisor` + `kube-state-metrics` + `OpenCost`, benchmark 3 modèles ML *Noisy Neighbor*, prévision coûts J+30 & Right-Sizing OpenTofu, ML Tiering S3 (RFM), 3 dashboards `Grafana` & `Evidently AI`. |

**Matrice RACI** (`R` = Réalise, `A` = Approuve/Responsable final, `C` = Consulté, `I` = Informé) :

| Livrable / Chantier | M1 (Cloud/SM) | M2 (SecOps/S3) | M3 (Deep Learning) | M4 (ML/FinOps) |
|---|---|---|---|---|
| Socle Kubernetes `k3d`, OpenTofu, Kyverno & CI/CD | **R / A** | C | I | C |
| Keycloak OIDC, MinIO S3/ILM, RabbitMQ DLQ & SaaS | C | **R / A** | C | C |
| Contrats JSON CloudEvents & Taxonomie Labels FinOps | C | C | **R** | **R / A** |
| Pipeline DL Multimodal, DLP ONNX INT8 & HITL DL | I | C | **R / A** | C |
| Moteur ML FinOps (Anomalies, J+30, Right-Sizing, Tiering S3) | C | C | C | **R / A** |
| Dashboards Grafana, MLflow & Rapports Evidently AI | I | I | C | **R / A** |
| Tests Chaos Engineering, Rapport d'Audit IGOV & Soutenance | **R / A** | **R** | **R** | **R** |

### 7.2 Configuration Optimale de Jira Cloud Free

1. **Projet & Clé :** projet Scrum nommé `Cloud-IA Multi-Tenant FinOps`, clé `CLIA`, 5 comptes actifs (M1–M4 + encadrant).
2. **Workflow Scrum :** `To Do` → `In Progress` → `In Review (PR + CI)` → `QA / Chaos Test` → `Done`.
3. **Composants Jira :** `CaaS-IaC-Networking`, `Security-IAM-Storage`, `DL-Multimodal-ONNX`, `ML-FinOps-Observability`, `Chaos-Audit-Demo`.
4. **Intégration GitHub for Atlassian & Smart Commits :** liaison du dépôt GitHub au site Jira Free ; chaque branche et PR référence la clé Jira (`feat/CLIA-20-onnx-int8`).

### 7.3 Workflow Agile Scrum & CI/CD sur 3 Semaines (21 Jours)

```mermaid
flowchart LR
    subgraph S1["Sprint 1 - Semaine 1 (J1-J7): Socle Cloud, Zero-Trust & Contrats (36 SP)"]
        S1A["M1: Cluster k3d + Traefik + OpenTofu Multi-Tenant (10 SP)"]
        S1B["M2: Keycloak OIDC + MinIO S3 + RabbitMQ DLQ + Postgres RLS (10 SP)"]
        S1C["M3/M4: Contrats JSON + API JWT + Prometheus/OpenCost + Dataset ML (16 SP)"]
        S1G(("Gate J7: 2 Tenants isoles + Flux S3->RMQ + Metriques live"))
        S1A --> S1G
        S1B --> S1G
        S1C --> S1G
    end

    subgraph S2["Sprint 2 - Semaine 2 (J8-J14): Pipelines DL ONNX & ML FinOps (35 SP)"]
        S2A["M1/M2: Kyverno + CI GitHub + Apps SaaS SSO/S3 + ILM/R2 (16 SP)"]
        S2B["M3: DL Multimodal OCR/CLIP + DLP 09-08 + ONNX INT8 + HITL DL (8 SP)"]
        S2C["M4: Benchmark 3 ML Anomalies + Prevision J+30 + ML Tiering S3 (11 SP)"]
        S2G(("Gate J14: Pipelines DL & ML valides + Benchmarks reproductibles"))
        S2A --> S2G
        S2B --> S2G
        S2C --> S2G
    end

    subgraph S3["Sprint 3 - Semaine 3 (J15-J21): Observabilite, Chaos & Soutenance (19 SP)"]
        S3A["M4: 3 Dashboards Grafana + Rapports Data Drift Evidently (3 SP)"]
        S3B["M1/M2/M3: Chaos S1-S4 + Audit IGOV + Makefile + Demo Live 3D (16 SP)"]
        S3G(("Gate J21: Soutenance Live 0 Euro Reproductible"))
        S3A --> S3G
        S3B --> S3G
    end

    S1G --> S2
    S2G --> S3
```

### 7.4 Cadencement des Cérémonies Scrum & DoR / DoD

| Cérémonie Scrum | Fréquence | Durée | Sortie Concrète dans Jira |
|---|---|---|---|
| **Sprint Planning** | J1, J8, J15 (matin) | `45 min` | Sprint Backlog verrouillé, capacités vérifiées, dépendances mappées. |
| **Daily Stand-up** | Quotidien (09h15) | `10 min` | Mise à jour statuts Board Jira, levée immédiate des blocages. |
| **Point d'Intégration Technique** | J4, J11, J18 | `30 min` | Validation des contrats inter-services (`S3 → RMQ → DL`, `Prom → ML`). |
| **Sprint Review & Retrospective** | J7, J14, J20 | `65 min` | Démonstration sur `make up` / tests E2E + 2 actions d'amélioration. |

- **Definition of Ready (DoR) :** Story rattachée à une Epic, estimée en Fibonacci (`3` ou `5` SP), critères d'acceptation testables et contrats d'interface validés.
- **Definition of Done (DoD) :** PR relue, CI GitHub Actions verte (`ruff`, `unittest`, `tofu validate`, `Trivy 0 CVE`), conformité Kyverno vérifiée et preuve attachée au ticket Jira.

### 7.5 Backlog Produit Complet (5 Epics — 22 Tickets — 90 SP)

Synchronisé exactement avec [jira_backlog_3semaines.csv](./jira_backlog_3semaines.csv) :

| Membre | Sprint 1 | Sprint 2 | Sprint 3 | Total Individuel | Part d'Équipe |
|---|---:|---:|---:|---:|---:|
| **M1 (Cloud / SM)** | 10 SP | 8 SP | 8 SP | **26 SP** | `28.9 %` |
| **M2 (SecOps / S3)** | 10 SP | 8 SP | 8 SP | **26 SP** | `28.9 %` |
| **M3 (Deep Learning)** | 8 SP | 8 SP | — *(co-validation Chaos/Demo)* | **16 SP** | `17.8 %` |
| **M4 (ML / FinOps)** | 8 SP | 11 SP | 3 SP | **22 SP** | `24.4 %` |
| **Total Équipe** | **36 SP** | **35 SP** | **19 SP** | **90 SP** | **`100 %`** |

| Clé | Type | Sprint | Owner | SP | Résumé |
|---|---|---|---|---:|---|
| `CLIA-1` | **Epic** | S1–S2 | M1 | 18 | **Socle Cloud-Native, Migration Multi-Tenant & Policy-as-Code** |
| `CLIA-2` | **Epic** | S1–S2 | M2 | 18 | **Sécurité Zero-Trust, Stockage Objet S3 Sécurisé & Bus Asynchrone** |
| `CLIA-3` | **Epic** | S1–S2 | M3 | 16 | **Pipeline Deep Learning Multimodal, DLP ONNX INT8 & HITL** |
| `CLIA-5` | **Epic** | S1–S3 | M4 | 22 | **ML FinOps Prédictif, Tiering S3 Intelligent & Observabilité** |
| `CLIA-6` | **Epic** | S3 | M1 | 16 | **Chaos Engineering, Audit IGOV & Soutenance Live** |
| `CLIA-7`..`CLIA-10` | Tasks/Stories | Sprint 1 | M1/M2 | 20 | Cluster `k3d`, module OpenTofu multi-tenant, MinIO S3 + RabbitMQ DLQ, Keycloak OIDC + PostgreSQL RLS |
| `CLIA-11`..`CLIA-14` | Tasks/Stories | Sprint 1 | M3/M4 | 16 | Contrats JSON CloudEvents, API Gateway JWT, stack Prometheus/OpenCost, générateur FinOps & S3 RFM |
| `CLIA-15`..`CLIA-18` | Tasks/Stories | Sprint 2 | M1/M2 | 16 | Kyverno Enforce, CI/CD GitHub Actions + Trivy, FileBrowser SSO/S3, MinIO ILM + Cloudflare R2 |
| `CLIA-19`..`CLIA-20` | Stories | Sprint 2 | M3 | 8 | Worker DL Multimodal + DLP PII 09-08 + quarantaine, quantification ONNX INT8 & routage HITL DL |
| `CLIA-22`..`CLIA-24` | Stories | Sprint 2 | M4 | 11 | Benchmark 3 modèles *Noisy Neighbor*, prévision J+30 + Right-Sizing OpenTofu, Tiering S3 ML RFM |
| `CLIA-27`..`CLIA-29`, `CLIA-31`..`CLIA-32` | Tasks/Stories | Sprint 3 | M1–M4 | 19 | 3 Dashboards Grafana + Evidently Drift, Chaos S1–S4, reproductibilité `Makefile`, Audit IGOV & Soutenance |

### 7.6 Registre des Risques Projet et Plans de Mitigation

| Risque | Probabilité | Impact | Stratégie de Mitigation Opérationnelle |
|---|---|---|---|
| **Saturation RAM locale (> 12 Go Docker)** | Faible | Élevé | Architecture sobre (6 charts Helm, `FileBrowser 64 Mi`, `ONNX INT8`) tenant dans `~3.5–6.9 GiB` RAM. |
| **Blocage inter-équipe Sprint 1 → Sprint 2** | Moyenne | Élevé | Contrats JSON CloudEvents et générateur synthétique figés dès J3 (`CLIA-11`/`CLIA-14`). |
| **Faux négatif DLP ou incertitude DL sur document ambigu** | Moyenne | Élevé | Validateurs déterministes RGPD/09-08 prioritaires + routage automatique HITL DL (`p_max < 0.80` / `H_norm > 0.45`). |
| **Panne réseau le jour de la soutenance** | Moyenne | Élevé | Architecture **100 % offline-capable** (`unittest`, benchmarks ML/DL/Drift, Chaos 4/4, `local_server.py` + Studio 3D `/3d`). |

---

## 8. Arborescence du Dépôt, Reproductibilité et Importation Jira

### 8.1 Structure du Monorepo Git

```text
cloud-ia-minisaas/
├── Makefile                          # Orchestration 1-commande (make up, onboard-tenant, test, ai-benchmarks, demo-chaos, down)
├── README.md                         # Guide rapide d'installation et demonstration
├── CAHIER_DES_CHARGES_CLOUD_IA.md    # Present cahier des charges technique et fonctionnel
├── jira_backlog_3semaines.csv        # Backlog Scrum 3 semaines (5 Epics, 22 tickets, 90 SP)
├── contracts/
│   ├── cloudevents/                  # doc-uploaded, dl-hitl-review, finops-anomaly JSON Schemas
│   └── finops/                       # Taxonomie labels Prometheus FOCUS
├── infra/
│   ├── k3d/cluster-config.yaml       # Cluster 1 server + 2 agents + mapping ports Traefik
│   ├── opentofu/                     # Socle plateforme + module declaratif multi-tenant
│   ├── kyverno/                      # 3 ClusterPolicies Zero-Trust & labels FinOps
│   ├── helm/                         # 6 values allegees (Keycloak, MinIO, RabbitMQ, Postgres, Prom/Grafana, OpenCost)
│   └── data/                         # PostgreSQL 16 RLS, RabbitMQ DLQ, MinIO ILM & Cloudflare R2, Keycloak realm
├── services/
│   ├── api-gateway/                  # FastAPI + validation JWT Keycloak + endpoints DL & FinOps ML
│   ├── dl-multimodal/                # DLP PII RGPD/09-08, classification multimodale, ONNX INT8 & HITL DL
│   └── finops-ml/                    # Generateur 60j, anomalies (IF/LOF/AE), prevision J+30 & Tiering S3 RFM
├── observability/
│   ├── prometheus/                   # Regles PromQL FinOps & alertes Noisy Neighbor
│   ├── grafana/dashboards/           # 3 dashboards JSON (01-finops-s3-tiering, 02-dl-dlp-onnx, 03-sre-noisy-neighbor)
│   └── evidently/                    # Script Data Drift statistique KS/PSI + rapport HTML
├── tests/
│   ├── test_sprint1_contracts.py     # Validation IaC, Kyverno, Helm, RLS, RabbitMQ, CloudEvents & JWT
│   ├── test_sprint2_ai_finops.py     # Tests empiriques ML FinOps, DL/DLP ONNX, Grafana & Drift
│   ├── test_sprint3_chaos_and_resilience.py # Validation automatisee des 4 scenarios Chaos
│   ├── test_api_e2e_live.py          # Tests E2E HTTP live sur local_server.py
│   └── chaos/                        # Suite reproductible des 4 scenarios Chaos Engineering
└── .github/workflows/ci.yml          # Ruff, 26 tests, OpenTofu validate, Trivy v0.36.0 & Docker smoke test
```

### 8.2 Commandes de Reproductibilité (`Makefile`)

**Prérequis poste local :** Docker Engine `>= 24.0` (10–12 Go RAM alloués), `k3d >= 5.6`, `kubectl`, `helm >= 3.14`, `opentofu >= 1.7`, `python >= 3.11`.

```bash
make test             # Execute les 26 tests automatises (contrats, ML FinOps, DL ONNX, E2E HTTP, Chaos)
make ai-benchmarks    # Regenere les datasets et benchmarks ML FinOps, ONNX INT8 & Data Drift Evidently
make demo-chaos       # Execute et valide les 4 scenarios de Chaos Engineering
make up               # Demarre k3d + OpenTofu + Kyverno + 6 charts Helm
make onboard-tenant TENANT=audit COST_CENTER=cc-audit-01
make down             # Supprime proprement le cluster local k3d
```

### 8.3 Procédure d'Importation du Backlog dans Jira Cloud Free

1. Créer un projet **Scrum** avec la clé `CLIA` dans votre site Atlassian Free.
2. Aller dans **Paramètres Jira → Système → Importation à partir d'un système externe → CSV**.
3. Sélectionner `jira_backlog_3semaines.csv` (`UTF-8`, séparateur `,`), mapper les colonnes et lancer l'import.
4. Activer le **Sprint 1** et connecter le dépôt GitHub via **Apps → GitHub for Atlassian**.

### 8.4 Références Normatives et Documentation Officielle

- **Atlassian Jira Cloud Pricing (Free Plan)** : [https://www.atlassian.com/software/jira/pricing](https://www.atlassian.com/software/jira/pricing)
- **Cloudflare R2 Pricing (Free Tier & Zero Egress)** : [https://developers.cloudflare.com/r2/pricing/](https://developers.cloudflare.com/r2/pricing/)
- **FinOps Foundation — FOCUS Specification** : [https://focus.finops.org/](https://focus.finops.org/)
- **NIST SP 800-207 — Zero Trust Architecture** : [https://csrc.nist.gov/publications/detail/sp/800-207/final](https://csrc.nist.gov/publications/detail/sp/800-207/final)
- **CNCF Cloud Native Landscape & OpenCost** : [https://www.opencost.io/](https://www.opencost.io/)
- **Loi marocaine n° 09-08 relative à la protection des données à caractère personnel (CNDP)** : [https://www.cndp.ma/](https://www.cndp.ma/)
