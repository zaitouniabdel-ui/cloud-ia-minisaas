# Rapport Final de Projet — Cloud Computing (Semestre 3)

## Conception, Déploiement Cloud-Native et Gouvernance FinOps d'une Plateforme Collaborative Multi-Locataires (`CLIA Mini-SaaS`) Augmentée par l'IA Bi-Modale (ML & DL)

| Attribut | Spécification |
|---|---|
| **Module & Formation** | Cloud Computing — Semestre 3 (Ingénierie Informatique & Cloud) |
| **Intitulé officiel** | Plateforme Collaborative Multi-Locataires (`CLIA Mini-SaaS`) : Architecture Cloud-Native *Bridge-Silo*, Sécurité *Zero-Trust*, Coffre PDF S3/HMAC, Collaboration Temps Réel SSE, Gouvernance FinOps ML & Deep Learning ONNX INT8 |
| **Équipe projet (`M1`–`M4`)** | **M1 :** Abdelilah Zaitouni (`zaitouniabdel@gmail.com`) · **M2 :** `aissati689@gmail.com` · **M3 :** Abdelaziz Afrakla (`afraklaabdelaziz@gmail.com`) · **M4 :** Nouhaila Salami (`nouhaila.salami99@gmail.com`) |
| **Dépôt GitHub (Public)** | [github.com/zaitouniabdel-ui/cloud-ia-minisaas](https://github.com/zaitouniabdel-ui/cloud-ia-minisaas) |
| **Portail Cloud Live (HTTPS)** | [literate-barnacle-r7g56j749g492pwg5-8000.app.github.dev/demo](https://literate-barnacle-r7g56j749g492pwg5-8000.app.github.dev/demo) *(et `/3d-cloud`, `/3d`, `/drift`)* |
| **Gouvernance Agile Jira** | [abdelilah-zaitouni.atlassian.net (`CLIA`)](https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1) — `32 / 32` *work items* terminés (`5` Epics, `3` Sprints, `90 SP`) |
| **Budget Cloud Réel** | **0,00 € / 0,00 MAD** *(100 % pile Open-Source reproductible + Free Tiers vérifiés sans carte bancaire)* |
| **Version & Date** | **Version `3.0-FINAL`** — 22 décembre 2026 *(Suite `41/41` tests TDD/E2E, Chaos `4/4`, Studios 3D `8/8`)* |

> **Exports synchronisés :** ce rapport académique est généré de manière synchronisée aux formats **Word (`.docx`)** ([RAPPORT_FINAL_CLOUD_COMPUTING.docx](./RAPPORT_FINAL_CLOUD_COMPUTING.docx)) et **PDF (`.pdf`)** ([RAPPORT_FINAL_CLOUD_COMPUTING.pdf](./RAPPORT_FINAL_CLOUD_COMPUTING.pdf)), avec captures d'écran authentiques vérifiées sur l'environnement en exécution.

---

## Résumé Exécutif

La migration vers le Cloud Computing échoue fréquemment lorsqu'elle se limite à un simple transfert *Lift-and-Shift* (**Rehost**) d'une application monolithique : le stockage reste couplé au disque local, les clients ne sont pas isolés entre eux, un pic de charge chez un locataire dégrade ses voisins (*Noisy Neighbor*), les données personnelles échappent aux contrôles réglementaires et la facture d'infrastructure dérive silencieusement.

Ce projet propose une refonte complète **Cloud-Native** (**Replatform + Refactor**) transformant une application collaborative comptable en un **Mini-SaaS multi-locataires** baptisé **CLIA** (*Cloud-Native Intelligent Platform & FinOps*). L'architecture repose sur un modèle hybride **Bridge-Silo** déployé en *Local-First, Cloud-Portable* (cluster Kubernetes `k3d`/`k3s`, `6` charts `Helm` plafonnés sous **`3,50 Go`** de limites RAM, `OpenTofu` et `Kyverno` en mode `Enforce`), associé à une défense en profondeur *Zero-Trust* sur quatre couches (`NetworkPolicy`, `ResourceQuota`, `Keycloak OIDC/JWT/RBAC`, `PostgreSQL 16 FORCE RLS`), un **Coffre PDF Sécurisé** (validation stricte MIME/structure, `SHA-256`, URLs signées `HMAC-SHA256`, règle d'accès **Option 1** et blocage `HTTP 403` sur `/storage/`), un bus événementiel **RabbitMQ Quorum DLQ** (`0,0 %` de perte) et une **IA Bi-Modale** (**Deep Learning Multimodal/DLP quantifié `ONNX INT8`** et **Machine Learning FinOps `FOCUS`**).

Tous les engagements mesurables sont atteints ou dépassés à coût strictement nul (**`0,00 €`**) : **`41 / 41`** tests unitaires/contrats/E2E réussis, **`4 / 4`** scénarios de *Chaos Engineering* validés, **`8 / 8 PASS`** en direct sur le **Studio 3D Cloud Computing (`/3d-cloud`)** et sur le **Studio 3D IA Bi-Modale (`/3d`)**, **`0 CVE`** critique/haute en CI `GitHub Actions` (`Trivy` épinglé par commit SHA), compression mémoire DL de **`-74,74 %`** (fidélité cosinus `0,99988`), détection anti-*Noisy Neighbor* à **`F1 = 0,8732`** (`PR-AUC = 1,0000`), prévision FinOps J+30 à **`4,46 %` MAPE** et économie de stockage S3 ILM jusqu'à **`-32,67 %`**.

---

## Sommaire

1. **Introduction, contexte et problématique**
2. **Objectifs mesurables (KPI / SLO) et périmètre du projet**
3. **Justification systématique de chaque technologie à tous les niveaux (Utilité & Choix)**
   - 3.1 Niveau 1 — Infrastructure, stratégie de migration et hébergement Cloud (IaaS / Hybride)
   - 3.2 Niveau 2 — Orchestration, conteneurisation et exposition réseau (CaaS)
   - 3.3 Niveau 3 — Infrastructure-as-Code (IaC) et Policy-as-Code (PaC)
   - 3.4 Niveau 4 — Multi-Tenancy, identité IAM et sécurité Zero-Trust
   - 3.5 Niveau 5 — Persistance SQL RLS, stockage objet S3, Coffre PDF et bus événementiel (PaaS)
   - 3.6 Niveau 6 — API Gateway, collaboration temps réel SSE et interfaces interactives (SaaS)
   - 3.7 Niveau 7 — Intelligence Artificielle Bi-Modale (Deep Learning ONNX & Machine Learning FinOps)
   - 3.8 Niveau 8 — Observabilité, FinOps FOCUS, résilience Chaos et chaîne DevSecOps CI/CD
4. **Conception et architecture détaillée de la plateforme CLIA**
5. **Réalisation technique, mise en œuvre et gouvernance Agile**
6. **Campagne de tests, résultats empiriques et validation live**
7. **Difficultés rencontrées, analyse critique, limites V1 et feuille de route V2**
8. **Conclusion générale et annexes**

---

## 1. Introduction, contexte et problématique

### 1.1 Contexte industriel et limites du *Lift-and-Shift*

Dans de nombreuses PME et administrations, les outils collaboratifs de gestion documentaire et de comptabilité ont été conçus comme des applications monolithiques hébergées sur un serveur unique. Lorsqu'une organisation tente de les porter dans le Cloud par simple copie sur machine virtuelle (*Lift-and-Shift* ou **Rehost**), quatre faiblesses critiques persistent et s'aggravent :

1. **Couplage au système de fichiers local (POSIX) :** l'application ne peut pas être redémarrée librement ni répliquée horizontalement sans risquer la perte ou la corruption des pièces comptables.
2. **Absence d'étanchéité multi-locataires :** regrouper plusieurs entreprises ou départements dans une même base sans mécanisme d'isolation moteur expose à des fuites de données catastrophiques au moindre oubli de clause `WHERE` ou d'erreur d'URL.
3. **Effet *Noisy Neighbor* et dérive FinOps :** sans quotas matériels ni télémétrie financière attribuée par centre de coût, un client générant un pic de facturation sature le CPU des autres locataires tandis que les ressources sur-dimensionnées créent un gaspillage *idle* invisible.
4. **Risque réglementaire sur les données sensibles :** les contrats, fiches de paie et pièces d'identité transitent en clair sans détection automatisée des données personnelles (**RGPD** et **Loi marocaine n° 09-08 / CNDP**).

### 1.2 Problématique d'ingénierie

Notre équipe s'est donné pour défi de répondre concrètement à la problématique suivante :

> **Comment concevoir, sécuriser, déployer et gouverner une plateforme collaborative multi-locataires (Mini-SaaS) Cloud-Native, intégralement reproductible à `0,00 €` sans carte bancaire sur un poste étudiant (`16 Go RAM`) et accessible en ligne en soutenance, garantissant une imperméabilité *Zero-Trust* prouvée entre entreprises, la sécurisation cryptographique des documents PDF, la conformité RGPD/Loi 09-08 et l'optimisation prédictive FinOps assistée par le Machine Learning et le Deep Learning ?**

Pour y répondre, nous avons adopté une démarche rigoureuse de **Replatforming + Refactoring Cloud-Native** guidée par six **Architecture Decision Records (`ADR-01` à `ADR-06`)**, où chaque choix technologique est arbitré sur des critères objectifs : **utilité technique**, **coût nul**, **sobriété mémoire**, **sécurité par conception** et **portabilité multi-cloud sans *vendor lock-in***.

---

## 2. Objectifs mesurables (KPI / SLO) et périmètre du projet

Pour évaluer objectivement la solution au-delà d'une simple démonstration visuelle, chaque axe du projet a été adossé à un **Service Level Objective (SLO)** vérifié par tests automatisés et mesures empiriques :

| Domaine | Indicateur (KPI / SLO) | Cible Contractuelle | Résultat Mesuré (V3.0) | Statut |
|---|---|---|---|---|
| **Empreinte Cluster `k3d`** | Limites mémoire des 6 charts Helm + cluster 3 nœuds | `<= 12,0 GiB` hôte (`<= 5 GiB` Helm) | **`1,81 GiB` req / `3,50 GiB` lim** (`196 Mo` runtime démo) | **Atteint** |
| **Onboarding Multi-Tenant** | Provisionnement déclaratif d'un 4e client + 10 comptes UUID | `< 120 s` | **`1,2 s` API** (`< 45 s` `tofu apply` + readiness) | **Dépassé** |
| **Imperméabilité Multi-Tenant** | Isolation API (`401`/`403`), réseau L3/L4 et SQL `FORCE RLS` | `0` fuite (`100 %` bloqué) | **`0` fuite** (`403` cross-tenant, `0` ligne SQL, `Connection refused`) | **Atteint** |
| **Coffre PDF Sécurisé (Option 1)** | Upload validé, `SHA-256`, 4 tests PDF, URL signée HMAC, `/storage/` `403` | `100 %` conforme Option 1 | **Validé TDD & live** (Propriétaire/Superviseur `200`, Tiers `403`) | **Atteint** |
| **Admission *Zero-Trust*** | Rejet pod non conforme (`:latest`, root, sans labels FinOps) | `100 %` bloqué | **Bloqué en direct** par 3 `ClusterPolicy` Kyverno `Enforce` | **Atteint** |
| **Collaboration Temps Réel** | Diffusion `SSE` cloisonnée par entreprise + séparation RBAC | `0` fuite inter-tenant | **Vérifié multi-postes** (SSE instantané + RBAC `403`/`200`) | **Atteint** |
| **Résilience Bus & Chaos** | Perte messages lors d'une panne worker (`RabbitMQ DLQ`) | `0,0 %` perte (`4/4` Chaos) | **`5/5` rejoués (`0,0 %` perte) · `4 / 4 PASS`** | **Atteint** |
| **ML Anti-*Noisy Neighbor*** | Meilleur F1-Score parmi 3 modèles (`IF`, `LOF`, `Autoencoder`) | `>= 0,85` | **`F1 = 0,8732`**, **`PR-AUC = 1,0000`**, `FPR = 0,61 %`, `1,39 ms` | **Dépassé** |
| **ML FinOps J+30 & S3 ILM** | Erreur `MAPE` backtesting & économie stockage S3 RFM | `MAPE <= 15 %` / `>= 25 %` gain | **`4,46 %` MAPE** / **`-26,07 %` global** (**`-32,67 %`** Resto B) | **Dépassé** |
| **DL ONNX INT8 CPU** | Réduction poids mémoire & fidélité cosinus (`INT8` vs `FP32`) | `-40 %` / `>= 0,99` | **`-74,74 %`** (`1 552 → 392 Ko`) / **`0,99988`** (`p50 = 27,68 ms`) | **Dépassé** |
| **Qualité CI/CD & DevSecOps** | Suite TDD/E2E, lint `Ruff`, `Trivy` `CRITICAL/HIGH` | `100 %` / `0 CVE` | **`41 / 41 OK`**, **`8/8`** `/3d` & `/3d-cloud`, **`0 CVE`** | **Atteint** |
| **Coût Financier Total** | Dépense Cloud, outils Agile, CI/CD et licences sur 3 semaines | `0,00 €` (sans CB) | **`0,00 €`** *(100 % Open-Source & Free Tiers vérifiés)* | **Atteint** |

---

## 3. Justification systématique de chaque technologie à tous les niveaux (Utilité & Choix)

Une architecture Cloud-Native de qualité ne se juge pas au nombre d'outils empilés, mais à la **cohérence des arbitrages** entre sécurité, sobriété matérielle, portabilité et coût. Cette section détaille et justifie de façon exhaustive **chaque technologie retenue sur les 8 niveaux de la pile CLIA**, en précisant systématiquement son **utilité technique**, les **alternatives écartées** et la **raison pertinente de son choix**.

### 3.1 Niveau 1 — Infrastructure, stratégie de migration et hébergement Cloud (IaaS / Hybride)

| Technologie / Concept | Utilité technique précise | Alternatives écartées | Justification pertinente du choix dans CLIA |
|---|---|---|---|
| **Stratégie *Replatform + Refactor* (vs *Lift-and-Shift*)** | Modernise le stockage (objet S3), l'identité (OIDC) et les flux (bus AMQP) au lieu de copier l'application monolithique sur une VM. | *Rehost* (*Lift-and-Shift*) sur VM unique. | Le *Rehost* conserve le stockage POSIX non scalable et l'absence de cloisonnement multi-tenant ; le *Refactor* rend la plateforme résiliente et *stateless*. |
| **Principe *Local-First, Cloud-Portable* & *12-Factor App*** | Reproduit fidèlement en local les API Cloud standards (`K8s`, `S3`, `OIDC`, `AMQP`, `PromQL`) avec configuration par variables d'environnement / `ConfigMap`. | Dépendance exclusive à un fournisseur Cloud propriétaire (AWS/Azure/GCP payants). | Élimine le risque d'expiration de crédits étudiants et le *vendor lock-in* : les mêmes manifests `OpenTofu`/`Helm` se déploient sur `k3d` ou Oracle OKE sans réécrire le code. |
| **GitHub Codespaces (`DevContainer` + `Docker-in-Docker`)** | Fournit un environnement Cloud managé (`2 vCPU / 8 Go RAM`, `Python 3.11`, `k3d`, `Helm`, `OpenTofu`) avec URL HTTPS publique fixe (`port 8000`) et démarrage automatique (`postStartCommand`). | **Hugging Face Spaces Free**, **Render Free**, **tunnels anonymes `trycloudflare` / `localhost.run`**. | Choix validé par l'expérience terrain : Hugging Face Free a retourné `HTTP 403` (*quota CPU Basic = 0* sur compte neuf), Render Free a exigé une carte bancaire et `trycloudflare` a expiré (`NXDOMAIN`) au changement de Wi-Fi. Codespaces offre `60 h/mois` gratuites, `0 CB`, timeout porté à `240 min` et URL HTTPS stable en 4G/5G. |
| **Serveur PC Local (`0.0.0.0:8000` / Wi-Fi LAN)** | Double l'hébergement Cloud par un runtime autonome (`local_server.py --warmup`, `196 Mo RAM`) accessible en local et sur réseau LAN. | Serveur distant unique sans plan de secours. | Supprime tout « effet démo » en salle en cas de coupure Internet : bascule instantanée et transparente sur `http://127.0.0.1:8000` avec les mêmes routes (`/demo`, `/3d-cloud`, `/3d`, `/drift`). |

### 3.2 Niveau 2 — Orchestration, conteneurisation et exposition réseau (CaaS)

| Technologie / Concept | Utilité technique précise | Alternatives écartées | Justification pertinente du choix dans CLIA |
|---|---|---|---|
| **Kubernetes (`k3s v1.31.4` CNCF) via `k3d` (`ADR-01`)** | Orchestre un cluster multi-nœuds réel (`1 server + 2 agents`) dans Docker avec planification, DNS interne, *self-healing* et isolation native. | **AWS EKS / GKE** (`~73 $/mois` de control plane), **Docker Compose** seul, **Minikube** mono-nœud. | Docker Compose n'offre ni `NetworkPolicy`, ni `ResourceQuota`, ni `Admission Controller` `Kyverno` ; `k3s` (binaire `< 100 Mo`) divise par deux la RAM du control plane tout en restant 100 % conforme CNCF. |
| **Helm (`6` Charts allégés `values-*.yaml`)** | Package, paramètre et déploie de manière idempotente `kube-prometheus-stack`, `PostgreSQL`, `Keycloak`, `RabbitMQ`, `MinIO` et `OpenCost`. | Manifests YAML bruts écrits à la main ou opérateurs lourds non plafonnés. | Permet de calibrer finement les `requests`/`limits` de toute la plateforme sous **`1,81 GiB` req / `3,50 GiB` lim** afin de tenir confortablement sur un PC étudiant de `16 Go RAM`. |
| **Docker Multi-Stage (`python:3.13-alpine`) & Durcissement Noyau** | Sépare la phase de compilation (`builder`) d'un `runtime` minimal exécuté en `USER 10001` (`runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `seccompProfile: RuntimeDefault`, `capabilities.drop: ALL`). | Image mono-étape `python:3.11-slim` exécutée en `root` avec `pip`/`setuptools` présents. | Réduit la RAM réelle de `clia/api-gateway` à **`38 MiB`**, supprime les outils exploitables après intrusion et permet d'atteindre **`0 CVE CRITICAL/HIGH`** au scan Trivy. |
| **Traefik v3 (Ingress Controller L7)** | Assure le routage HTTP/HTTPS par nom d'hôte (`tenant-*.localtest.me`, `api.localtest.me`, `grafana.localtest.me`), la terminaison TLS et le *rate-limiting*. | NGINX Ingress ou HAProxy déployés séparément. | Livré nativement avec `k3s` (aucune surcharge RAM additionnelle) et directement compatible avec les objets standards `networking.k8s.io/v1 Ingress`. |
| **FileBrowser `v2.32.0` (`ADR-03`)** | Fournit à chaque locataire une interface web collaborative de gestion de fichiers connectée au stockage objet et au SSO, en `readOnlyRootFilesystem` via `emptyDir` bornés. | **Nextcloud + Collabora/OnlyOffice** (`> 3 Go RAM` par locataire). | Écrit en Go, `FileBrowser` consomme seulement **`~64 MiB`** par entreprise, rendant possible l'exécution simultanée de plusieurs locataires isolés + observabilité + IA sur un poste de `16 Go`. |

### 3.3 Niveau 3 — Infrastructure-as-Code (IaC) et Policy-as-Code (PaC)

| Technologie / Concept | Utilité technique précise | Alternatives écartées | Justification pertinente du choix dans CLIA |
|---|---|---|---|
| **OpenTofu (HCL · licence MPL-2.0)** | Provisionne de manière déclarative et reproductible les namespaces plateforme et le module multi-tenant (`infra/opentofu/modules/tenant/`). | **Terraform** (passé sous licence BSL restrictive en 2023), scripts `kubectl` impératifs (*Click-Ops*). | Garantit une pile **100 % open-source libre** (Linux Foundation / CNCF) pleinement compatible avec l'écosystème Terraform ; le module HCL est réutilisé en direct pour générer les diffs *Right-Sizing* FinOps. |
| **`ResourceQuota`, `LimitRange`, `NetworkPolicy` & `ServiceAccount`** | Impose des plafonds CPU/RAM/Pods (`1000m`, `1Gi`, `6 pods`), un pare-feu L3/L4 **Default-Deny** (CNI `kube-router`) et `automountServiceAccountToken: false`. | Partage libre du cluster sans bornes réseau ni limites par namespace. | Empêche structurellement les mouvements latéraux inter-entreprises (`tenant-A ↔ tenant-B` bloqué) et protège les voisins lors d'un pic applicatif (*Noisy Neighbor*). |
| **Kyverno (`3 ClusterPolicies` en mode `Enforce`)** | Contrôleur d'admission Kubernetes bloquant avant exécution tout pod `root`, sans `requests/limits`, utilisant `:latest` ou dépourvu des étiquettes `finops.cloud/tenant` et `cost-center`. | **OPA / Gatekeeper** (langage propriétaire Rego), audits manuels a posteriori. | Les politiques `Kyverno` s'écrivent en **pur YAML Kubernetes** (courbe d'apprentissage réduite, maintenabilité immédiate) ; le mode `Enforce` rend la conformité *Zero-Trust* et FinOps impossible à contourner. |
| **Image Tag Pinning (`!*:latest`)** | Interdit les tags d'images mutables via `03-disallow-latest-tag.yaml` et impose des versions explicites (`1.0.0`, `v1.31.4-k3s1`, `1.121.5`). | Déploiement avec `:latest`. | Garantit que l'image qui s'exécute sur le cluster est strictement identique à celle auditée par Trivy dans la CI, et fiabilise tout rollback. |

### 3.4 Niveau 4 — Multi-Tenancy, identité IAM et sécurité Zero-Trust

| Technologie / Concept | Utilité technique précise | Alternatives écartées | Justification pertinente du choix dans CLIA |
|---|---|---|---|
| **Modèle *Bridge-Silo* (`ADR-02`)** | Mutualise les services de contrôle (`Keycloak`, `MinIO`, `RabbitMQ`, `Prometheus`) tout en cloisonnant chaque client par `Namespace`, `NetworkPolicy`, `Bucket S3`, groupe OIDC et `FORCE RLS`. | **Silo pur** (1 cluster Kubernetes par PME : coût/RAM prohibitif) ou **Pool pur** (tables partagées sans RLS : risque fuite critique). | Seul modèle réalisable sur `16 Go RAM` qui offre une **défense en profondeur sur 4 couches indépendantes** tout en maintenant la mutualisation économique d'un SaaS. |
| **Keycloak 26 (`OIDC / SSO`)** | Fédère l'authentification des utilisateurs, gère le royaume `clia-saas` (`realm-clia-saas.json`) et injecte les claims signés `tenant_id`, `company_id`, `cost_center` et `roles`. | Authentification maison en base applicative, **Auth0** SaaS dépendant d'Internet. | Standard IAM open-source (CNCF Incubating, `0 €`), optimisé en local (`-Xmx512m`, `KC_CACHE: local`), offrant nativement SSO, PKCE et mappers OIDC multi-tenants. |
| **JWT Signés + RBAC 4 Rôles (`NIST SP 800-207`)** | Transporte l'identité vérifiée de façon *stateless* dans `Authorization: Bearer <jwt>` et distingue `tenant_user`, `compliance_officer`, `finops_admin` et `platform_admin`. | Sessions serveur en mémoire non signées ou confiance dans un `tenant_id` envoyé dans le corps JSON. | Applique strictement le *Zero-Trust* : aucune route métier ne répond sans JWT (`HTTP 401`) et le `tenant_id` n'est **jamais** lu depuis les paramètres client, neutralisant l'usurpation inter-entreprises (`HTTP 403`). |
| **10 Utilisateurs / Entreprise (`UUIDv5`) + `PBKDF2-HMAC-SHA256`** | Provisionne `30` comptes entreprises uniques (`prenom.nom@entreprise.ma`) + `4` Admins étudiants (`M1–M4`) + `10` comptes par nouveau client onboardé, avec mots de passe hachés/salés. | Clés primaires auto-incrémentées (`1, 2, 3`), mots de passe en clair ou `MD5`/`SHA-1`. | Les `UUIDv5` (128 bits) empêchent toute collision inter-entreprises et toute attaque par énumération d'ID ; `PBKDF2-HMAC-SHA256` avec sel aléatoire protège contre les attaques par force brute. |

### 3.5 Niveau 5 — Persistance SQL RLS, stockage objet S3, Coffre PDF et bus événementiel (PaaS)

| Technologie / Concept | Utilité technique précise | Alternatives écartées | Justification pertinente du choix dans CLIA |
|---|---|---|---|
| **PostgreSQL 16 (`ENABLE + FORCE ROW LEVEL SECURITY`)** | Stocke les métadonnées (`tenants`, `users`, `documents`, `pdf_documents`, `pdf_test_reports`, `hitl_reviews`, `s3_access_events`, `finops_forecasts`) avec filtrage moteur `current_setting('app.current_tenant')`. | **MySQL/MariaDB** (pas de RLS natif équivalent), filtrage `WHERE tenant_id = ?` uniquement en Python, **MongoDB**. | `FORCE RLS` applique l'isolation au niveau du moteur SGBD **même pour le propriétaire de la table** : une erreur de requête applicative renvoie `0` ligne au lieu de fuiter un autre client. |
| **MinIO S3 (`3 Buckets/Tenant`) + `SSE-S3` + `ILM`** | Stockage objet compatible API Amazon S3 (`-hot`, `-cold`, `-quarantine`), chiffrement au repos, notifications d'upload et transitions automatiques de cycle de vie (`ilm-policy.json`). | Système de fichiers local POSIX, **AWS S3** payant, **Ceph** (trop lourd pour 16 Go RAM). | Offre localement à `0 €` l'intégralité des primitives S3 (tags, quarantaine atomique, ILM `-23,91 %` à `-32,67 %`) et garantit la souveraineté locale RGPD / Loi 09-08. |
| **Cloudflare R2 (`Zero-Egress` DR)** | Réplication hybride hors-site des buckets chauds (`sync-cloudflare-r2.sh`, `mc mirror`) sur le Free Tier (`10 Go/mois`, **`0 $` de frais d'egress**). | Réplication AWS S3 / GCS facturant les frais de bande passante sortante (*egress*). | Prouve la portabilité hybride de MinIO vers un Cloud public sans risque de facture imprévisible lors d'une restauration après sinistre (*Disaster Recovery*). |
| **Coffre PDF Sécurisé (`Option 1`, `SHA-256`, `Presigned URLs HMAC`)** | Valide MIME (`application/pdf`), `%PDF-`, `%%EOF`, taille `<= 5 Mo`, anti-scripts (`/JavaScript`, `/Launch`), stocke dans `/storage/{company_id}/{user_id}/{document_id}.pdf` (accès direct bloqué `403`), exécute 4 tests ciblés liés au triplet `(doc, user, company)` et délivre des liens signés temporaires `?sig=...`. | Accès direct par dossier statique public ; partage ouvert entre tous les collègues d'une société ou silo individuel pur bloquant tout audit. | L'**Option 1** (*Propriétaire + superviseurs `compliance_officer`/`finops_admin` de la même société = `200` ; autre collègue `tenant_user` = `403` ; autre société = `403`*) concilie confidentialité individuelle (paie, contrats) et audit interne DAF/DPO ; les URLs signées HMAC évitent d'exposer le stockage ou les secrets S3. |
| **RabbitMQ 4.0.5 (`AMQP`, `Topic Exchange`, `Quorum DLQ`) & `CloudEvents v1.0`** | Découple l'ingestion S3 des traitements analytiques/alertes via `clia.events`, `3` files métiers (`dl.ingest`, `dl.hitl.review`, `finops.anomalies`) et une file de lettres mortes répliquée `clia.dlq`, avec contrats JSON Schema CNCF. | Appels HTTP synchrones directs (perte si worker crashé), **Apache Kafka** (empreinte RAM/ZooKeeper/KRaft excessive pour `<= 3,5 Go`). | Assure **`0,0 %` de perte** en cas de panne worker (prouvé en Chaos S3 : `5/5` messages rejoués) dans un budget mémoire modéré ; `CloudEvents v1.0` standardise et valide strictement chaque message. |

### 3.6 Niveau 6 — API Gateway, collaboration temps réel SSE et interfaces interactives (SaaS)

| Technologie / Concept | Utilité technique précise | Alternatives écartées | Justification pertinente du choix dans CLIA |
|---|---|---|---|
| **FastAPI + Uvicorn (ASGI) & `local_server.py`** | Expose une API REST documentée OpenAPI (`/openapi.json`), vérifie JWT/RBAC, gère les uploads binaires PDF, les flux SSE et les sondes `HEAD/GET /healthz`. | **Spring Boot (JVM)** (empreinte RAM `> 300 Mo` par service), **Flask WSGI** (synchrone, moins adapté au streaming SSE). | Démarre en `< 2 s`, consomme `38 MiB` dans son conteneur Alpine et s'interface nativement avec l'écosystème Python ML/DL (`numpy`, `scikit-learn`, `pdfminer.six`). |
| **SSE (*Server-Sent Events*, `text/event-stream`)** | Pousse en temps réel vers tous les onglets d'une même entreprise commentaires, uploads PDF, validations comptables et alertes FinOps (`/api/v1/events/stream`). | **Short/Long Polling** (surcharge requêtes inutiles), **WebSockets** (négociation bidirectionnelle plus fragile derrière certains reverse proxies HTTPS). | Parfaitement adapté aux notifications serveur → client, 100 % HTTP natif, reconnexion automatique intégrée au navigateur (`EventSource`) et cloisonné par `tenant_id`. |
| **Portail `/demo` & Studios 3D (`/3d-cloud`, `/3d`) Autonomes** | Offrent une interface métier login-gated complète + deux vitrines 3D interactives (moteur Canvas 2D/3D pur 60 FPS sans CDN) exécutant respectivement `8` tests Cloud et `8` tests IA réels. | SPA React/Next.js + Three.js chargés depuis des CDN externes. | Zéro étape de build Node.js, **100 % fonctionnel hors-ligne** en salle sans risque de blocage CDN/CORS, temps de chargement instantané et preuves *Attendu vs Observé* inspectables en direct. |

### 3.7 Niveau 7 — Intelligence Artificielle Bi-Modale (Deep Learning ONNX & Machine Learning FinOps)

| Technologie / Concept | Utilité technique précise | Alternatives écartées | Justification pertinente du choix dans CLIA |
|---|---|---|---|
| **Deep Learning Quantifié `ONNX INT8` CPU (`ADR-04`)** | Exécute localement la classification multimodale comptable et le scanner DLP PII (RGPD / Loi 09-08 : `CIN`, `IBAN MA` 28 car., Luhn) sans GPU. | Inférence **PyTorch FP32** lourde, **GPU Cloud payant**, **API LLM/OCR SaaS externes** (OpenAI/Azure). | Réduit la mémoire des poids de **`-74,74 %`** (`1 552 → 392 Ko`), abaisse la latence p50 à **`27,68 ms`** (`p95 = 31,83 ms`) avec **`0,99988`** de fidélité cosinus, tout en garantissant la souveraineté locale des données sensibles. |
| **Routage d'Incertitude HITL DL (`ADR-05`)** | Route automatiquement vers `dl.hitl.review` tout document ambigu ($p_{\max} < 0,80$ ou entropie $H_{\text{norm}} > 0,45$) pour arbitrage humain par un `compliance_officer`. | Classification 100 % automatique sans seuil de confiance. | Élimine les erreurs silencieuses sur des scans flous ou frontières et associe automatisation IA et responsabilité réglementaire humaine. |
| **Autoencoder ONNX (`6→4→2→4→6`) vs `Isolation Forest` & `LOF`** | Détecte les anomalies multi-variables *Noisy Neighbor* (CPU, RAM, throttling, S3 PUT, coût) et publie un CloudEvent `clia.finops.anomaly.v1`. | `Isolation Forest` (`F1 = 0,5000`, `159 ms`), `LOF` (`F1 = 0,7045`, `83 ms`), seuils statiques simples. | Benchmark empirique clair : l'autoencodeur capture la rupture de corrélation inter-métriques avec **`F1 = 0,8732`**, **`PR-AUC = 1,0000`**, **`FPR = 0,61 %`** et une inférence en **`1,39 ms`**. |
| **`HistGradientBoostingRegressor` Quantile (`J+30`) & `P95 × 1,20`** | Prédit les coûts à 30 jours avec intervalle de confiance `90 %` (`[p05 ; p95]`) et calcule des quotas OpenTofu déterministes (`P95 × 1,20`). | Moyennes mobiles naïves ou sur-allocation statique manuelle. | Atteint **`4,46 %` MAPE** (cible `<= 15 %`) et supprime le gaspillage *idle* (`-$13,20/mois` sur les 3 sociétés) tout en gardant une marge de sécurité `+20 %` anti-OOMKill. |
| **`HistGradientBoostingClassifier` RFM S3 Tiering** | Prédit la probabilité de refroidissement des objets S3 (Récence, Fréquence, Volume) pour piloter les transitions `MinIO ILM` (`Hot / Warm / Cold`). | Règles fixes d'âge identiques pour tous les métiers (ex. 30 jours uniformes). | Atteint **`ROC-AUC = 0,8764`** (`Brier = 0,1433`) et adapte le tiering au profil de chaque PME (`-23,91 %` sur Société E&E, **`-32,67 %`** sur les tickets Z de Restaurant B). |

### 3.8 Niveau 8 — Observabilité, FinOps FOCUS, résilience Chaos et chaîne DevSecOps CI/CD

| Technologie / Concept | Utilité technique précise | Alternatives écartées | Justification pertinente du choix dans CLIA |
|---|---|---|---|
| **FinOps `FOCUS` + `OpenCost` + `Prometheus` (`cAdvisor`/`kube-state-metrics`) + `Grafana` (`ADR-06`)** | Collecte la consommation réelle vs les `requests`, calcule les coûts virtuels par `cost_center` via règles PromQL (`finops-rules.yaml`) et affiche 3 dashboards métier (`CLIA 01–03`). | **Datadog / New Relic / CloudHealth** (licences payantes), suivi CPU brut sans valeur monétaire. | Pile CNCF 100 % gratuite qui traduit les métriques d'infrastructure en langage financier exploitable par un DAF (`USD/h`, gaspillage *idle*, alertes throttling CFS `> 25 %`). |
| **Détecteur Data Drift (`KS` + `PSI`, route `/drift`)** | Compare la distribution de télémétrie courante à la référence (`2 160` vs `2 160` lignes) sur 6 features et rend un rapport HTML dynamique Evidently-compatible. | Absence de surveillance de dérive post-déploiement. | Alerte automatiquement dès qu'un changement de profil de charge (`+90 %` testable en live) invalide les modèles FinOps ou les quotas. |
| **Chaos Engineering (`4` scénarios automatisés)** | Injecte volontairement des attaques/pannes (Zero-Trust, PII C3, panne worker RabbitMQ, pic CPU *Noisy Neighbor*) via `tests/chaos/run_all_scenarios.py`. | Validation purement théorique par schémas d'architecture. | Fournit une preuve expérimentale reproductible de la résilience (notamment `0,0 %` de perte sur `clia.dlq`) en local et en CI. |
| **GitHub Actions (`5` Jobs) + `Trivy` (SHA-Pinned) + `Ruff` + `Jira Cloud Free`** | Automatise lint, `41` tests TDD/E2E, `tofu validate`, scan IaC/Docker `Trivy`, smoke test HTTP conteneur et règle de traçabilité `CLIA-<id>` sur chaque PR. | **Jenkins** auto-hébergé (coût RAM/maintenance), actions GitHub non épinglées par SHA. | Gratuit sur dépôt public ; l'épinglage par commit SHA 40 caractères (`a9c7b0f...`) protège contre les attaques *supply chain* (incident `trivy-action` de mars 2026) et garantit `0 CVE CRITICAL/HIGH`. |

---

## 4. Conception et architecture détaillée de la plateforme CLIA

### 4.1 Architecture Cloud-Native 4 couches (*Bridge-Silo*) et défense en profondeur

La plateforme est structurée en **4 couches Cloud-Native découplées** (déclinées en `7` couches logiques dans les namespaces Kubernetes `platform-core`, `platform-data`, `ai-platform`, `finops-ml`, `monitoring`, `kyverno` et `tenant-*`) :

1. **Couche 4 — SaaS Multi-Locataires, IAM & Edge Zero-Trust :** portail collaboratif `/demo` (`30` utilisateurs entreprises + `5` comptes plateforme dont les `4` étudiants `M1–M4`), `Keycloak 26` OIDC, `Traefik v3` + `API Gateway FastAPI/SSE` et hébergement hybride `GitHub Codespaces` + PC Local.
2. **Couche 3 — Orchestration CaaS, IaC & Policy-as-Code :** cluster `k3d` (`k3s v1.31.4`, `1` server + `2` agents), `6` charts `Helm` (`<= 3,50 Go`), modules `OpenTofu` (`Namespace`, `ResourceQuota`, `LimitRange`, `NetworkPolicy Default-Deny`) et `3 ClusterPolicies Kyverno Enforce`.
3. **Couche 2 — PaaS Données Cloisonnées & Bus Asynchrone :** `MinIO S3` (buckets `-hot`, `-cold`, `-quarantine` + `ILM` + DR `Cloudflare R2`), **Coffre PDF Sécurisé HMAC Option 1**, `PostgreSQL 16` (`ENABLE + FORCE RLS`) et `RabbitMQ 4.0.5` (`clia.events`, `clia.dlx`, `clia.dlq` quorum).
4. **Couche 1 — IA Bi-Modale, FinOps, Observabilité & DevSecOps :** pipeline DL Multimodal/DLP `ONNX INT8` + file `dl.hitl.review`, moteur ML FinOps (Autoencoder, Forecast J+30, S3 RFM), `Prometheus`/`OpenCost`/`Grafana`/`/drift`, `Chaos 4/4` et `GitHub Actions` (`Trivy SHA`).

![Architecture Cloud-Native 4 couches Bridge-Silo](./assets/slides/s02_cloud_layers.png)

*Figure 1 — Architecture Cloud-Native 4 couches (modèle hybride Bridge-Silo) : isolation systématique de la couche réseau jusqu'au stockage S3 et aux lignes SQL.*

![Studio 3D Cloud Computing déployé en direct sur GitHub Codespaces](./assets/slides/s01_studio_3d_cloud_live.png)

*Figure 2 — Studio 3D dédié au Cloud Computing (`/3d-cloud`) vérifié en direct sur GitHub Codespaces (`8 / 8 PASS` : `4` tests Zero-Trust/Collab + `4` tests Infra/FinOps/Chaos).*

### 4.2 Profils multi-entreprises et modèle d'isolation à 10 utilisateurs par société

Pour démontrer un cas métier crédible de **Facturation & Comptabilité Multi-Locataires**, CLIA héberge trois sociétés aux profils de charge contrastés plus une capacité d'onboarding dynamique à chaud :

| Locataire (`company_id`) | Entreprise & Secteur | Centre de coût | Utilisateurs isolés (`UUIDv5`) | Profil Cloud, PDF & FinOps |
|---|---|---|---|---|
| **`societe-ee`** | **Société E&E** *(Énergie, Ingénierie B2B)* | `cc-ee-01` | `10` comptes (`sanae.benali`, `karim.tazi`, `rachid.bennani`…) | Charge bureau lun–ven, Coffre PDF Option 1, Right-Sizing `500m→375m`, S3 ILM `-23,91 %` |
| **`telecom-a`** | **Opérateur Télécom A** *(Télécoms B2B/B2C)* | `cc-tel-01` | `10` comptes (`youssef.amrani`, `nadia.idrissi`…) | Pics fin de mois, DLP PII `CIN`/`IBAN MA` → Quarantaine C3, test *Noisy Neighbor* |
| **`restaurant-b`** | **Restaurant B** *(Restauration PME)* | `cc-resto-01` | `10` comptes (`omar.chraibi`, `salma.berrada`…) | Saisonnalité soirées/week-ends, scans tickets Z en HITL DL, fort S3 Cold `-32,67 %` |
| **`cabinet-audit-c`** *(live)* | **Onboarding dynamique** *(4e locataire à chaud)* | `cc-audit-01` | `10` nouveaux `UUIDv5` créés à la volée | Namespace OpenTofu, 3 buckets S3, espace comptable vierge (`0` fuite cross-tenant) |

### 4.3 Registre consolidé des décisions d'architecture (ADR-01 à ADR-06)

| ID | Décision Retenue | Alternative Écartée | Justification Synthétique |
|---|---|---|---|
| **ADR-01** | `k3d` (`k3s v1.31.4`) + `OpenTofu` + `Helm` | EKS / GKE (`~73 $/m`) ou Docker Compose | Vraies primitives K8s (`NetworkPolicy`, `Quota`, `Kyverno`) à `0 €` hors-ligne. |
| **ADR-02** | Multi-Tenancy hybride **Bridge-Silo** | Silo pur (1 cluster/PME) ou Pool sans RLS | Équilibre optimal RAM (`<= 3,5 Go` Helm) et isolation prouvée sur 4 couches. |
| **ADR-03** | `FileBrowser v2.32.0` (`64 Mi`/tenant) | Nextcloud + Collabora (`> 3 Go`/tenant) | Autorise plusieurs entreprises isolées en parallèle sur un poste `16 Go RAM`. |
| **ADR-04** | Quantification `ONNX INT8` CPU local | PyTorch FP32 lourd ou API SaaS externe | `-74,74 %` RAM poids, `0,99988` fidélité et souveraineté RGPD/Loi 09-08. |
| **ADR-05** | Routage HITL DL ($p_{\max}<0,80$ / $H_{\text{norm}}>0,45$) | Classification automatique sans supervision | Émet `clia.dl.hitl.review.v1` pour arbitrage humain sur les cas incertains. |
| **ADR-06** | Standard FinOps `FOCUS` + `OpenCost` | Métriques brutes CPU/RAM sans coûts | Convertit la télémétrie en `USD/h`, prévisions J+30 et économies ILM/OpenTofu. |

---

## 5. Réalisation technique, mise en œuvre et gouvernance Agile

### 5.1 Déploiement reproductible de l'infrastructure Cloud-Native

La réalisation a été orchestrée sur **3 Sprints Scrum** (`32 / 32` *work items* terminés sur Jira Cloud) en respectant une séparation claire entre infrastructure déclarative et code applicatif :

1. **Cluster `k3d` (`infra/k3d/cluster-config.yaml`) :** création de `clia-minisaas` (`1` server + `2` agents `rancher/k3s:v1.31.4-k3s1`), ports `80/443/9001/15672/3000` exposés sur le load balancer et seuils d'éviction kubelet protecteurs (`memory.available<500Mi`).
2. **Module déclaratif OpenTofu (`infra/opentofu/modules/tenant/main.tf`) :** génération idempotente par locataire d'un `kubernetes_namespace`, d'un `ServiceAccount` (`automount_service_account_token = false`), d'un `ResourceQuota`, d'un `LimitRange`, d'une `NetworkPolicy` Default-Deny (autorisant uniquement Traefik, DNS `53` et `platform-core`/`platform-data`) et d'un `ConfigMap tenant-context`.
3. **Garde-fous Kyverno (`infra/kyverno/`) :** 3 `ClusterPolicy` en mode **`Enforce`** (`01-require-finops-labels.yaml`, `02-require-nonroot-and-limits.yaml`, `03-disallow-latest-tag.yaml`).
4. **Socle PaaS & Observabilité Helm (`infra/helm/install-platform.sh`) :** génération aléatoire des secrets (zéro secret codé en dur dans Git), injection automatique du schéma `01_schema_rls.sql`, de la topologie RabbitMQ (`definitions.json`, 4 files dont `clia.dlq` quorum) et des 3 dashboards Grafana (`CLIA 01–03`).

![Provisioning déclaratif OpenTofu HCL et SQL FORCE RLS](./assets/slides/s04_opentofu_rls.png)

*Figure 3 — Bloc HCL OpenTofu synchronisé en direct (quotas `375m`/`398Mi`, `max_pods=6`) et politiques SQL `PostgreSQL 16 FORCE ROW LEVEL SECURITY`.*

### 5.2 Sécurité Multi-Tenant, Coffre PDF Option 1 et Double Hébergement Live

1. **Portail strictement protégé par login (`/demo`) :** aucun jeton n'est préchargé avant `POST /api/v1/auth/login` ; le moteur d'authentification (`services/api-gateway/app/service.py`) vérifie les mots de passe hachés `PBKDF2-HMAC-SHA256`, émet un JWT signé portant `(user_id, tenant_id, company_id, cost_center, roles)` et purge intégralement le DOM à la déconnexion.
2. **Moteur PDF sécurisé (`services/api-gateway/app/pdf_engine.py`) :** validation binaire stricte (MIME `application/pdf`, `%PDF-`, `%%EOF`, taille `<= 5 Mio`, détection de jetons actifs `/JavaScript`, `/JS`, `/Launch`, `/OpenAction`, `/EmbeddedFile`), stockage confiné dans `/storage/{company_id}/{user_id}/{document_id}.pdf` avec contrôle anti-traversée de répertoire (`Path.is_relative_to`), calcul et revérification `SHA-256` à chaque lecture, 4 analyses ciblées (*Intégrité*, *Structure*, *Extraction `pdfminer.six`*, *Conformité RGPD/09-08*) enregistrées sous le triplet `(document_id, user_id, company_id)`, téléchargement par URL signée temporaire `HMAC-SHA256` (`?sig=...`) et blocage systématique `HTTP 403` sur `/storage/*`. `12` PDFs corporate réalistes (3 par société) sont versionnés dans `data/sample_pdfs/` pour les tests.
3. **Double hébergement live sans carte bancaire :** `.devcontainer/devcontainer.json` et `.devcontainer/start-demo.sh` démarrent automatiquement la passerelle sur le port `8000` (visibilité **Public**, timeout d'inactivité `240 min`) dans **GitHub Codespaces**, doublé par le serveur PC local (`0.0.0.0:8000`) et supportant les requêtes `HTTP HEAD` de monitoring continu.

![Portail Login Zero-Trust sur GitHub Codespaces](./assets/slides/s05_login_codespaces.png)

*Figure 4 — Écran d'authentification Zero-Trust en ligne sur GitHub Codespaces (`/demo`) : 3 entreprises (`30` utilisateurs isolés) + équipe projet CLIA (`5` admins).*

---

## 6. Campagne de tests, résultats empiriques et validation live

### 6.1 Preuves d'isolation sur cluster Kubernetes `k3d` et API Zero-Trust

| Vérification | Protocole Exécuté | Résultat Observé | Conclusion |
|---|---|---|---|
| **Isolation Réseau L3/L4 (`NetworkPolicy`)** | Pod sonde dans `tenant-finance` interrogeant `tenant-finance` puis `tenant-tech` | Intra-tenant : `200 OK` · Cross-tenant : **`Connection refused`** | Isolation réseau appliquée au niveau du CNI `kube-router`. |
| **Admission *Zero-Trust* (`Kyverno`)** | `kubectl run rogue-pod --image=nginx:latest --dry-run=server` | **Rejeté en direct** sur les 3 `ClusterPolicy` simultanément | Aucun pod root, `:latest` ou non étiqueté ne peut démarrer. |
| **Isolation Base (`PostgreSQL FORCE RLS`)** | Insertion sous `app.current_tenant='finance'` puis `SELECT count(*)` sous `'tech'` | `finance: 1 ligne` · **`tech: 0 ligne`** | Étanchéité garantie par le moteur PostgreSQL 16. |
| **Test Live #1 — API Zero-Trust (`401`/`403`)** | Connexion `salma.berrada@restaurant-b.ma` → appel `GET /tenants/societe-ee/users` & `/whoami` sans JWT | Sans JWT : **`HTTP 401`** · Cross-tenant : **`HTTP 403 Forbidden`** | Imperméabilité stricte entre les 30 comptes entreprises. |
| **Test Live #2 — Coffre PDF HMAC** | Upload PDF réel (`201`), `SHA-256`, 4 tests PDF (`4/4 PASS`), presign + download (`200`), `GET /storage/...` | **`201` / `4/4 PASS` / `200` (`SHA-256` intact) / `403` sur `/storage/`** | Cycle documentaire sécurisé vérifié de bout en bout. |
| **Collaboration SSE & Matrice Option 1 (`CL-4`)** | Commentaire Sanae (SSE `200`), validation Sanae (`403`), PDF par Karim (`200`), Rachid (`403`), Télécom A (`403`) | **`5 / 5 PASS`** (`OPT1 403` prouvé en live dans `/3d-cloud`) | Conciliation confidentialité individuelle + audit superviseur. |

![Preuve Isolation Zero-Trust HTTP 403](./assets/slides/s08_zerotrust_403_isolation.png)

*Figure 5 — Preuve live d'imperméabilité multi-locataires (`HTTP 403 Forbidden`) sur `restaurant-b → societe-ee/users` et annuaire isolé de 10 UUIDs.*

![Preuve Collaboration SSE, RBAC et Option 1 sur Studio 3D Cloud](./assets/slides/s12_option1_cl4_live.png)

*Figure 6 — Vérification live du scénario `CL-4` (`5/5 PASS`) sur `/3d-cloud` : canal SSE (`200`), garde-fou RBAC (`403`), Superviseur Karim (`200`) vs Collègue Rachid (`403`) et Télécom A (`403`).*

### 6.2 Résultats empiriques de l'IA Bi-Modale (DL ONNX INT8 & ML FinOps)

#### Benchmark anti-*Noisy Neighbor* (`4 320` points horaires sur 3 sociétés, `31` anomalies injectées)

| Modèle Évalué | Precision | Recall | F1-Score | PR-AUC | FPR | Latence CPU | Décision |
|---|---:|---:|---:|---:|---:|---:|---|
| `Isolation Forest` (`n=200`) | `0,4082` | `0,6452` | `0,5000` | `0,6095` | `1,96 %` | `159,40 ms` | Écarté |
| `LOF` (`novelty=True`, `k=25`) | `0,5439` | `1,0000` | `0,7045` | `1,0000` | `1,76 %` | `83,41 ms` | Challenger |
| **`Autoencoder ONNX`** (`6→4→2→4→6`, P99.5) | **`0,7750`** | **`1,0000`** | **`0,8732`** | **`1,0000`** | **`0,61 %`** | **`1,39 ms`** | **Promu** |

#### Prévision FinOps J+30, *Right-Sizing* OpenTofu et Tiering S3 ML

| Entreprise | MAPE (14 j) | Budget / Mois | Prévision J+30 (IC 90 %) | Idle (30 j) | Right-Sizing (`P95 × 1,20`) | Gain K8s | Gain S3 ILM |
|---|---:|---:|---:|---:|---|---:|---:|
| **`societe-ee`** | `4,62 %` | `16,00 $` | `15,43 $` `[15,05 ; 16,11]` | `8,58 $` | `500m→375m` / `512Mi→398Mi` | **`-3,18 $/m`** | **`-23,91 %`** |
| **`telecom-a`** | `4,53 %` | `22,00 $` | `24,82 $` *(Alerte dépassement)* | `13,11 $` | `750m→524m` / `768Mi→506Mi` | **`-5,92 $/m`** | **`-21,76 %`** |
| **`restaurant-b`** | `4,22 %` | `14,00 $` | `15,38 $` *(Alerte dépassement)* | `8,56 $` | `500m→338m` / `512Mi→372Mi` | **`-4,10 $/m`** | **`-32,67 %`** |
| **Global (3 sociétés)** | **`4,46 %`** | `52,00 $` | **`55,63 $`** | **`30,25 $`** | Application live OpenTofu + ILM | **`-13,20 $/m`** | **`-26,07 %`** |

- **Benchmark Deep Learning `ONNX INT8` (vérifié live sur `/3d`) :** compression poids de **`1 552,00 Ko` → `392,02 Ko` (`-74,74 %`)**, latence CPU abaissée de **`34,507 ms` (p50) / `63,171 ms` (p95)** en FP32 à **`27,681 ms` (p50) / `31,832 ms` (p95)** en INT8, fidélité cosinus **`0,99988`** (`99,988 %`).
- **Tiering S3 RFM (`600` objets, `8,52 Go`) :** `ROC-AUC = 0,8764`, `Brier = 0,1433`, économie globale `-26,07 %` (jusqu'à `-32,67 %` sur Restaurant B).
- **Contrôle FinOps live :** sur Société E&E, `POST /apply-rightsizing` abaisse en direct la prévision J+30 de `$15,43` à **`$12,25`**, synchronise le patch HCL OpenTofu et maintient les voisins `ISOLATED_STABLE` (`0 %` d'impact latence) lors d'une simulation de pic CPU.

![Studio 3D IA Bi-Modale vérifié 8/8 PASS](./assets/06-studio-3d-ai-live-8-8.png)

*Figure 7 — Studio 3D IA Bi-Modale (`/3d`) validé en direct **`8 / 8 PASS`** (`DL : 4/4` + `ML : 4/4`, `30,68 s`, `0` erreur console).*

![Gouvernance FinOps, Right-Sizing OpenTofu et Tiering S3 ILM live](./assets/slides/s13_finops_live.png)

*Figure 8 — Onglet FinOps (`/demo`) : prévision J+30 avec enveloppe 90 %, quotas OpenTofu appliqués (`375m/398Mi`), diff HCL et Tiering S3 ILM actif (`-23,91 %`).*

### 6.3 Suite automatisée (`41/41`), Chaos (`4/4`), CI/CD (`0 CVE`) et Jira (`32/32`)

- **Tests automatisés (`python -m unittest discover -s tests -p "test_*.py" -v`) :** **`41 / 41 OK`** couvrant contrats Sprint 1 (`k3d`, `OpenTofu`, `Kyverno`, `Helm`, `PostgreSQL RLS`, `RabbitMQ DLQ`, `CloudEvents`, `DevContainer`, `CI`), pipelines ML/DL (`ONNX INT8`, `DLP 09-08`, `Autoencoder`, `Forecast J+30`, `S3 RFM`, `Data Drift`), isolation stricte `10` utilisateurs/entreprise, Coffre PDF Option 1 (validation MIME/taille/corrompu, SHA-256, URLs signées, `/storage/` `403`, 12 PDFs brandés), routes `HEAD/GET` (`/3d-cloud`, `/drift`), 4 comptes étudiants et les **4 scénarios Chaos**.
- **Chaos Engineering (`4 / 4 PASS`) :** `S1_ONBOARDING_ZERO_TRUST`, `S2_DL_MULTIMODAL_DLP_HITL`, `S3_CHAOS_WORKER_OUTAGE_DLQ` (`5/5` messages préservés et rejoués via `clia.dlq`, **`0,0 %` de perte**) et `S4_NOISY_NEIGHBOR_ML_FINOPS_PIPELINE`.
- **Pipeline DevSecOps CI/CD & Jira :** `5` jobs verts sur GitHub Actions (`0 CVE CRITICAL/HIGH` avec `Trivy v0.36.0` SHA-pinned) et `32 / 32` items terminés sur Jira Cloud `CLIA`.

![Pipeline CI/CD GitHub Actions 5 jobs verts](./assets/03-github-actions-ci-green.png)

*Figure 9 — Pipeline CI/CD GitHub Actions (`5` jobs DevSecOps verts : Ruff + tests, OpenTofu, Trivy IaC, build/scan Docker non-root `0 CVE` et Smart Commit Jira).*

---

## 7. Difficultés rencontrées, analyse critique, limites V1 et feuille de route V2

### 7.1 Retour d'expérience : difficultés réelles rencontrées et résolutions

| # | Difficulté Rencontrée | Cause Racine Diagnostiquée | Solution Technique Appliquée |
|---|---|---|---|
| **1** | **Blocages des offres PaaS gratuites pour la soutenance** | Quota CPU Basic = `0` (`HTTP 403`) sur un nouveau compte Hugging Face Free ; carte bancaire exigée sur Render Free ; expiration (`NXDOMAIN`) des tunnels `trycloudflare`. | Rollback propre des manifests dédiés et architecture **Double Hébergement** : **GitHub Codespaces** (port `8000` Public HTTPS fixe, timeout `240 min`) + **PC Local `0.0.0.0:8000`**. |
| **2** | **Incident Supply Chain `Trivy` & CVE Docker** | Révocation des tags flottants `trivy-action@0.29.0` (mars 2026) et vulnérabilités OS/pip sur `python:3.11-slim`. | Épinglage sur le SHA immuable `v0.36.0` (`a9c7b0f...`) + build multi-stage `python:3.13-alpine` purgé de `pip`/`setuptools` en `USER 10001` → **`0 CVE`**. |
| **3** | **Rejets stricts `Helm v4` & registres publics** | Validation OpenAPI stricte SSA (`Helm v4.3`) sur `kube-state-metrics`, passage payant de `bitnami/*` et erreur `Keycloak 26` (`ISPN000540`). | Correction `containerSecurityContext`, migration sur tags gratuits épinglés `bitnamilegacy/*` et `ghcr.io/opencost`, et configuration `KC_CACHE: local`. |
| **4** | **Connexion `kubectl`/`OpenTofu` sous Windows + `k3d`** | `k3d` résolvait `host.docker.internal` vers une IP LAN obsolète absente du certificat TLS. | Bascule du contexte kubeconfig sur `https://127.0.0.1:<port>` (présent dans le SAN TLS de `k3s`). |
| **5** | **Crash `FileBrowser` en `readOnlyRootFilesystem: true`** | Tentative d'écriture de `/database.db` sur système racine en lecture seule et écoute sur port privilégié `80`. | Volumes `emptyDir` bornés (`/tmp`, `/srv`), `FB_DATABASE=/tmp/filebrowser.db` et `FB_PORT=8080` sous `UID 10001`. |

### 7.2 Limites actuelles (V1) et feuille de route d'améliorations prochaines (V2)

Une démarche d'ingénieur exige d'identifier objectivement les frontières du prototype académique (3 semaines, `0 €`) et de planifier leur levée priorisée :

| Domaine & Limite V1 | Impact / Contrainte Observée | Amélioration Prochaine Prévue (V2) | Priorité |
|---|---|---|---|
| **1. Cluster mono-hôte `k3d` (local `16 Go`)** | Point unique de défaillance (SPOF) matériel et services de données mono-réplica ; pas de haute disponibilité multi-AZ. | Déployer les mêmes modules `OpenTofu`/`Helm` sur **Oracle Cloud OKE Always Free** (`4 OCPU ARM / 24 Go`) ou cluster multi-AZ actif-actif. | **P1 · HA Multi-AZ** |
| **2. Mode démo Codespaces en mémoire & veille `240 min`** | Redémarrage réinitialise les uploads/clients dynamiques et le conteneur se met en veille après `4 h` d'inactivité (`60 h/mois`). | Brancher l'API Gateway sur **PostgreSQL 16 managé persistant** (Neon/Supabase) + **MinIO / Cloudflare R2** + cluster K8s *Always-On*. | **P1 · Persistance** |
| **3. Signature JWT symétrique `HS256` en mode léger** | Hors cluster `k3d`, le serveur autonome utilise un secret `HS256` local au lieu de la validation asymétrique JWKS de Keycloak. | Activer la vérification **`RS256` temps réel via endpoint JWKS Keycloak**, la rotation automatique de clés et le chiffrement **mTLS** inter-pods (`Cilium`/`Istio`). | **P1 · Zero-Trust++** |
| **4. Chiffrement `SSE-S3` & secrets via variables env** | Absence de gestionnaire de secrets centralisé ou de module HSM matériel pour les clés de chiffrement par client. | Intégrer **OpenBao / HashiCorp Vault** + *External Secrets Operator* et chiffrement par clé dédiée par locataire (**BYOK / KMS**). | **P2 · Conformité** |
| **5. Capacité statique (`replicas=1`, déploiement CLI)** | Absence d'auto-scaling élastique selon la charge réelle des files RabbitMQ ou du trafic HTTP entrant. | Mettre en place **HPA + KEDA** (autoscaling piloté par profondeur de files AMQP) et déploiement continu **GitOps via ArgoCD**. | **P2 · Élasticité** |
| **6. Observabilité métriques seules & 0 facturation réelle** | Pas de corrélation de traces distribuées inter-services ni de facturation commerciale automatisée. | Ajouter **OpenTelemetry** (traces Grafana Tempo + logs Loki), réplication DR R2 planifiée (`CronJob`) et module de facturation aligné `FOCUS`. | **P3 · SRE / FinOps** |

---

## 8. Conclusion générale

Au terme de ces trois semaines de conception, d'implémentation et de validation, le projet **CLIA Mini-SaaS** apporte une réponse concrète, chiffrée et reproductible à la transformation Cloud-Native d'une plateforme collaborative multi-locataires. Chaque technologie choisie — du cluster `k3d`/`k3s` à `OpenTofu` et `Kyverno Enforce`, de `Keycloak OIDC` à `PostgreSQL 16 FORCE RLS`, de `MinIO S3`/`Cloudflare R2` au **Coffre PDF HMAC Option 1**, de `RabbitMQ Quorum DLQ` aux flux `SSE`, jusqu'à l'**IA Bi-Modale (`ONNX INT8` & ML FinOps `FOCUS`)** et la CI `Trivy SHA` — a été sélectionnée et arbitrée pour une raison technique précise sous des contraintes réelles de sobriété (`<= 3,50 Go` Helm) et de coût nul (**`0,00 €`**).

Les preuves expérimentales obtenues — **`41 / 41`** tests automatisés, **`4 / 4`** scénarios Chaos (`0,0 %` perte DLQ), **`8 / 8 PASS`** en direct sur `/3d-cloud` et `/3d`, `0` fuite cross-tenant et `0 CVE` — démontrent la maturité technique du socle tout en traçant une trajectoire V2 claire vers une exploitation industrielle haute disponibilité multi-AZ.

---

## Annexes — Cartographie des Livrables Vérifiés

| Livrable | Emplacement dans le Dépôt | Rôle & Preuve Associée |
|---|---|---|
| **Rapport Final (`MD`, `DOCX`, `PDF`)** | `docs/RAPPORT_FINAL_CLOUD_COMPUTING.{md,docx,pdf}` | Mémoire technique v3.0 complet (utilité & justifications à tous les niveaux) |
| **Présentation Soutenance (16 Slides)** | `docs/CLIA_Presentation_Cloud_Computing_16_Slides.pptx` | Support Cloud Computing (2 tests LIVE + 5 tests capturés + limites V2) |
| **Portail Multi-Locataires (`/demo`)** | `docs/demo-portal.html` & `services/api-gateway/local_server.py` | Login Zero-Trust, 30+5 users, SSE temps réel, Coffre PDF Option 1, FinOps ML |
| **Studio 3D Cloud (`/3d-cloud`) & IA (`/3d`)** | `docs/cloud-3d-e2e.html` & `docs/workflow-3d-e2e.html` | Vitrines 3D interactives autonomes (`8/8 PASS` vérifiées en local & Codespaces) |
| **Socle IaC, PaC, Helm & Données** | `infra/k3d/`, `infra/opentofu/`, `infra/kyverno/`, `infra/helm/`, `infra/data/` | Cluster 3 nœuds, module tenant, 3 policies Enforce, 6 charts, RLS SQL, DLQ, ILM/R2 |
| **Pipelines IA & Observabilité** | `services/dl-multimodal/`, `services/finops-ml/`, `observability/` | ONNX INT8, DLP 09-08, Autoencoder, Forecast J+30, S3 RFM, Grafana, `/drift` |
| **Tests Automatisés & Chaos (`41/41`)** | `tests/` & `.github/workflows/ci.yml` | Validation TDD/E2E, Chaos 4/4, `Trivy SHA` `0 CVE` et Codespaces 1-clic |
