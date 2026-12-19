# Rapport Final de Mini-Projet — Cloud Computing

## Migration et Déploiement Cloud-Native d'une Plateforme Collaborative Multi-Locataires (Mini-SaaS) Augmentée par l'IA (ML & DL) et Gouvernance FinOps Prédictive (`CLIA`)

| Champ | Information |
|---|---|
| **Module** | Cloud Computing — Semestre 3 |
| **Intitulé du projet** | Plateforme Collaborative Multi-Locataires (`CLIA Mini-SaaS`) : Architecture Cloud-Native, Stockage Objet Sécurisé, IA Bi-Modale (**Machine Learning FinOps** & **Deep Learning Multimodal/DLP**) |
| **Équipe projet** | 4 étudiants (`M1`, `M2`, `M3`, `M4`) |
| **Dépôt GitHub (Public)** | [zaitouniabdel-ui/cloud-ia-minisaas](https://github.com/zaitouniabdel-ui/cloud-ia-minisaas) |
| **Suivi Agile Jira Cloud** | [abdelilah-zaitouni.atlassian.net (`CLIA`)](https://abdelilah-zaitouni.atlassian.net/jira/software/c/projects/CLIA/summary) — `5` Epics, `22` Stories/Tasks (`90 SP`) |
| **Budget constaté** | **0,00 € / 0,00 MAD** (100 % Open-Source & Free Tiers vérifiés) |
| **Version & Date** | Version `2.1` (Architecture IA Bi-Modale ML & DL + Portail Collaboratif Multi-Entreprises SSE) — 19 décembre 2026 |

> [!NOTE]
> Ce rapport académique est accompagné de ses exports bureautiques régénérés à l'identique : [RAPPORT_FINAL_CLOUD_COMPUTING.docx](./RAPPORT_FINAL_CLOUD_COMPUTING.docx) et [RAPPORT_FINAL_CLOUD_COMPUTING.pdf](./RAPPORT_FINAL_CLOUD_COMPUTING.pdf).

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

L'adoption du Cloud Computing par les organisations repose souvent, dans une première phase, sur une migration *Lift-and-Shift* (**Rehost**) consistant à déplacer une application monolithique existante vers des machines virtuelles sans refonte architecturale. Cette approche reproduit dans le Cloud les limites structurelles des systèmes hérités : couplage fort au système de fichiers POSIX local, absence d'isolation fine entre départements ou clients (*tenants*), vulnérabilité à l'effet *Noisy Neighbor* (un locataire saturant les ressources partagées), absence de contrôle automatisé des données sensibles et dérive incontrôlée des coûts d'infrastructure.

La problématique centrale de ce mini-projet est la suivante :

> **Comment concevoir, déployer et gouverner une plateforme collaborative multi-locataires (Mini-SaaS) Cloud-Native, reproductible à coût financier nul (`0 €`) sur un poste étudiant tout en étant portable vers le Cloud public, garantissant une isolation *Zero-Trust* stricte entre locataires, la conformité RGPD / Loi marocaine n° 09-08 et une optimisation prédictive des ressources (FinOps) assistée par le Machine Learning et le Deep Learning ?**

Pour y répondre, notre équipe a conçu et mis en œuvre **CLIA Mini-SaaS** selon une stratégie **Replatform + Refactor Cloud-Native** : séparation du plan de contrôle mutualisé et des espaces locataires isolés, stockage objet S3, bus événementiel asynchrone, gouvernance *Policy-as-Code*, observabilité Prometheus/Grafana et intégration d'une chaîne **IA Bi-Modale** (**Machine Learning FinOps** et **Deep Learning Multimodal/DLP ONNX INT8** avec revue humaine d'incertitude HITL DL).

---

## 2. Objectifs du projet

Le projet poursuit quatre objectifs principaux, déclinés en indicateurs mesurables (**KPI / SLO**) vérifiés tout au long de la réalisation :

1. **Concevoir une architecture Cloud-Native multi-locataires reproductible :** provisionnement déclaratif par *Infrastructure as Code* (`OpenTofu` + `Helm`) sur un cluster Kubernetes local multi-nœuds (`k3d`), calibré sous un budget strict de **12 Go de RAM** et portable sans modification applicative vers des offres Cloud gratuites.
2. **Garantir une isolation *Zero-Trust* et la conformité réglementaire (RGPD / Loi 09-08) :** défense en profondeur sur quatre couches (réseau `NetworkPolicy`, admission `Kyverno`, identité OIDC `Keycloak`, base `PostgreSQL 16 FORCE RLS` + buckets S3 cloisonnés) complétée par un pipeline Deep Learning de classification multimodale et détection DLP des données personnelles sensibles (CIN, IBAN marocain, cartes bancaires).
3. **Intégrer le Machine Learning FinOps et le Deep Learning optimisé CPU au cycle de vie Cloud :** détection d'anomalies *Noisy Neighbor*, prévision de consommation à J+30, *Right-Sizing* Kubernetes OpenTofu, classification prédictive des classes de stockage S3 (Hot/Warm/Cold) et quantification CPU `ONNX INT8` avec routage d'incertitude HITL DL.
4. **Démontrer la solution par la pratique :** déploiement réel sur Kubernetes, pipeline CI/CD DevSecOps automatisé (`GitHub Actions` + `Trivy`), suite de tests E2E HTTP live et 4 scénarios de *Chaos Engineering*.

| Domaine | Indicateur (KPI / SLO) | Cible Initiale | Résultat Mesuré | Statut |
|---|---|---:|---:|---|
| **Empreinte Cloud Locale** | Budget plateforme Helm (6 charts) & cluster `k3d` 3 nœuds | `<= 12.0 GiB` | `1.81 GiB` req / `3.50 GiB` lim Helm | **Atteint** |
| **Isolation Réseau L3/L4** | Flux cross-tenant `tenant-finance` → `tenant-tech` en live | `0` fuite | **Bloqué en direct** (`Connection refused`) | **Atteint** |
| **Isolation Base SQL** | Accès croisé sous `PostgreSQL 16 FORCE RLS` en live | `0` ligne | `finance: 1` / **`tech: 0` ligne** | **Atteint** |
| **Admission *Zero-Trust*** | Rejet pod non conforme (`:latest`, root, sans labels) | `100 %` bloqué | **Bloqué en live** par 3 `ClusterPolicy` Kyverno | **Atteint** |
| **Qualité & Sécurité CI/CD** | Tests unitaires/E2E, Ruff, OpenTofu, Trivy `CRITICAL/HIGH` | `100 %` / `0 CVE` | **`27 / 27 OK`**, **`0` CVE**, CI verte | **Atteint** |
| **Collaboration Temps Réel & RBAC** | Diffusion SSE intra-équipe, 0 fuite cross-tenant, RBAC `403/200` | `0` fuite | **Vérifié 2 onglets live** (SSE + commentaires + validation RBAC) | **Atteint** |
| **ML Anti-*Noisy Neighbor*** | Meilleur F1-Score parmi 3 modèles (`IF`, `LOF`, `Autoencoder`) | `>= 0.85` | **`0.8732`** (`PR-AUC = 1.0000`, `FPR = 0.61 %`) | **Dépassé** |
| **ML FinOps J+30 & S3** | Erreur `MAPE` prévision & économie Tiering S3 (RFM, 3 sociétés) | `<= 15 %` / `>= 25 %` | **`4.46 %` MAPE** / **`-26.07 %`** global (**`-32.67 %`** Resto B, `AUC = 0.8764`) | **Dépassé** |
| **DL ONNX INT8 & Chaos** | Réduction poids RAM / fidélité cosinus / perte messages DLQ | `-40 %` / `>= 0.99` / `0 %` | **`-74.74 %`** / **`0.99988`** / **`0.0 %` perte (4/4 PASS)** | **Dépassé** |
| **Coût Financier Total** | Dépense Cloud, licences et outils Agile | `0.00 €` | **`0.00 €`** (100 % OSS & Free Tiers) | **Atteint** |

---

## 3. Présentation des concepts Cloud Computing et technologies utilisées

### 3.1 Concepts fondamentaux du Cloud Computing mobilisés

Le projet met en pratique les piliers structurants de l'ingénierie Cloud moderne :

- **Modèles de service (`IaaS` / `CaaS` / `PaaS` / `SaaS`) :** le socle Docker/WSL2 émule la couche matérielle virtualisée ; `k3d` (`k3s` certifié CNCF) fournit une couche **CaaS** (*Container-as-a-Service*) ; `PostgreSQL`, `MinIO`, `RabbitMQ` et `Keycloak` composent les services managés **PaaS** de données et d'identité ; enfin, chaque locataire dispose de son portail collaboratif isolé **SaaS** (`FileBrowser` + API ML/DL).
- **Modèle de déploiement hybride « *Local-First, Cloud-Portable* » :** plutôt que de dépendre d'un fournisseur propriétaire payant, la plateforme utilise exclusivement des API ouvertes standards (Kubernetes, S3, OIDC, AMQP, PromQL). Les mêmes manifests `OpenTofu` et `Helm` peuvent cibler un cluster local `k3d` ou des offres gratuites Cloud (Oracle Cloud OKE Always Free, Cloudflare R2 Free).
- **Architecture Multi-Tenant hybride (*Bridge-Silo*) :** entre le modèle *Silo* pur (1 cluster par client, trop coûteux) et le modèle *Pool* pur (risque élevé de fuite de données), CLIA retient un compromis *Bridge-Silo* : un plan de contrôle mutualisé, mais un cloisonnement strict par locataire dans chaque couche (`Namespace`, `NetworkPolicy`, `ResourceQuota`, `Bucket S3`, groupe `OIDC` et `FORCE RLS` SQL).
- ***Infrastructure as Code* (IaC) & *Policy-as-Code* :** l'état cible de l'infrastructure est versionné dans Git (`OpenTofu`, `Helm`), garantissant reproductibilité et idempotence, tandis que `Kyverno` applique automatiquement les règles de sécurité et de gouvernance dès l'admission des pods.
- **Sécurité *Zero-Trust* (NIST SP 800-207) :** aucun flux réseau, aucun pod ni aucun appel d'API n'est présumé fiable par défaut ; l'identité `tenant_id` est systématiquement vérifiée côté serveur depuis un jeton JWT signé.
- **Observabilité & FinOps (`FOCUS`) :** les métriques techniques (`cAdvisor`, `kube-state-metrics`) étiquetées par `finops.cloud/tenant` et `finops.cloud/cost-center` sont traduites en coûts virtuels par locataire (`OpenCost` + règles PromQL) afin de piloter le *Right-Sizing* et le tiering S3.
- **Découplage asynchrone & Résilience :** les traitements lourds (extraction documentaire, DLP, anomalies ML) transitent par `RabbitMQ` avec *Dead Letter Exchange/Queue* (`clia.dlq`) afin de tolérer les pannes sans perte de message.

### 3.2 Stack technologique retenue (100 % Open-Source / 0 €)

| Couche | Technologie Retenue | Licence | Rôle dans la Plateforme | Alternative Cloud Free Portable |
|---|---|---|---|---|
| **Orchestration CaaS** | `k3d v5.9.0` (`k3s v1.31.4`) | Apache-2.0 | Cluster Kubernetes 3 nœuds (1 server + 2 agents) + Traefik Ingress | Oracle Cloud OKE Always Free |
| **IaC & Packaging** | `OpenTofu v1.13` + `Helm v4.3` | MPL-2.0 / Apache-2.0 | Provisioning déclaratif des namespaces, quotas, réseaux et 6 charts | Identique (providers K8s/Helm) |
| **Policy-as-Code** | `Kyverno 3.3.7` | Apache-2.0 | Admission webhook *Zero-Trust* (`Enforce` sur 3 `ClusterPolicy`) | Identique sur tout cluster K8s |
| **Identité & SSO** | `Keycloak 26.0.7` (OIDC) | Apache-2.0 | Authentification OIDC/PKCE, claims `tenant_id` et `cost_center` | Auth0 Free Tier |
| **Application SaaS** | `FileBrowser v2.32.0` + `FastAPI` | Apache-2.0 / MIT | Portail collaboratif par locataire (`~64 Mi` req) + API Gateway Section 5.4 | Déploiement identique |
| **Stockage Objet S3** | `MinIO` (`bitnamilegacy`) | AGPL-3.0 | Buckets isolés Hot/Warm/Cold/Quarantine, ILM et sync DR R2 | Cloudflare R2 Free (`10 Go`, `0 \$` egress) |
| **Bus Événementiel** | `RabbitMQ 4.0.5` (AMQP + DLQ) | MPL-2.0 | Exchange `clia.events`, 3 files métier + `clia.dlq` quorum | CloudAMQP Little Lemur Free |
| **Base de Données** | `PostgreSQL 16.6` (`FORCE RLS`) | PostgreSQL | Métadonnées documents, file `hitl_reviews`, accès S3 RFM, prévisions FinOps | Neon / Supabase Free Tier |
| **IA Bi-Modale (ML & DL)** | `scikit-learn`, `NumPy/SciPy`, `ONNX Runtime INT8` | BSD / MIT | Anti-*Noisy Neighbor*, Forecast J+30, S3 RFM, DL Multimodal, DLP 09-08, HITL DL | Containers Python CPU portables |
| **Observabilité & FinOps** | `Prometheus`, `Grafana v13.3`, `OpenCost 1.121.5`, Drift KS/PSI | Apache-2.0 | Télémétrie, attribution des coûts FOCUS, 3 dashboards CLIA, Data Drift | Grafana Cloud Free Tier |
| **DevSecOps & Agile** | `GitHub Actions`, `Trivy v0.36.0`, `Ruff`, `Codespaces`, `Jira Free` | Free Public | CI 5 jobs, scan IaC/Docker `0 CVE`, devcontainer 1-clic, Scrum `CLIA` | — |

---

## 4. Conception et architecture de la solution

### 4.1 Architecture globale en 7 couches

L'architecture est structurée en sept couches logiques découplées, déployées dans des namespaces Kubernetes dédiés (`platform-core`, `platform-data`, `ai-platform`, `finops-ml`, `monitoring`, `kyverno`, `tenant-societe-ee`, `tenant-telecom-a`, `tenant-restaurant-b`).

```mermaid
flowchart TB
    subgraph L1["Couche 1-2 — Locataires, Edge & Zero-Trust"]
        U1["Société E&E · Télécom A · Restaurant B<br/>Portails collaboratifs SSE + FileBrowser (64Mi)"]
        KC["Keycloak 26 SSO<br/>OIDC JWT (tenant_id, cost_center, RBAC)"]
        TR["Traefik Ingress + API Gateway FastAPI<br/>/demo · /3d · SSE · REST (Alpine 0 CVE)"]
        KY["Kyverno Admission Controller<br/>3 ClusterPolicies en mode Enforce"]
    end

    subgraph L2["Couche 3-4 — Stockage Objet, Bus & Données Isolées"]
        MN["MinIO S3 + ILM<br/>Hot / Warm / Cold / Quarantine<br/>(+ script DR Cloudflare R2)"]
        RMQ["RabbitMQ 4.0.5<br/>clia.events + 3 files + clia.dlq"]
        PG["PostgreSQL 16.6<br/>ENABLE + FORCE RLS"]
    end

    subgraph L3["Couche 5-6 — Intelligence Artificielle Bi-Modale (DL & ML)"]
        DL["Worker DL Multimodal ONNX INT8 & DLP<br/>Facturation/Compta · RGPD / Loi 09-08"]
        HITL["File HITL Incertitude DL<br/>dl.hitl.review (p_max < 0.80 / H_norm > 0.45)"]
        ML["Moteur ML FinOps & Contrôle Auto<br/>Autoencoder + J+30 OpenTofu + S3 RFM"]
    end

    subgraph L4["Couche 7 — Observabilité, FinOps, IaC & Gouvernance"]
        OBS["Prometheus + OpenCost + Grafana<br/>3 Dashboards CLIA + Drift KS/PSI"]
        GOV["OpenTofu + GitHub Actions CI + Jira CLIA<br/>Trivy 0 CVE · 27/27 Tests · 4/4 Chaos"]
    end

    U1 --> TR
    KC -.->|"JWT RS256"| TR
    KY -.->|"Contrôle Admission"| L1
    TR --> MN
    TR --> PG
    TR --> DL
    TR --> ML
    MN -->|"AMQP doc.uploaded"| RMQ
    RMQ --> DL
    DL -->|"Quarantaine C3"| MN
    DL -->|"Revue incertitude"| HITL
    HITL --> PG
    DL --> PG
    OBS --> ML
    ML -->|"Anomalies finops.anomaly"| RMQ
    ML -->|"ILM Cold & Right-Sizing OpenTofu"| GOV
```

*Figure 1 — Architecture Cloud-Native globale en 7 couches de la plateforme CLIA Mini-SaaS (IA Bi-Modale ML & DL + Collaboration SSE).*

### 4.2 Flux End-to-End sécurisé (Ingestion DL/DLP, Collaboration SSE, HITL DL et Boucle ML FinOps)

```mermaid
sequenceDiagram
    participant T as Équipe Locataire (JWT OIDC + SSE)
    participant GW as API Gateway (FastAPI / SSE)
    participant DLP as DL ONNX INT8 / DLP 09-08
    participant S3 as MinIO S3 & RabbitMQ DLQ
    participant DB as PostgreSQL 16 FORCE RLS
    participant ML as Moteur ML FinOps

    T->>GW: POST /api/v1/documents/ingest (Bearer JWT tenant_id=telecom-a)
    GW->>DLP: Classification comptable + Scan PII (CIN, IBAN MA 28 car., Luhn)
    alt PII Critique détectée (Classe C3)
        DLP->>S3: Bascule bucket tenant-telecom-a-quarantine
        DLP->>DB: Insert métadonnées (quarantined=true) sous FORCE RLS
        DLP-->>GW: Statut QUARANTINE + diffusion SSE intra-locataire
    else Incertitude DL (p_max < 0.80 ou H_norm > 0.45)
        DLP->>S3: Publication CloudEvent clia.dl.hitl.review.v1 sur dl.hitl.review
        DLP->>DB: Création entrée hitl_reviews (status=PENDING)
        DLP-->>GW: Statut HITL_REVIEW + arbitrage DAF/Conformité
    else Document conforme (C0-C2)
        DLP->>S3: Tagging S3 (domain, sensitivity, status=classified)
        DLP->>DB: Insert sous FORCE RLS (dl_classified=true)
        DLP-->>GW: STORE_CLASSIFIED + commentaires temps réel & validation RBAC
    end
    T->>GW: POST /api/v1/tenants/societe-ee/finops/apply-rightsizing (finops_admin)
    GW->>ML: Forecast J+30 (MAPE 4.46%) + Right-Sizing P95x1.20 + Tiering S3 ILM
    ML-->>T: Quotas OpenTofu mis à jour (-$3.18/m) + S3 Cold (-23.91%) + SSE live
```

*Figure 2 — Séquence End-to-End : ingestion documentaire DL/DLP, routage d'incertitude HITL DL et prévision ML FinOps.*

Pour illustrer un cas d'usage métier concret de **Mini-SaaS collaboratif multi-locataires de Facturation & Comptabilité**, la plateforme héberge nativement trois entreprises clientes aux profils de charge contrastés, plus une capacité d'**onboarding dynamique en direct** :

| Locataire (`tenant_id`) | Entreprise & Secteur | Centre de coût | Équipe & Rôles RBAC | Profil IA (DL) & FinOps (ML) |
|---|---|---|---|---|
| **`societe-ee`** | **Société E&E** *(Énergie, Ingénierie B2B)* | `cc-ee-01` | *Sanae Benali* (`tenant_user`), *Karim Tazi* (`finops_admin, compliance_officer`) | Charge bureau lun–ven, factures B2B + ICE/TVA, Tiering S3 (`-23.91 %`), Right-Sizing `-\$3.18/mois` |
| **`telecom-a`** | **Opérateur Télécom A** *(Télécoms B2B/B2C)* | `cc-tel-01` | *Youssef Amrani* (`tenant_user`), *Nadia Idrissi* (`finops_admin, compliance_officer`) | Pics facturation fin de mois, DLP PII **CIN + IBAN `MA`** → Quarantaine C3, *Noisy Neighbor* (`autoencoder_onnx`) |
| **`restaurant-b`** | **Restaurant B** *(Restauration PME)* | `cc-resto-01` | *Omar Chraibi* (`tenant_user`), *Salma Berrada* (`finops_admin, compliance_officer`) | Saisonnalité soirées & week-ends, tickets Z scannés en **HITL DL**, fort Tiering S3 Cold (`-32.67 %`) |
| **`cabinet-audit-c`** *(live)* | **Onboarding dynamique** *(ex. Cabinet Audit C)* | `cc-audit-01` | Provisionné en 1 clic (`POST /api/v1/tenants/onboard`) | Namespace OpenTofu, buckets S3 isolés, JWT & espace comptable vierge (`0` fuite cross-tenant) |

Pour faciliter la démonstration en soutenance, deux interfaces Web 100 % hors-ligne sont servies par la passerelle ([local_server.py](../services/api-gateway/local_server.py)) : le **Portail Collaboratif Multi-Locataires** ([demo-portal.html](./demo-portal.html), route `/demo`) et le **Studio Interactif 3D End-to-End** ([workflow-3d-e2e.html](./workflow-3d-e2e.html), route `/3d`) :

![Panorama 3D End-to-End de l'architecture CLIA Mini-SaaS](./assets/01-workflow-3d-panorama.png)

*Figure 3 — Studio interactif 3D IA Bi-Modale (`/3d`) validé live **`8 / 8 PASS`** (`DL 4/4` + `ML 4/4`, idempotent, `0` erreur console) sur les 3 sociétés clientes avec caméras `Focus DL` / `Focus ML` et assertions « Attendu vs Observé ».*

![Portail Collaboratif Multi-Locataires SSE, RBAC et Tiering ILM live](./assets/05-demo-collab-sse-live.png)

*Figure 4 — Portail collaboratif multi-locataires (`/demo`, Société E&E) : séparation RBAC (`HTTP 403` pour Comptable junior vs `VALIDEE_COMPTA ✓` par le DAF), commentaires d'équipe diffusés temps réel via SSE et transition live `tenant-societe-ee-cold` (`tier: cold (ILM)`).*

### 4.3 Décisions d'architecture clés (ADR)

| ID | Décision Retenue | Alternative Écartée | Justification |
|---|---|---|---|
| **ADR-01** | `k3d` (`k3s`) + `OpenTofu` + `Helm` | AWS EKS / GKE (~73 \$/mois) ou Docker Compose seul | Offre les vraies primitives Kubernetes (`NetworkPolicy`, `ResourceQuota`, `Kyverno`) à `0 €` hors-ligne. |
| **ADR-02** | Multi-Tenancy hybride *Bridge-Silo* | Silo 1 cluster/tenant ou Pool sans RLS | Équilibre entre empreinte RAM (`<= 12 Go`) et cloisonnement strict vérifié sur 4 couches. |
| **ADR-03** | `FileBrowser v2.32.0` (`64 Mi` req) par locataire | Nextcloud + Collabora (`> 3 Go`/tenant) | Permet d'exécuter plusieurs locataires isolés en parallèle sur un poste étudiant 16 Go. |
| **ADR-04** | Quantification `ONNX INT8` & moteurs ML/DL CPU | Inférence FP32 lourde / API cloud payante | Réduit la mémoire des poids de `-74,74 %` et permet une CI complète en `~1 min` sans GPU. |
| **ADR-05** | Routage HITL d'incertitude DL ($p_{\max} < 0.80$, $H_{\text{norm}} > 0.45$) | Classification automatique aveugle sur cas ambigus | Empêche les erreurs silencieuses sur les documents frontières en émettant un CloudEvent `dl.hitl.review`. |
| **ADR-06** | Taxonomie FinOps `FOCUS` + `OpenCost` | Métriques brutes CPU/RAM sans coûts | Convertit la télémétrie Kubernetes en indicateurs financiers (`USD/h`, gaspillage idle, J+30). |

---

## 5. Description de la réalisation et des choix techniques

### 5.1 Étapes chronologiques de mise en œuvre

La réalisation est structurée en trois Sprints Scrum (`5` Epics, `22` Stories/Tasks, `90 Story Points` sur Jira Cloud) suivis d'une phase de déploiement live `k3d` et de durcissement :

1. **Cluster Kubernetes `k3d` ([cluster-config.yaml](../infra/k3d/cluster-config.yaml)) :** création d'un cluster `clia-minisaas` composé d'un nœud control-plane (`server-0`) et de deux nœuds workers (`agent-0`, `agent-1`) sous `rancher/k3s:v1.31.4-k3s1`, avec routage Traefik sur les ports `80`/`443` (`*.localtest.me`) et seuils d'éviction kubelet protecteurs.
2. **Provisioning déclaratif multi-tenant OpenTofu ([infra/opentofu/](../infra/opentofu/)) :** exécution de `tofu init` et `tofu apply` créant **17 ressources Kubernetes** : les 5 namespaces plateforme (`platform-core`, `platform-data`, `ai-platform`, `finops-ml`, `monitoring`) et les 2 locataires isolés (`tenant-finance`, `tenant-tech`), chacun doté d'un `ResourceQuota`, d'un `LimitRange`, d'un `ServiceAccount`, d'un `ConfigMap` et d'une `NetworkPolicy` Default-Deny (`zero-trust-tenant-isolation`).
3. **Gouvernance *Policy-as-Code* Kyverno ([infra/kyverno/](../infra/kyverno/)) :** déploiement de `Kyverno 3.3.7` en profil mono-réplica et application de 3 `ClusterPolicy` en mode **`Enforce`** (`clia-require-finops-labels`, `clia-require-nonroot-and-limits`, `clia-disallow-latest-tag`).
4. **Déploiement du socle de données & d'observabilité Helm ([infra/helm/](../infra/helm/)) :** génération aléatoire des secrets Kubernetes (zéro mot de passe en dur dans Git), montage du schéma `01_schema_rls.sql`, des définitions `RabbitMQ` (4 files) et des 3 dashboards `Grafana` (`01-finops-s3-tiering.json`, `02-dl-dlp-onnx.json`, `03-sre-noisy-neighbor.json`), puis déploiement idempotent des **6 charts** : `kube-prometheus-stack`, `PostgreSQL 16`, `Keycloak 26`, `RabbitMQ 4.0.5`, `MinIO` et `OpenCost` (`install-platform.sh`).
5. **Déploiement applicatif multi-tenant & API Gateway :** construction de l'image multi-stage non-root `clia/api-gateway:1.0.0` (`python:3.13-alpine`, UID `10001`, `38 Mi` RAM), import dans `k3d`, déploiement dans `ai-platform` (`api-gateway-k8s.yaml`) et déploiement des deux portails collaboratifs `FileBrowser` isolés (`tenant-filebrowser-template.yaml` et `tenant-tech-filebrowser.yaml`).
6. **Implémentation des 2 piliers IA, de la Collaboration SSE & du Contrôle FinOps ML :**
   - **ML FinOps ([services/finops-ml/](../services/finops-ml/)) :** générateur de données 60 jours multi-entreprises (`4 320` points horaires pour `societe-ee`, `telecom-a`, `restaurant-b` + `600` objets S3 RFM), benchmark comparatif de 3 modèles anti-*Noisy Neighbor*, prévision J+30 avec diff OpenTofu `P95 × 1.20` et classifieur `HistGradientBoostingClassifier` de tiering S3 par locataire.
   - **DL Multimodal, DLP & ONNX INT8 ([services/dl-multimodal/](../services/dl-multimodal/)) :** classification comptable multi-secteurs + extraction structurée (`HT/TTC/TVA`, `ICE` marocain), scanner PII RGPD / Loi 09-08 (`CIN`, `IBAN MA` 28 car., Luhn, `redact_pii`, quarantaine S3, `STORE_CLASSIFIED`), benchmark de quantification `ONNX INT8` et routage HITL d'incertitude par entropie de Shannon.
   - **Collaboration Temps Réel & Contrôle FinOps Live ([services/api-gateway/](../services/api-gateway/)) :** flux **Server-Sent Events (`GET /api/v1/events/stream`)** strictement cloisonné par `tenant_id`, commentaires d'équipe, validation comptable RBAC (`tenant_user` vs `finops_admin`/`compliance_officer`), onboarding live (`POST /api/v1/tenants/onboard`), et application en direct du *Right-Sizing* OpenTofu (`apply-rightsizing`) et du *Tiering* S3 ILM (`apply-s3-tiering`).
7. **DevSecOps CI/CD & Partage Équipe :** pipeline 5 jobs [.github/workflows/ci.yml](../.github/workflows/ci.yml) (`Ruff`, `27` tests + smoke-tests ML/DL/Drift/Chaos, `tofu validate`, `Trivy v0.36.0`, build + smoke test HTTP live du conteneur Docker) et environnement 1-clic **GitHub Codespaces** ([.devcontainer/devcontainer.json](../.devcontainer/devcontainer.json) + [.vscode/tasks.json](../.vscode/tasks.json)).

### 5.2 Transparence sur le périmètre « Live Kubernetes » vs « Déterministe Python/CI »

Par souci de rigueur scientifique, le tableau suivant distingue clairement ce qui tourne en tant que pods réels dans le cluster `k3d` de ce qui s'exécute via des moteurs Python déterministes :

| Couche | Mode d'Exécution Réel Actuel | Justification |
|---|---|---|
| **Infra K8s, Isolation, Données & Observabilité** (`k3d`, `OpenTofu`, `Kyverno`, `PostgreSQL 16 RLS`, `Keycloak 26`, `MinIO`, `RabbitMQ DLQ`, `Prometheus`, `Grafana`, `OpenCost`, `FileBrowser` ×2, `API Gateway` Swagger/santé) | **100 % Live dans `k3d`** (budget Helm `<= 3.5 GiB` limites) | Démonstration réelle de bout en bout sur un cluster Kubernetes fonctionnel. |
| **Pipelines ML FinOps, DL ONNX/DLP & Chaos** (`services/finops-ml`, `services/dl-multimodal`, `local_server.py`, `tests/chaos/`) | **Exécution Python réelle (`numpy`/`scipy`/`pandas`/`scikit-learn`) en mémoire / CI & `local_server.py`** (données synthétiques 60 j) | Maintient l'empreinte du pod API Gateway à `38 Mi`, exécute la CI complète en `~1 min` à `0 €` et garantit la reproductibilité exacte des benchmarks. |
| **Cibles Cloud externes** (Oracle OKE, Cloudflare R2) | **Scripts et manifests portables prêts** (`sync-cloudflare-r2.sh`, OpenTofu), non provisionnés sur comptes tiers | Respect strict de la contrainte `0 €` sans carte bancaire. |

---

## 6. Tests, résultats et analyse

### 6.1 Preuves d'exécution réelles sur le cluster Kubernetes `k3d`

Toutes les vérifications ci-dessous ont été exécutées sur le cluster `clia-minisaas` (`k3s v1.31.4`, 3 nœuds `Ready`) :

| Test Live Exécuté | Protocole de Test | Résultat Observé | Analyse |
|---|---|---|---|
| **Isolation Réseau L3/L4 (`NetworkPolicy`)** | Sonde conforme `netpol-probe-finance` dans `tenant-finance` interrogeant `filebrowser-saas.tenant-finance` puis `filebrowser-saas.tenant-tech` | Intra-tenant : `{"status":"OK"}` (**ALLOWED**)<br>Cross-tenant : `Connection refused` (**BLOCKED**) | Preuve directe que le contrôleur `kube-router` de `k3s` applique la `NetworkPolicy` Default-Deny provisionnée par OpenTofu. |
| **Admission *Zero-Trust* (`Kyverno Enforce`)** | `kubectl run rogue-pod -n tenant-finance --image=nginx:latest --dry-run=server` | **Refusé en direct** par `validate.kyverno.svc-fail` sur les 3 `ClusterPolicy` simultanément | Bloque en amont toute dérive de sécurité (root, tag mutable, absence de tags FinOps). |
| **Isolation SQL (`PostgreSQL 16 FORCE RLS`)** | Insertion d'un document sous `app.current_tenant='finance'`, puis `SELECT count(*)` sous `'finance'` puis `'tech'` | `AS_FINANCE_VISIBLE_ROWS = 1`<br>**`AS_TECH_CROSS_TENANT_ROWS = 0`** | Garantit l'isolation au niveau du moteur SGBD même en cas d'erreur applicative. |
| **Bus & Tolérance aux Pannes (`RabbitMQ 4.0.5`)** | `rabbitmqctl list_queues` dans `platform-data/rabbitmq-0` | 4 files actives chargées : `dl.ingest`, `dl.hitl.review`, `finops.anomalies`, `clia.dlq` | Topologie asynchrone avec *Dead Letter Queue* opérationnelle dès le démarrage. |
| **Portails Web & Ingress Traefik** | Vérification navigateur sur les 5 hôtes `*.localtest.me` | `tenant-finance.localtest.me`, `tenant-tech.localtest.me`, `api.localtest.me/docs`, `grafana.localtest.me`, `auth.localtest.me/auth/admin/` tous **`200 OK`** | Routage L7 multi-tenant fonctionnel pour 2 locataires simultanés et 3 interfaces plateforme. |

![Dashboard Grafana CLIA 01 live dans k3d](./assets/02-grafana-clia01-live.png)

*Figure 5 — Dashboard Grafana `CLIA 01` auto-provisionné dans `k3d`, affichant les métriques temps réel de `tenant-finance` (`0.1000` vCPU idle, projection `\$0.0149`).*

### 6.2 Benchmarks ML FinOps, Deep Learning ONNX INT8 et Data Drift

#### Benchmark anti-*Noisy Neighbor* (`4 320` points horaires sur 3 entreprises, `31` anomalies injectées)

| Modèle Évalué | Precision | Recall | F1-Score | PR-AUC | FPR | Latence | Décision |
|---|---:|---:|---:|---:|---:|---:|---|
| `Isolation Forest` (`n=200`) | `0.4082` | `0.6452` | `0.5000` | `0.6095` | `1.96 %` | `159.40 ms` | Écarté |
| `LOF` (`novelty=True`, `k=25`) | `0.5439` | `1.0000` | `0.7045` | `1.0000` | `1.76 %` | `83.41 ms` | Challenger |
| **`Autoencoder ONNX`** (`6→4→2→4→6`, P99.5) | **`0.7750`** | **`1.0000`** | **`0.8732`** | **`1.0000`** | **`0.61 %`** | **`1.39 ms`** | **Promu** |

**Analyse :** sur les profils hétérogènes des trois entreprises (pics fin de mois **Télécom A**, soirées/week-ends **Restaurant B**, bureau B2B **Société E&E**), l'autoencodeur surpasse nettement les approches par arbres ou densité en capturant la rupture conjointe des corrélations CPU/RAM/S3, avec un rappel parfait (`1.0000`) et une latence CPU de `1.39 ms`.

#### Prévision FinOps J+30, *Right-Sizing* Live et Tiering S3 ML

| Entreprise | MAPE (14 j) | Budget / Mois | Prévision J+30 (IC 90 %) | Idle (30 j) | Right-Sizing (`P95 × 1.20`) | Gain K8s | Gain S3 ILM |
|---|---:|---:|---:|---:|---|---:|---:|
| **`societe-ee`** | `4.62 %` | `16.00 \$` | `15.43 \$` `[15.05 ; 16.11]` | `8.58 \$` | `500m → 375m` / `512Mi → 398Mi` | **`-3.18 \$/m`** | **`-23.91 %`** |
| **`telecom-a`** | `4.53 %` | `22.00 \$` | `24.82 \$` `[23.49 ; 26.92]` *(Alerte)* | `13.11 \$` | `750m → 524m` / `768Mi → 506Mi` | **`-5.92 \$/m`** | **`-21.76 %`** |
| **`restaurant-b`** | `4.22 %` | `14.00 \$` | `15.38 \$` `[14.86 ; 17.12]` *(Alerte)* | `8.56 \$` | `500m → 338m` / `512Mi → 372Mi` | **`-4.10 \$/m`** | **`-32.67 %`** |
| **Global (3 sociétés)** | **`4.46 %`** | `52.00 \$` | **`55.63 \$`** | **`30.25 \$`** | Application live OpenTofu & ILM | **`-13.20 \$/m`** | **`-26.07 %`** |

- **Contrôle FinOps ML appliqué en direct :** sur **Société E&E**, l'action `POST /api/v1/tenants/societe-ee/finops/apply-rightsizing` (protégée RBAC `finops_admin`) abaisse en direct la prévision J+30 de **`15.43 \$` à `12.25 \$`**, met à jour le bloc `opentofu_hcl` et notifie en temps réel tous les onglets connectés ; `apply-s3-tiering` transfère les pièces éligibles vers `tenant-societe-ee-cold` (`tier: cold`).
- **Tiering S3 prédictif (`600` objets, `8.52 Go`) :** `HistGradientBoostingClassifier` atteint un **`ROC-AUC` de `0.8764`** (Brier Score `0.1433`), classant `454` objets en *Hot*, `44` en *Warm* et `102` en *Cold* pour une économie globale de **`-26.07 %`** (jusqu'à **`-32.67 %`** sur les archives de tickets Z de **Restaurant B**).
- **Quantification Deep Learning `FP32` → `ONNX INT8` :** réduction de **`-74.74 %`** de la taille des poids (`1 552.00 Ko` → `392.02 Ko`) et fidélité cosinus de **`0.99988`** (perte `< 0.012 %`).
- **Détection de Data Drift (KS + PSI, `2 160` vs `2 160` lignes) :** 5 features restent `STABLE` (`PSI <= 0.0125`) et `hourly_cost_usd` signale une dérive `MODERATE` (`PSI = 0.1076`) ; lors de l'injection d'une dérive `+90 %` depuis le portail (`/api/v1/finops/drift?inject_drift=true`), `dataset_drift_detected` bascule immédiatement à `True`.

### 6.3 Tests automatisés (`27/27`), Collaboration SSE Live, Chaos (`4/4`) et Gouvernance CI/Jira

- **Suite automatisée (`python -m unittest discover -s tests -p "test_*.py" -v`) :** **27/27 tests `OK`** incluant les contrats IaC/Helm/Kyverno/RLS/CloudEvents/Codespaces, les 2 piliers IA (ML FinOps + DL Multimodal/ONNX), les **4 scénarios Chaos S1–S4**, et **4 tests E2E HTTP live** vérifiant la collaboration temps réel SSE, les commentaires intra-équipe, le RBAC (`403` Comptable junior vs `200` DAF), l'application live *Right-Sizing*/ILM et l'onboarding dynamique de `cabinet-audit-c`.
- **Vérification navigateur multi-onglets (`0` erreur console) :** testée en direct sur `http://127.0.0.1:8000/demo` (2 onglets synchronisés sans rechargement pour **Société E&E**, `0` fuite sur **Restaurant B**) et sur `http://127.0.0.1:8000/3d` (**`8 / 8 PASS`** : `4 DL + 4 ML`, idempotent sur 2 passages consécutifs).
- **4 scénarios de Chaos Engineering (`tests/chaos/run_all_scenarios.py`) :** **4/4 `PASS`** — S1 (Onboarding & Zero-Trust), S2 (DL Multimodal **Société E&E**, DLP CIN/IBAN **Télécom A** → Quarantaine + HITL DL **Restaurant B**), S3 (Panne worker → `5/5` messages préservés dans `clia.dlq`, `0.0 %` perte), S4 (*Noisy Neighbor* → Autoencoder + CloudEvent `finops.anomaly` + Forecast J+30 OpenTofu + Tiering S3 ML).
- **CI/CD GitHub Actions & Jira Cloud :** pipeline complet (lint `Ruff`, 27 tests, `tofu validate`, `Trivy v0.36.0` `0 CVE`, build + smoke test HTTP live du conteneur Docker FastAPI) synchronisé avec **Jira Cloud `CLIA`**.

![Pipeline CI/CD GitHub Actions vert](./assets/03-github-actions-ci-green.png)

*Figure 6 — Pipeline CI/CD GitHub Actions (Lint, tests automatisés, OpenTofu, Trivy et build/smoke test HTTP Docker live).*

![Récapitulatif Jira Cloud CLIA](./assets/04-jira-clia-32-done.png)

*Figure 7 — Gouvernance Agile Jira Cloud (`CLIA`) sur 3 Sprints.*

---

## 7. Difficultés rencontrées, analyse critique et limites

### 7.1 Difficultés techniques rencontrées et solutions apportées

La mise en œuvre réelle sur Kubernetes et en CI/CD a soulevé **six difficultés concrètes d'ingénierie Cloud** qui ont nécessité un diagnostic méthodique :

| # | Difficulté Rencontrée | Cause Racine Diagnostiquée | Solution Technique Appliquée |
|---|---|---|---|
| **1** | **Échec du scan CI `Trivy` et CVE dans l'image Docker** | Révocation des tags flottants `aquasecurity/trivy-action@0.29.0` (incident supply-chain mars 2026) et CVE OS/pip dans `python:3.11-slim`. | Épinglage sur le SHA immuable `v0.36.0` (`a9c7b0f...`) + refonte vers un build multi-stage `python:3.13-alpine` patché, purgé de `pip`/`setuptools` et exécuté en `USER 10001` → **`0 CVE CRITICAL/HIGH`**. |
| **2** | **Connexion `kubectl` / `OpenTofu` refusée sous Windows + `k3d`** | `k3d` écrivait `https://host.docker.internal:52280` dans `~/.kube/config`, résolu vers une ancienne IP LAN au lieu de la boucle locale. | Redirection du contexte sur `https://127.0.0.1:52280` (présent dans le SAN TLS de `k3s`), rétablissant instantanément `kubectl` et `tofu apply`. |
| **3** | **Rejets stricts `Helm 4` (*Server-Side Apply*)** | `Helm v4.3.2` valide strictement les schémas OpenAPI Kubernetes 1.31 : doublons de variables d'environnement et `allowPrivilegeEscalation` placé dans `PodSecurityContext` sur `kube-state-metrics`. | Déplacement de `allowPrivilegeEscalation: false` dans `containerSecurityContext` et suppression des variables déjà injectées nativement par les charts. |
| **4** | **Changements de registres publics (2025–2026) & erreur `Keycloak 26`** | Passage payant de `bitnami/*` (`ImagePullBackOff`), `quay.io/minio` en `401 Unauthorized`, migration d'OpenCost vers `ghcr.io`, et erreur `Keycloak 26` (`ISPN000540`). | Bascule vers les tags épinglés gratuits `bitnamilegacy/*` (`PostgreSQL`, `RabbitMQ`, `MinIO`) et `ghcr.io/opencost/opencost:1.121.5` ; configuration `cache.stack: custom`, `KC_CACHE: local`. |
| **5** | **Crash `FileBrowser` sous `readOnlyRootFilesystem: true`** | En mode *Zero-Trust* système de fichiers en lecture seule, `FileBrowser` échouait à créer `/database.db` et écoutait par défaut sur le port `80` au lieu de `8080`. | Montage de volumes `emptyDir` bornés (`/tmp`, `/srv`) avec `FB_DATABASE=/tmp/filebrowser.db` et `FB_PORT=8080`, préservant `readOnlyRootFilesystem: true` et `UID 10001`. |
| **6** | **Contraintes RAM locale (`<= 12 Go`) et quotas Free Tier** | Limites Jira Free (`150 automation steps/mois`), R2 Free limité à la classe *Standard*, et empreinte mémoire des bibliothèques scientifiques. | Calibrage fin des `requests/limits` Helm (`<= 3.5 GiB` limites pour les 6 charts) et découplage d'une image `api-gateway` légère (`38 Mi`) pour `k3d`. |

### 7.2 Analyse critique : avantages de la solution

- **Reproductibilité et coût nul maîtrisé (`0 €`) :** toute la pile est versionnée dans Git, testable en 1 clic via **GitHub Codespaces** (`.devcontainer/`) ou en local via `k3d`, sans dépendance à des crédits Cloud temporaires.
- **Défense en profondeur démontrée par les faits :** les barrières de sécurité ont été validées en direct (`NetworkPolicy` cross-tenant, `Kyverno Enforce`, `PostgreSQL FORCE RLS`, quarantaine PII `09-08`, `Trivy 0 CVE`).
- **Portabilité Cloud-Native :** l'usage exclusif de standards CNCF/S3/OIDC/AMQP/FOCUS évite le verrouillage fournisseur (*vendor lock-in*) et permet une migration directe vers un Cloud public.
- **Couplage vertueux Cloud + ML/DL + FinOps :** la télémétrie Kubernetes alimente directement la détection d'anomalies, le dimensionnement des quotas et le tiering S3, tandis que le pipeline DL sécurise les contenus sur CPU sans surcoût GPU.

### 7.3 Limites actuelles

Une analyse honnête met en évidence cinq limites à considérer avant un passage en production industrielle :

1. **Haute disponibilité mono-poste :** le cluster `k3d` simule 3 nœuds sur une seule machine physique (pas de tolérance à une panne matérielle multi-AZ) et les services de données (`PostgreSQL`, `MinIO`, `RabbitMQ`) tournent en mono-réplica pour tenir dans le budget RAM local.
2. **Découplage des moteurs ML/DL et des pods de données :** si l'infrastructure Kubernetes tourne réellement en live, les pipelines ML/DL et le pod léger `clia-api-gateway` (`38 Mi`) ne sont pas encore connectés en réseau temps réel aux pods `postgresql-0`/`minio`/`rabbitmq-0` à l'intérieur du cluster.
3. **Jeux de données synthétiques :** les métriques FinOps (60 jours) et logs S3 RFM sont générés de façon contrôlée ; en production, les distributions réelles présentent davantage de saisonnalités atypiques et de bruit opérationnel.
4. **Chiffrement TLS et gestion des secrets en local :** les Ingress locaux `*.localtest.me` fonctionnent en HTTP sur le port 80 (sans `cert-manager` + Let's Encrypt), et les secrets Kubernetes locaux devraient être remplacés par un gestionnaire dédié (`HashiCorp Vault` ou `External Secrets Operator`).
5. **Absence d'hébergement PaaS permanent 24h/24 :** l'accessibilité en ligne repose sur GitHub, GitHub Actions, GitHub Codespaces et Jira Cloud, plutôt que sur un cluster Cloud managé allumé en continu.

### 7.4 Perspectives d'amélioration (Feuille de route V2)

- **Déploiement multi-AZ Cloud :** porter les modules OpenTofu/Helm tels quels sur **Oracle Cloud OKE Always Free** (ARM 4 OCPU / 24 Go) avec `cert-manager` (TLS automatique) et réplication DR asynchrone vers **Cloudflare R2**.
- **Intégration ML/DL live complète dans le cluster :** déployer les workers `dl-multimodal` et `finops-ml` en tant que `Deployment`/`CronJob` Kubernetes connectés nativement à `postgresql-0`, `minio`, `rabbitmq-0` et `ONNX Runtime`.
- **Évaluation continue MLOps :** ajouter un serveur **MLflow Model Registry** persistant et le ré-entraînement automatique sur déclenchement du détecteur de *Data Drift* (`PSI > 0.25`).

---

## 8. Conclusion générale

Ce mini-projet démontre qu'il est possible de concevoir, déployer et valider de bout en bout une **plateforme collaborative multi-locataires Cloud-Native augmentée par le Machine Learning FinOps et le Deep Learning Multimodal** pour un budget strictement nul (`0 €`). Au-delà d'une étude théorique, la mise en œuvre réelle sur Kubernetes (`k3d v1.31.4`), la démonstration interactive multi-entreprises temps réel (SSE, RBAC, contrôle FinOps ML live) et la CI/CD (`27/27` tests, `0 CVE`, `4/4` scénarios Chaos) ont permis d'éprouver concrètement les mécanismes d'isolation *Zero-Trust* (`NetworkPolicy`, `Kyverno Enforce`, `PostgreSQL 16 FORCE RLS`), d'affronter de vraies problématiques de terrain et d'aboutir à une architecture sobre, mesurable et prête pour une évolution vers la production.

---

## Annexes — Reproduction et Livrables

| Livrable | Emplacement | Rôle |
|---|---|---|
| **Rapport Final (Markdown, DOCX & PDF)** | [RAPPORT_FINAL_CLOUD_COMPUTING.md](./RAPPORT_FINAL_CLOUD_COMPUTING.md) · [DOCX](./RAPPORT_FINAL_CLOUD_COMPUTING.docx) · [PDF](./RAPPORT_FINAL_CLOUD_COMPUTING.pdf) | Livrable académique complet et exports bureautiques synchronisés |
| **Portail Collaboratif Multi-Locataires (`/demo`)** | [demo-portal.html](./demo-portal.html) | Démo live Facturation & Comptabilité (Société E&E, Télécom A, Restaurant B + Onboarding + SSE + FinOps ML) |
| **Cahier des Charges** | [CAHIER_DES_CHARGES_CLOUD_IA.md](../CAHIER_DES_CHARGES_CLOUD_IA.md) | Spécification détaillée Cloud-Native & IA Bi-Modale (ML & DL) |
| **Rapport d'Audit IGOV** | [RAPPORT_AUDIT_IGOV.md](./RAPPORT_AUDIT_IGOV.md) | Synthèse sécurité, conformité RGPD/09-08 et benchmarks ML/DL |
| **Trame de Soutenance Live** | [TRAME_SOUTENANCE_LIVE.md](./TRAME_SOUTENANCE_LIVE.md) | Conducteur oral chronométré et questions jury |
| **Studio Workflow 3D (`/3d`)** | [workflow-3d-e2e.html](./workflow-3d-e2e.html) | Vitrine 3D IA Bi-Modale (`4 DL + 4 ML`, caméras `Focus DL`/`Focus ML`, **`8/8 PASS`**) |
| **Codespaces 1-Clic** | [.devcontainer/devcontainer.json](../.devcontainer/devcontainer.json) | Environnement cloud complet prêt à tester pour les 4 membres |
