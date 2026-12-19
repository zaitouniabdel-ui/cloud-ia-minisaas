# Trame de Soutenance Live Chronométrée (20 Minutes — 4 Étudiants) (`CLIA-31` / `CLIA-32`)

Guide opérationnel complet pour réussir la soutenance devant le jury en **20 minutes précises** (12 minutes de présentation structurée + 6 minutes de démonstration live reproductible + 2 minutes de conclusion & ouverture), suivi de la **banque des 10 questions pièges du jury**.

---

## 1. Prérequis Avant l'Entrée en Salle (Check-list J-0, H-15 min)

- [ ] Terminal PowerShell / VS Code ouvert dans `E:\S3\Cloud Computing\Mini projet` (branche `main` à jour, `git status` propre).
- [ ] Onglets navigateur pré-ouverts et connectés :
  1. **Jira Scrum Board `CLIA` :** https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1
  2. **Ticket Jira traçabilité DevOps (`CLIA-9` ou `CLIA-22`) :** https://abdelilah-zaitouni.atlassian.net/browse/CLIA-9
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
| **00:00 – 02:30** | `2m 30` | **M1** *(Cloud / SM)* | **Slides 1–2 :** Contexte, Problématique & Positionnement | Pourquoi dépasser le *Lift-and-Shift* : transformer une migration collaborative en Mini-SaaS Cloud-Native augmenté par une **IA Bi-Modale (Deep Learning + Machine Learning FinOps)** à **0.00 €**. |
| **02:30 – 05:30** | `3m 00` | **M1** *(Cloud / SM)* | **Slides 3–4 :** Architecture Cloud-Native, OpenTofu, Kyverno & Agile Jira | Modèle hybride *Bridge-Silo*, isolation 4 couches, budget **Helm `<= 3.5 Go` / `12 Go RAM`**, gouvernance Scrum `3 semaines / 90 SP` et CI/CD DevSecOps (`Trivy v0.36.0` SHA immuable, `0` CVE Alpine). |
| **05:30 – 08:00** | `2m 30` | **M2** *(SecOps / S3)* | **Slides 5–6 :** Zero-Trust, Stockage S3 Sécurisé, RLS & Bus Asynchrone | Keycloak OIDC (claims `tenant_id`/`cost_center`), PostgreSQL 16 `FORCE RLS`, MinIO S3 (Hot/Warm/Cold/Quarantine + Cloudflare R2 0 \$ egress) et RabbitMQ + quorum `clia.dlq`. |
| **08:00 – 10:30** | `2m 30` | **M3** *(Deep Learning)* | **Slides 7–8 :** Pipeline DL Multimodal, DLP 09-08, ONNX INT8 & HITL DL | Classification multimodale (texte/OCR/OpenCLIP), DLP **RGPD / Loi 09-08** (CIN, IBAN `MA` 28 car., Luhn, quarantaine S3), quantification INT8 (**`-74.74 %`** poids, fidélité `0.99988`) et routage d'incertitude HITL DL ($p_{\max} < 0.80$). |
| **10:30 – 12:30** | `2m 00` | **M4** *(ML / FinOps)* | **Slides 9–10 :** FinOps FOCUS Prédictif, *Noisy Neighbor*, Tiering S3 & Drift | Benchmark 3 modèles (**`autoencoder_onnx` promu : `F1 = 0.8732`, `PR-AUC = 1.0`**), prévision J+30 (**MAPE `4.46 %`**) + application live *Right-Sizing* OpenTofu, Tiering S3 RFM (**`-26.07 %`** global, `-32.67 %` sur **Restaurant B**, `ROC-AUC = 0.8764`), 3 dashboards Grafana & Drift KS/PSI. |
| **12:30 – 18:30** | `6m 00` | **Équipe (M1→M4)** | **Slide 11 :** **Démonstration Live Chronométrée** *(Script Section 3)* | Exécution en direct : (1) Collaboration temps réel 2 onglets SSE & RBAC intra-équipe, (2) Isolation Zero-Trust `401/403` & DL/DLP 09-08/HITL, (3) Application live *Right-Sizing* OpenTofu & Tiering S3 ILM + *Noisy Neighbor* / Drift, (4) Onboarding live 4e client & Studio 3D IA Bi-Modale **`8/8 PASS`** (`DL 4/4` + `ML 4/4`). |
| **18:30 – 20:00** | `1m 30` | **M2 + M1** | **Slide 12 :** Audit IGOV, Bilan 0 € & Perspectives V2 | Récapitulatif KPI dépassés, portabilité immédiate vers Oracle Cloud Always Free / Cloudflare R2, ouverture aux questions du jury. |

---

## 3. Script Exact de la Démonstration Live (7 Minutes Sans Temps Mort — Multi-Entreprises)

Démarrer le serveur local autonome (`100 %` hors-ligne) :

```powershell
python services/api-gateway/local_server.py --host 127.0.0.1 --port 8000
```

Ouvrir **`http://127.0.0.1:8000/demo`** dans le navigateur :

### Minute 12:30 – 13:30 : Multi-Locataires, Collaboration Temps Réel (SSE) & Zero-Trust (M1 + M2 — Portail `/demo`)
1. Basculer entre les 3 sociétés clientes pré-provisionnées (**Société E&E**, **Opérateur Télécom A**, **Restaurant B**) : chaque clic renouvelle le JWT signé et affiche uniquement le coffre comptable isolé de la société.
2. Ouvrir **2 onglets côte à côte** sur **Société E&E** (`?tenant=societe-ee&user=ee_comptable` pour **Sanae Benali — Comptable** et `?tenant=societe-ee&user=ee_daf` pour **Karim Tazi — DAF**) : poster un commentaire depuis Sanae → il apparaît **instantanément sans rechargement** via SSE dans l'onglet de Karim, tandis que **Restaurant B** reçoit `0` notification.
3. Montrer la séparation RBAC : Sanae (`tenant_user`) est bloquée (`403`) sur **« ✓ Valider compta »**, alors que Karim (`finops_admin, compliance_officer`) valide l'écriture (`VALIDEE_COMPTA`).
4. Cliquer sur **« Preuve Isolation Zero-Trust (401 & 403) »** : prouve en direct le rejet `HTTP 401` sans JWT et le blocage `HTTP 403 FORBIDDEN` sur toute tentative cross-tenant.

### Minute 13:30 – 15:30 : Deep Learning Multimodal, DLP 09-08, HITL DL & ONNX INT8 (M3 — Onglet 1)
1. Sur **Société E&E**, cliquer **« Facture propre (STORE_CLASSIFIED) »** → montrer l'extraction structurée (`FAC-2026-2055`, `ICE`, `86 400 MAD TTC`, `TVA 20 %`) et le stockage tagué `tenant-societe-ee-hot`.
2. Basculer sur **Opérateur Télécom A**, cliquer **« Scan PII CIN + IBAN MA (QUARANTINE C3) »** → confinement atomique vers `tenant-telecom-a-quarantine` + affichage du texte anonymisé `redact_pii()`.
3. Basculer sur **Restaurant B**, cliquer **« Pièce ambiguë (HITL_REVIEW) »** → émission du CloudEvent `clia.dl.hitl.review.v1`, puis cliquer **« ✓ Approuver »** pour arbitrer le ticket en direct.
4. Pointer la carte **Benchmark ONNX INT8** (`-74,74 %` empreinte poids, fidélité cosinus `0.99988`).

### Minute 15:30 – 17:30 : Gouvernance FinOps Prédictive & Contrôle Automatique ML (M4 — Onglet 2)
1. Montrer le graphique **Prévision Coûts J+30 (IC 90 %)**, l'erreur `MAPE` (`4.46 %`) et la **Vue FinOps Consolidée** comparant **Société E&E**, **Télécom A** et **Restaurant B**.
2. Sur **Société E&E** ou **Restaurant B** (en tant que DAF `finops_admin`), cliquer **« ⚡ Appliquer Right-Sizing OpenTofu »** puis **« ❄️ Appliquer Tiering S3 ILM »** : les quotas live, le bloc HCL OpenTofu (Onglet 3), le coût prédit J+30 et le tier S3 (`tenant-<id>-cold`) se mettent à jour en direct avec notification SSE temps réel.
3. Cliquer **« Simuler Pic Facturation (Noisy Neighbor) »** sur **Télécom A** → détection par `autoencoder_onnx` (`PR-AUC = 1.0`), CloudEvent `clia.finops.anomaly.v1` valide et statut `ISOLATED_STABLE` des sociétés voisines.
4. Cliquer **« Injecter Dérive (+90 %) »** → passage en **`DRIFT DETECTED`** (KS + PSI) en direct.

### Minute 17:30 – 19:30 : Onboarding Live 4e Client & Studio 3D IA Bi-Modale (`8/8 PASS`) (M1 + Équipe)
1. Cliquer **« ＋ Onboarder un nouveau client »** → provisionner **`Cabinet Audit C` (`cabinet-audit-c`, `cc-audit-01`)** en 1 clic : montrer son coffre comptable vierge (`0` fuite), son diff OpenTofu et son blocage `403` vers E&E.
2. Cliquer sur **« Studio 3D End-to-End (`/3d`) »**, montrer les caméras **`Focus DL`** / **`Focus ML`** puis cliquer **« ⚡ Lancer TOUS les Tests Live (8/8) »** → validation visuelle **`8 / 8 PASS`** (`DL 4/4` + `ML 4/4`) avec check-list « Attendu vs Observé » et les 4 scénarios Chaos S1–S4.

### Plan B Anti-Effet-Démo (En Cas de Coupure Wi-Fi en Salle)
- Toute la démo terminal (`unittest`, `run_all_scenarios.py`, benchmarks ML/DL/ONNX, `local_server.py` + Studio 3D `/3d`, rapport HTML Drift) fonctionne **100 % hors-ligne** en moins de 10 secondes.
- Conserver dans le dossier de soutenance les captures d'écran déjà vérifiées de **Jira `CLIA`** et **GitHub Actions CI vert**.

---

## 4. Banque de 10 Questions Difficiles du Jury et Réponses d'Expert

| # | Question Probable du Jury | Réponse Concise et Chiffrée (Intervenant Cible) |
|---|---|---|
| **1** | *Pourquoi utiliser `k3d` local plutôt qu'AWS EKS ou Azure AKS ? Est-ce vraiment du Cloud Computing ?* | **(M1)** Un control plane EKS coûte ~73 \$/mois. `k3d` exécute un vrai Kubernetes certifié CNCF (`k3s`) avec `NetworkPolicy`, `ResourceQuota`, `Kyverno` et `Helm`. L'abstraction OpenTofu/Helm + API standards (S3, OIDC, AMQP, Prometheus) rend la bascule vers **Oracle Cloud Always Free** ou **Cloudflare R2** transparente sans toucher au code applicatif. |
| **2** | *Comment garantissez-vous mathématiquement qu'un utilisateur de `restaurant-b` ne puisse jamais accéder aux données ou prévisions de `societe-ee` ?* | **(M2/M3)** Par défense en profondeur sur 4 couches : (1) `NetworkPolicy` Default-Deny inter-namespaces ; (2) `tenant_id` extrait uniquement de la signature JWT Keycloak (`auth.py`), jamais du corps HTTP (rejet `403` sur API, commentaires, validations et flux SSE) ; (3) buckets MinIO cloisonnés par société ; (4) `PostgreSQL 16 FORCE ROW LEVEL SECURITY`. |
| **3** | *Pourquoi avoir choisi l'Autoencoder plutôt qu'Isolation Forest pour l'anti-Noisy Neighbor ?* | **(M4)** Nous avons benchmarké les 3 modèles sur les mêmes `1 296` fenêtres chronologiques de test (3 entreprises). Isolation Forest atteint `F1 = 0.6545`, LOF atteint `F1 = 0.7778`, et l'Autoencoder ONNX atteint **`F1 = 0.8732`** (`PR-AUC = 1.0`) en moins d'une milliseconde. |
| **4** | *Comment justifiez-vous un modèle FinOps si l'infrastructure locale coûte 0 € ?* | **(M4)** Nous appliquons la méthodologie **FinOps FOCUS** via **OpenCost** et **Prometheus** en valorisant chaque vCPU-h (`0.0316 \$`), GiB-h (`0.0042 \$`) et Go-mois S3 (`0.023 / 0.0125 / 0.004 \$`). Cela permet de mesurer le gaspillage *Idle*, la prévision J+30 (`MAPE 4.46 %`) et le gain ILM (`-26.07 %` global, `-32.67 %` sur Restaurant B) et d'appliquer en direct les quotas OpenTofu avant toute dépense réelle en production. |
| **5** | *Comment gérez-vous les cas incertains dans la classification Deep Learning sans introduire de faux négatifs critiques ?* | **(M3)** En combinant deux garde-fous complémentaires : (1) détection déterministe prioritaire des PII critiques (`CIN`, `IBAN MA`, carte Luhn) déclenchant immédiatement la quarantaine `C3` ; (2) calcul de la confiance maximale $p_{\max}$ et de l'entropie normalisée de Shannon $H_{\text{norm}}$ — tout document vérifiant $p_{\max} < 0.80$ ou $H_{\text{norm}} > 0.45$ est routé en CloudEvent vers `dl.hitl.review` pour arbitrage humain. |
| **6** | *Pourquoi quantifier le modèle DL en INT8 si la précision baisse ?* | **(M3)** Notre benchmark symétrique par canal (`onnx_int8_hitl.py`) prouve une réduction mémoire des poids de **`-74.74 %`** pour une fidélité cosinus de **`0.99988`** (`< 0.012 %` d'écart). En cas d'incertitude ($p_{\max} < 0.80$), le routage HITL DL protège contre les erreurs résiduelles. |
| **7** | *En quoi votre architecture respecte-t-elle spécifiquement la Loi marocaine n° 09-08 ?* | **(M2/M3)** Détection native de la **CIN marocaine** et de l'**IBAN `MA` (28 caractères)** / RIB 24 chiffres, quarantaine automatique des fichiers `C3`, anonymisation `redact_pii()`, inférence Deep Learning 100 % locale souveraine (`ONNX INT8`), et journalisation sous PostgreSQL 16 `FORCE RLS`. |
| **8** | *Que se passe-t-il si le worker Deep Learning tombe pendant un pic d'uploads ?* | **(M2)** Les notifications MinIO sont publiées en mode persistant (`delivery_mode=2`) sur RabbitMQ (`clia.events`). Après 3 échecs, les messages basculent vers la **Dead-Letter Queue quorum `clia.dlq`** puis sont rejoués automatiquement au retour du pod (**Chaos S3 : `0.0 %` perte**). |
| **9** | *Comment détectez-vous la dégradation dans le temps de vos modèles ML FinOps ?* | **(M4)** Par surveillance statistique continue du **Data Drift** ([drift_report.py](../observability/evidently/drift_report.py)) combinant le test de **Kolmogorov-Smirnov (KS)** et le **Population Stability Index (PSI)** entre fenêtre de référence et fenêtre courante, avec génération de rapport HTML et seuil d'alerte automatique. |
| **10** | *Pourquoi avez-vous épinglé Trivy par commit SHA plutôt que par tag `v0.36.0` ?* | **(M1)** Suite à l'incident supply chain de mars 2026 sur `aquasecurity/trivy-action` (où d'anciens tags mutables ont été détournés), l'épinglage par **SHA immuable (`a9c7b0f0...`)** garantit cryptographiquement l'intégrité du code exécuté dans notre CI/CD. |
