# Trame de Soutenance Live Chronométrée (20 Minutes — 4 Étudiants) (`CLIA-31` / `CLIA-32`)

Guide opérationnel complet pour réussir la soutenance devant le jury en **20 minutes précises** (12 minutes de présentation structurée + 6 minutes de démonstration live reproductible + 2 minutes de conclusion & ouverture), suivi de la **banque des 10 questions pièges du jury**.

---

## 1. Prérequis Avant l'Entrée en Salle (Check-list J-0, H-15 min)

- [ ] Terminal PowerShell / VS Code ouvert dans `E:\S3\Cloud Computing\Mini projet` (branche `main` à jour, `git status` propre).
- [ ] Onglets navigateur pré-ouverts et connectés :
  1. **Jira Scrum Board `CLIA` :** https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1
  2. **Ticket Jira traçabilité DevOps (`CLIA-9` ou `CLIA-26`) :** https://abdelilah-zaitouni.atlassian.net/browse/CLIA-26
  3. **Dépôt GitHub & Runs CI verts :** https://github.com/zaitouniabdel-ui/cloud-ia-minisaas/actions
  4. **Rapport HTML Data Drift local :** [evidently_drift_report.html](../data/generated/evidently_drift_report.html)
- [ ] Vérification éclair hors-ligne (`10 s`) avant le passage :

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python tests/chaos/run_all_scenarios.py --output-json data/generated/chaos_audit_report.json
```

---

## 2. Conducteur Chronométré (20 Minutes — Répartition Équilibrée M1 à M4)

| Créneau | Durée | Intervenant | Séquence & Slides | Messages Clés & Preuves à Montrer |
|---|---:|---|---|---|
| **00:00 – 02:30** | `2m 30` | **M1** *(Cloud / SM)* | **Slides 1–2 :** Contexte, Problématique & Positionnement | Pourquoi dépasser le *Lift-and-Shift* : transformer une migration collaborative en Mini-SaaS Cloud-Native augmenté par **DL + ML + IA Agentique** à **0.00 €**. |
| **02:30 – 05:30** | `3m 00` | **M1** *(Cloud / SM)* | **Slides 3–4 :** Architecture Cloud-Native, OpenTofu, Kyverno & Agile Jira | Modèle hybride *Bridge-Silo*, isolation 5 couches, budget **Helm `4.5 Go` / `12 Go RAM`**, gouvernance Scrum `3 semaines / 106 SP` et CI/CD DevSecOps (`Trivy v0.36.0` SHA immuable, `0` CVE Alpine). |
| **05:30 – 08:00** | `2m 30` | **M2** *(SecOps / S3)* | **Slides 5–6 :** Zero-Trust, Stockage S3 Sécurisé, RLS & Bus Asynchrone | Keycloak OIDC (claims `tenant_id`/`cost_center`), PostgreSQL 16 `FORCE RLS`, MinIO S3 (Hot/Warm/Cold/Quarantine + Cloudflare R2 0 \$ egress) et RabbitMQ + quorum `clia.dlq`. |
| **08:00 – 10:30** | `2m 30` | **M3** *(DL / Agentic)* | **Slides 7–8 :** Pipeline DL Multimodal, ONNX INT8, RAG Hybride & Agents MCP | DLP **RGPD / Loi 09-08** (CIN, IBAN `MA` 28 car., Luhn), quantification INT8 (**`-74.74 %`** poids, **`2.04x`** P95 CPU, fidélité `0.99988`), RAG Dense+BM25+RRF (`0` fuite cross-tenant), **OWASP LLM01/06** et porte HITL. |
| **10:30 – 12:30** | `2m 00` | **M4** *(ML / FinOps)* | **Slides 9–10 :** FinOps FOCUS Prédictif, *Noisy Neighbor*, Tiering S3 & Drift | Benchmark 3 modèles (**`autoencoder_onnx` promu : `F1 = 0.9231`, `PR-AUC = 1.0`**), prévision J+30 (**MAPE `3.72 %`**), Tiering S3 RFM (**`-32.63 %`** d'économie, `ROC-AUC = 0.905`), 3 dashboards Grafana & Drift KS/PSI. |
| **12:30 – 18:30** | `6m 00` | **Équipe (M1→M4)** | **Slide 11 :** **Démonstration Live Chronométrée** *(Script Section 3)* | Exécution en direct : (1) Jira ↔ GitHub CI verts, (2) Suite `26/26` tests & Benchmarks ML/DL, (3) **5/5 scénarios Chaos Engineering**, (4) Rapport Data Drift HTML. |
| **18:30 – 20:00** | `1m 30` | **M2 + M1** | **Slide 12 :** Audit IGOV, Bilan 0 € & Perspectives V2 | Récapitulatif KPI dépassés, portabilité immédiate vers Oracle Cloud Always Free / Cloudflare R2 / Qdrant Cloud, ouverture aux questions du jury. |

---

## 3. Script Exact de la Démonstration Live (6 Minutes Sans Temps Mort)

### Minute 12:30 – 14:00 : Traçabilité Agile & DevSecOps (M1 — Navigateur)
1. Afficher le **Board Jira `CLIA`** (`Active sprints` + `Backlog` : 3 Sprints, Story Points, Priorités, Labels propres).
2. Ouvrir **`CLIA-9`** ou **`CLIA-26`** → cliquer sur **Development → View development activity** pour prouver la remontée automatique **GitHub for Atlassian** (PR `#1 MERGED`, branches, commits, builds).
3. Basculer sur **GitHub Actions** (`Run #7` vert) : pointer **`trivy-iac-security`** (`v0.36.0` SHA immuable) et **`docker-build-and-scan`** (`0` CVE `CRITICAL`/`HIGH` sur image Alpine non-root).

### Minute 14:00 – 16:00 : Preuve des 5 Scénarios Chaos Engineering (M2 + M3 — Terminal)
Lancer la commande unique reproductible :

```powershell
python tests/chaos/run_all_scenarios.py --output-json data/generated/chaos_audit_report.json
```

Commenter les 5 lignes `[PASS]` qui s'affichent en direct (~5 secondes) :
- **M1 :** `S1_ONBOARDING_ZERO_TRUST` (`NetworkPolicy` + `3` ClusterPolicies Kyverno `Enforce`).
- **M2 :** `S2_DL_MULTIMODAL_DLP_HITL` (quarantaine PII `CIN_MAROC` + `RIB_IBAN` → `tenant-finance-quarantine`) et `S4_CHAOS_WORKER_OUTAGE_DLQ` (`0.0 %` perte sur coupure worker).
- **M3 :** `S3_RAG_ISOLATION_OWASP_LLM01` (`finance` cite `[bilan_q4.pdf#p.4]`, `tech` reçoit `0` document, Prompt Injection bloquée).
- **M4 :** `S5_NOISY_NEIGHBOR_FINOPS_CLOSED_LOOP` (`autoencoder_onnx` → `finops-agent` → auto-approbation non-admin bloquée → validation `finops_admin` → ticket Jira + diff OpenTofu).

### Minute 16:00 – 18:30 : Preuves ML FinOps, ONNX INT8 & Data Drift (M4 + M3 — Terminal + Navigateur)
Exécuter la vérification rapide des benchmarks et afficher le rapport HTML :

```powershell
python services/finops-ml/noisy_neighbor_benchmark.py
python services/finops-ml/forecast_and_rightsizing.py
python services/finops-ml/s3_tiering_ml.py
python services/dl-rag/onnx_int8_hitl.py
python observability/evidently/drift_report.py
```

Ouvrir [evidently_drift_report.html](../data/generated/evidently_drift_report.html) dans le navigateur pour montrer les valeurs KS / PSI par feature et le tableau des 3 dashboards Grafana JSON dans `observability/grafana/dashboards/`.

### Plan B Anti-Effet-Démo (En Cas de Coupure Wi-Fi en Salle)
- Toute la démo terminal (`unittest`, `run_all_scenarios.py`, benchmarks ML/DL/ONNX, rapport HTML Drift) fonctionne **100 % hors-ligne** en moins de 10 secondes.
- Conserver dans le dossier de soutenance les captures d'écran déjà vérifiées de **Jira `CLIA`**, **GitHub Actions CI vert** et **`Development CLIA-9`**.

---

## 4. Banque de 10 Questions Difficiles du Jury et Réponses d'Expert

| # | Question Probable du Jury | Réponse Concise et Chiffrée (Intervenant Cible) |
|---|---|---|
| **1** | *Pourquoi utiliser `k3d` local plutôt qu'AWS EKS ou Azure AKS ? Est-ce vraiment du Cloud Computing ?* | **(M1)** Un control plane EKS coûte ~73 \$/mois. `k3d` exécute un vrai Kubernetes certifié CNCF (`k3s`) avec `NetworkPolicy`, `ResourceQuota`, `Kyverno` et `Helm`. L'abstraction OpenTofu/Helm + API standards (S3, OIDC, AMQP, Prometheus) rend la bascule vers **Oracle Cloud Always Free** ou **Cloudflare R2** transparente sans toucher au code applicatif. |
| **2** | *Comment garantissez-vous mathématiquement qu'un utilisateur de `tenant-tech` ne puisse jamais récupérer un document de `tenant-finance` en RAG ?* | **(M3)** Par défense en profondeur : (1) `tenant_id` provient uniquement de la signature JWT Keycloak (`auth.py`), jamais du corps HTTP ; (2) Qdrant partitionne les segments HNSW par `tenant_id` (`m=0, is_tenant=True`) et filtre obligatoirement `tenant_id == jwt.tenant_id AND quarantined == False` avant tout calcul RRF ; (3) prouvé par le scénario **Chaos S3** (`cross_tenant_leakage_count = 0`). |
| **3** | *Pourquoi avoir choisi l'Autoencoder plutôt qu'Isolation Forest pour l'anti-Noisy Neighbor ?* | **(M4)** Nous n'avons pas deviné : nous avons benchmarké les 3 modèles sur les mêmes `1 008` heures chronologiques. Isolation Forest atteint `F1 = 0.50` (`38.4 ms`), LOF atteint `F1 = 0.7385` (`16.1 ms`), et l'Autoencoder atteint **`F1 = 0.9231`** (`PR-AUC = 1.0`, `FPR = 0.41 %`) en **`0.246 ms`**. |
| **4** | *Comment justifiez-vous un modèle FinOps si l'infrastructure locale coûte 0 € ?* | **(M4)** Nous appliquons la méthodologie **FinOps FOCUS** via **OpenCost** et **Prometheus** en valorisant chaque vCPU-h (`0.0316 \$`), GiB-h (`0.0042 \$`) et Go-mois S3 (`0.023 / 0.0125 / 0.004 \$`). Cela permet de mesurer le gaspillage *Idle* (`8.15 \$/mois/tenant`), la prévision J+30 (`MAPE 3.72 %`) et le gain ILM (`-32.63 %`) avant toute dépense réelle en production. |
| **5** | *Qu'est-ce qui empêche l'Agent FinOps autonome de casser le cluster ou de s'auto-approuver via une injection de prompt ?* | **(M3/M4)** Trois garde-fous codés en dur : (1) `PromptShield` (**OWASP LLM01**) bloque les instructions adverses ; (2) `ZeroTrustMCPRegistry` (**OWASP LLM06**) cloisonne les outils par agent et rejette toute usurpation de `tenant_id` ; (3) toute mutation (`MUTATION_HITL`) reste bloquée en `PENDING_APPROVAL` jusqu'à signature d'un rôle `finops_admin` du même locataire. |
| **6** | *Pourquoi quantifier le modèle DL en INT8 si la précision baisse ?* | **(M3)** Notre benchmark symétrique par canal (`onnx_int8_hitl.py`) prouve une réduction mémoire des poids de **`-74.74 %`** et un gain **`2.04x`** sur la latence CPU P95 pour une fidélité cosinus de **`0.99988`** (`< 0.012 %` d'écart). En cas d'incertitude ($p_{\max} < 0.80$), le routage HITL protège contre les erreurs résiduelles. |
| **7** | *En quoi votre architecture respecte-t-elle spécifiquement la Loi marocaine n° 09-08 ?* | **(M2/M3)** Détection native de la **CIN marocaine** et de l'**IBAN `MA` (28 caractères)** / RIB 24 chiffres, quarantaine automatique des fichiers `C3`, anonymisation `redact_pii()`, inférence LLM locale souveraine (**Ollama**), et journalisation sous PostgreSQL 16 `FORCE RLS`. |
| **8** | *Que se passe-t-il si le worker Deep Learning tombe pendant un pic d'uploads ?* | **(M2)** Les notifications MinIO sont publiées en mode persistant (`delivery_mode=2`) sur RabbitMQ (`clia.events`). Après 3 échecs, les messages basculent vers la **Dead-Letter Queue quorum `clia.dlq`** puis sont rejoués automatiquement au retour du pod (**Chaos S4 : `0.0 %` perte**). |
| **9** | *Comment gérez-vous la limite gratuite de 150 automation steps/mois dans Jira Cloud Free ?* | **(M1/M4)** Seulement 2 règles d'automatisation ciblées dans Jira + un **cooldown de 24 h par locataire** dans `jira_bridge.py` empêchant l'Agent FinOps de créer des tickets en boucle lors d'une alerte persistante. |
| **10** | *Pourquoi avez-vous épinglé Trivy par commit SHA plutôt que par tag `v0.36.0` ?* | **(M1)** Suite à l'incident supply chain de mars 2026 sur `aquasecurity/trivy-action` (où d'anciens tags mutables ont été détournés), l'épinglage par **SHA immuable (`a9c7b0f0...`)** garantit cryptographiquement l'intégrité du code exécuté dans notre CI/CD. |
