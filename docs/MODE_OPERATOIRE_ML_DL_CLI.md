# Mode Opératoire GUI & CLI — Machine Learning FinOps & Deep Learning (`CLIA`)

Guide d'exécution en temps réel par **Interface Graphique Web (GUI)** et par **Ligne de Commande (CLI)** permettant aux quatre étudiants d'exécuter, chacun depuis son propre ordinateur (Windows PowerShell, Linux/macOS ou GitHub Codespaces), tous les tests et benchmarks **Deep Learning (DL)** et **Machine Learning (ML FinOps)** pour mettre en valeur le projet devant le jury.

---

## 1. Répartition des 4 Postes Étudiants (GUI + CLI)

Chaque étudiant peut exécuter ce guide en autonomie totale sur son propre ordinateur (`100 %` hors-ligne sur `http://127.0.0.1:8000`) ou se connecter sur le réseau local (`LAN`) à la passerelle démarrée par `M1` (`http://<IP_M1>:8000`).

| Poste | Intervenant | Interfaces Graphiques (GUI) Présentées | Tests Ligne de Commande (CLI) Exécutés |
|---|---|---|---|
| **Poste M3** | *Deep Learning & Conformité* | **`/demo` Onglet 1** (ingestion 1-clic, quarantaine C3, arbitrage HITL DL, carte ONNX INT8) + **`/3d`** (`🔬 Focus DL` → **`▶ Suite DL (4/4)`**) | Script multimodal `dlp_multimodal.py`, benchmark `onnx_int8_hitl.py` (`-74.74 %`), tests unitaires DL, requêtes HTTP `ingest`/`hitl/resolve` |
| **Poste M4** | *Machine Learning & FinOps* | **`/demo` Onglet 2** (courbe J+30 IC 90 %, Right-Sizing, Tiering S3, simulation *Noisy Neighbor*, Drift `+90 %`) + **`/drift`** + **`/3d`** (`📈 Focus ML` → **`▶ Suite ML (4/4)`**) | Générateur 60 j (`4 320` pts), benchmark 3 modèles *Noisy Neighbor*, prévision J+30, Tiering S3 RFM, Data Drift KS/PSI, appels HTTP FinOps |
| **Postes M1 & M2** | *Cloud & Zero-Trust* | **`/demo` Onglet 3**, modale Onboarding, **`/3d` (`8/8 PASS`)**, Grafana & GitHub Actions (voir [MODE_OPERATOIRE_CLOUD_COMPUTING_CLI.md](./MODE_OPERATOIRE_CLOUD_COMPUTING_CLI.md)) | `k3d`, OpenTofu, Kyverno, `FORCE RLS`, Chaos `4/4`, collaboration SSE multi-PC |

---

## 2. Prérequis & Démarrage Rapide sur Chaque Ordinateur (2 Minutes)

### Option A — Poste Local Windows / Linux / macOS *(Aucun GPU ni Docker requis)*

#### Windows (PowerShell)

```powershell
git clone https://github.com/zaitouniabdel-ui/cloud-ia-minisaas.git
cd cloud-ia-minisaas
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install numpy scipy pandas scikit-learn pyyaml jsonschema
```

#### Linux / macOS (Bash / Zsh)

```bash
git clone https://github.com/zaitouniabdel-ui/cloud-ia-minisaas.git
cd cloud-ia-minisaas
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install numpy scipy pandas scikit-learn pyyaml jsonschema
```

### Option B — Zéro Installation via GitHub Codespaces

1. Connectez-vous à GitHub et ouvrez https://github.com/zaitouniabdel-ui/cloud-ia-minisaas.
2. Cliquez sur **`<> Code`** → onglet **`Codespaces`** → **`Create codespace on main`**.
3. Attendez la fin de [`.devcontainer/post-create.sh`](../.devcontainer/post-create.sh) : Python et toutes les librairies ML/DL sont prêts.

### Démarrer le Serveur Web & API (Indispensable pour la GUI et les Appels HTTP CLI)

- **Sur votre propre poste (autonome hors-ligne) :** ouvrez un terminal dédié et lancez :

```powershell
python services/api-gateway/local_server.py --host 127.0.0.1 --port 8000
```

  Vos interfaces graphiques sont immédiatement accessibles :
  - **Portail Métier Collaboratif :** `http://127.0.0.1:8000/demo`
  - **Studio 3D IA Bi-Modale (`8/8`) :** `http://127.0.0.1:8000/3d`
  - **Rapport HTML Data Drift :** `http://127.0.0.1:8000/drift`

- **En mode multi-PC synchronisé (Wi-Fi / LAN salle) :** seul `M1` lance `local_server.py --host 0.0.0.0 --port 8000` ; les autres étudiants remplacent simplement `127.0.0.1` par `<IP_LOCALE_M1>` dans leur navigateur et dans `$BASE_URL`.

---

## 3. Poste M3 — Deep Learning Multimodal, DLP RGPD/09-08, ONNX INT8 & HITL DL

### Partie A — Démonstration via l'Interface Graphique (GUI Web)

#### 1. Portail Collaboratif (`/demo` — Onglet `1. Facturation, Comptabilité & Deep Learning (DLP / ONNX / HITL)`)

1. Ouvrez **`http://127.0.0.1:8000/demo`** et vérifiez en haut le badge **`API LIVE :8000`** et **`SSE Temps Réel : connecté`**.
2. **Test DL-1 — Facture B2B propre (`Société E&E`) :**
   - Sélectionnez **`Société E&E (cc-ee-01)`** dans la barre des entreprises, puis **`🛡️ Karim Tazi (DAF & Conformité)`**.
   - Dans *Ingestion & Classification DL Multimodale (Pièces Comptables)*, cliquez **`⚡ Facture propre (STORE_CLASSIFIED)`**.
   - **À montrer au jury :** badge **`STORE_CLASSIFIED`**, domaine **`Facturation`** (`C1`), extraction automatique (`86 400 MAD`, `ICE`, `TVA 20 %`) et stockage dans `tenant-societe-ee-hot`.
3. **Test DL-2 — Scanner DLP RGPD / Loi marocaine n° 09-08 (`Opérateur Télécom A`) :**
   - Basculez sur **`Opérateur Télécom A (cc-tel-01)`**.
   - Cliquez **`🛡️ Scan PII CIN + IBAN MA (QUARANTINE C3)`**.
   - **À montrer au jury :** confinement atomique dans `tenant-telecom-a-quarantine`, badge rouge **`QUARANTINE (C3)`**, types détectés (`CIN_MAROC`, `RIB_IBAN`, `PHONE_MA`) et aperçu anonymisé `[REDACTED_*]`.
4. **Test DL-3 — Routage d'incertitude HITL DL & arbitrage humain (`Restaurant B`) :**
   - Basculez sur **`Restaurant B (cc-resto-01)`**.
   - Cliquez **`❓ Pièce ambiguë (HITL_REVIEW)`** : observez la confiance `< 0.80` et le CloudEvent `clia.dl.hitl.review.v1` dans le panneau JSON.
   - Dans le tableau *Coffre Comptable Collaboratif Isolé*, cliquez **`✓ Approuver HITL`** sur la pièce créée : elle passe immédiatement en **`STORE_CLASSIFIED`** et **`VALIDEE_COMPTA ✓`**.
5. **Test DL-4 — Sobriété CPU ONNX INT8 :**
   - Pointez la carte **`Benchmark Deep Learning FP32 vs ONNX INT8 (CPU)`** : réduction poids **`-74,74 %`** (`1 552 Ko → 392,02 Ko`) et fidélité cosinus **`0.99988`**.

#### 2. Studio 3D IA Bi-Modale (`/3d` — Mise en Valeur Visuelle du Pilier Deep Learning)

1. Cliquez sur **`🌐 Studio 3D End-to-End (/3d)`** dans la barre supérieure.
2. Cliquez sur le filtre **`Deep Learning (4)`** (la caméra bascule automatiquement en **`🔬 Focus DL`** sur `DL ONNX + DLP`, `File HITL DL` et `MinIO`).
3. Cliquez sur **`▶ Suite DL (4/4)`** :
   - **À montrer au jury :** exécution réelle des 4 tests `DL-1` à `DL-4` avec flux 3D animés, passage du badge en **`DL : 4/4`** et check-list verte **`Vérification Attendu vs Observé`** dans l'inspecteur droit.

---

### Partie B — Exécution & Preuves en Ligne de Commande (CLI)

#### Commande CLI DL-1 — Test Direct Multimodal & DLP 09-08 (3 Sociétés)

```powershell
python -c "import json, sys; sys.path.insert(0, 'services/dl-multimodal'); import dlp_multimodal as dlp; r1=dlp.classify_multimodal_document('societe-ee','FAC-2026-3099.pdf','application/pdf','Facture fournisseur FAC-2026-3099 ICE 001528941000042 Montant HT 50000 MAD TVA 20% Total TTC 60000 MAD.'); r2=dlp.classify_multimodal_document('telecom-a','contrat_5g_pii.png','image/png','','Contrat client CIN BK123456 IBAN MA64011519000001205000534921 Tel +212612345678'); r3=dlp.classify_multimodal_document('restaurant-b','ticket_flou.png','image/png','','Scan caisse soir montant 420 MAD'); print(json.dumps({'E_E_propre': {'action': r1['remediation_action'], 'domaine': r1['domain_label'], 'meta': r1['accounting_metadata'], 'bucket': r1['target_bucket']}, 'Telecom_PII_09_08': {'action': r2['remediation_action'], 'niveau': r2['sensitivity_level'], 'pii': r2['pii_types'], 'bucket': r2['target_bucket'], 'redacted': r2['redacted_preview']}, 'Resto_HITL': {'action': r3['remediation_action'], 'conf': r3['confidence_score']}}, indent=2, ensure_ascii=False))"
```

**Sortie attendue :** `E_E_propre` → `STORE_CLASSIFIED` (`60000.0 MAD`, `ICE 001528941000042`) ; `Telecom_PII_09_08` → `QUARANTINE` (`C3`, `CIN_MAROC`, `PHONE_MA`, `RIB_IBAN`, spans `[REDACTED_*]`) ; `Resto_HITL` → `HITL_REVIEW` (`conf: 0.65`).

#### Commande CLI DL-2 — Benchmark Quantification CPU `FP32 → ONNX INT8`

```powershell
python services/dl-multimodal/onnx_int8_hitl.py --output-json data/generated/onnx_int8_benchmark.json
```

**Sortie attendue :** `[CLIA-20] ONNX INT8 : reduction memoire poids=-74.74%, fidelite cosinus=0.99988, HITL route=True`.

#### Commande CLI DL-3 — Suite Unitaire Ciblée Deep Learning

```powershell
python -m unittest tests.test_sprint2_ai_finops.TestDeepLearningAndDLPPillars -v
```

**Sortie attendue :** `Ran 2 tests ... OK`.

#### Commande CLI DL-4 — Appels HTTP Live (PowerShell & `curl`)

##### Windows (PowerShell)

```powershell
$BASE_URL = "http://127.0.0.1:8000"
$TOKS = Invoke-RestMethod "$BASE_URL/api/v1/demo/tokens"
$TOK_EE = $TOKS.tokens.'societe-ee'
$TOK_TEL = $TOKS.tokens.'telecom-a'
$TOK_RESTO = $TOKS.tokens.'restaurant-b'

# 1. Facture propre Société E&E -> STORE_CLASSIFIED
$bodyClean = @{ filename="FAC-2026-3099_cli.pdf"; mime_type="application/pdf"; text="Facture fournisseur FAC-2026-3099 ICE 001528941000042 Montant HT 50000 MAD TVA 20% Total TTC 60000 MAD." } | ConvertTo-Json
Invoke-RestMethod -Method Post "$BASE_URL/api/v1/documents/ingest" -Headers @{ Authorization="Bearer $TOK_EE" } -ContentType "application/json" -Body $bodyClean | Select-Object doc_id, domain_label, remediation_action, target_bucket, accounting_metadata

# 2. Contrat PII Télécom A -> QUARANTINE C3 (09-08)
$bodyPii = @{ filename="contrat_cli_pii.png"; mime_type="image/png"; ocr_text="Contrat CIN BK123456 IBAN MA64011519000001205000534921 Tel +212612345678" } | ConvertTo-Json
Invoke-RestMethod -Method Post "$BASE_URL/api/v1/documents/ingest" -Headers @{ Authorization="Bearer $TOK_TEL" } -ContentType "application/json" -Body $bodyPii | Select-Object doc_id, sensitivity_level, quarantined, pii_types, target_bucket, redacted_preview

# 3. Ticket ambigu Restaurant B -> HITL_REVIEW puis arbitrage APPROVED
$bodyHitl = @{ filename="ticket_cli_flou.png"; mime_type="image/png"; ocr_text="Scan caisse soir montant 420 MAD" } | ConvertTo-Json
$hitlDoc = Invoke-RestMethod -Method Post "$BASE_URL/api/v1/documents/ingest" -Headers @{ Authorization="Bearer $TOK_RESTO" } -ContentType "application/json" -Body $bodyHitl
Invoke-RestMethod -Method Post "$BASE_URL/api/v1/hitl/$($hitlDoc.doc_id)/resolve" -Headers @{ Authorization="Bearer $TOK_RESTO" } -ContentType "application/json" -Body '{"decision":"APPROVED","final_label":"Facturation","comment":"Valide CLI"}' | Select-Object doc_id, remediation_action, accounting_status

# 4. Benchmark ONNX INT8 live
Invoke-RestMethod "$BASE_URL/api/v1/dl/benchmark" -Headers @{ Authorization="Bearer $TOK_EE" }
```

##### Linux / macOS / Codespaces (Bash + `curl`)

```bash
export BASE_URL="http://127.0.0.1:8000"
TOK_EE=$(curl -s "$BASE_URL/api/v1/demo/tokens" | python -c "import sys,json; print(json.load(sys.stdin)['tokens']['societe-ee'])")
TOK_TEL=$(curl -s "$BASE_URL/api/v1/demo/tokens" | python -c "import sys,json; print(json.load(sys.stdin)['tokens']['telecom-a'])")

curl -s -X POST "$BASE_URL/api/v1/documents/ingest" -H "Authorization: Bearer $TOK_EE" -H "Content-Type: application/json" \
  -d '{"filename":"FAC-2026-3099_cli.pdf","mime_type":"application/pdf","text":"Facture FAC-2026-3099 ICE 001528941000042 Montant HT 50000 MAD TVA 20% Total TTC 60000 MAD."}' | python -m json.tool

curl -s -X POST "$BASE_URL/api/v1/documents/ingest" -H "Authorization: Bearer $TOK_TEL" -H "Content-Type: application/json" \
  -d '{"filename":"contrat_cli_pii.png","mime_type":"image/png","ocr_text":"Contrat CIN BK123456 IBAN MA64011519000001205000534921 Tel +212612345678"}' | python -m json.tool

curl -s "$BASE_URL/api/v1/dl/benchmark" -H "Authorization: Bearer $TOK_EE" | python -m json.tool
```

---

## 4. Poste M4 — Machine Learning FinOps Prédictif, Contrôle Automatique & Data Drift

### Partie A — Démonstration via l'Interface Graphique (GUI Web)

#### 1. Portail Collaboratif (`/demo` — Onglet `2. Gouvernance FinOps Prédictive & Machine Learning`)

1. Ouvrez **`http://127.0.0.1:8000/demo`**, sélectionnez **`Société E&E (cc-ee-01)`** → **`🛡️ Karim Tazi (DAF & Conformité)`**, puis cliquez sur l'onglet **`2. Gouvernance FinOps Prédictive & Machine Learning`**.
2. **Test ML-1 — Prévision Coûts J+30 & Application Live Right-Sizing OpenTofu :**
   - Montrez les 5 KPI supérieurs (`Prévision Coût J+30`, `Erreur Backtest MAPE (14j)`, `Gaspillage Idle (30j)`, `Tiering S3 ML (RFM)`, `Modèle Anti-Noisy Neighbor`) et la courbe **`Prévision FinOps J+30 avec Enveloppe 90 % [p05, p95]`**.
   - Dans **`Right-Sizing Kubernetes Déterministe (P95 × 1,20)`**, cliquez **`⚡ Appliquer Right-Sizing OpenTofu`** :
     - **À montrer au jury :** le badge passe à **`APPLIQUÉ ✓ (daf@societe-ee.ma)`**, la prévision J+30 chute en direct de **`15.43 $` à `12.25 $`** (`-3.18 $/mois`) et la colonne *Gain Right-Sizing* de la **`Vue FinOps Consolidée Multi-Entreprises`** affiche **`APPLIQUÉ`**.
3. **Test ML-2 — Tiering S3 Prédictif (RFM) & Application ILM Live :**
   - Dans **`Tiering S3 Prédictif du Locataire (Hot / Warm / Cold)`**, cliquez **`❄️ Appliquer Tiering S3 ILM`** : le badge passe à **`ILM APPLIQUÉ ✓ (-23.91%)`** et le bouton devient **`✓ Tiering S3 ILM Actif`**.
   - Basculez sur **`Restaurant B (cc-resto-01)`** pour montrer la barre empilée S3 Cold culminant à **`-32,67 %`** d'économie sur les archives de tickets Z.
4. **Test ML-3 — Anti-*Noisy Neighbor* (3 Modèles ML) & Pic Fin de Mois :**
   - Dans **`Anti-Noisy Neighbor (3 Modèles ML) & Simulation Fin de Mois`**, montrez le tableau comparatif (`isolation_forest`, `lof`, **`autoencoder_onnx` PROMU** : `F1 = 0.8732`, `PR-AUC = 1.0`, `FPR = 0.61 %`).
   - Cliquez **`⚡ Simuler Pic Facturation (Noisy Neighbor)`** : le JSON live affiche le CloudEvent `clia.finops.anomaly.v1` valide sur **Opérateur Télécom A** et le statut **`ISOLATED_STABLE`** des deux entreprises voisines.
5. **Test ML-4 — Surveillance Data Drift Statistique (KS + PSI) :**
   - Dans **`Surveillance Data Drift Statistique (KS + PSI)`**, montrez l'état **`STABLE`** en fenêtre normale (`Fenêtre normale`), puis cliquez **`⚡ Injecter Dérive (+90 %)`** → bascule immédiate en **`DRIFT DETECTED`** avec sévérité **`SEVERE`**.
   - Cliquez sur **`Rapport HTML ↗`** (`http://127.0.0.1:8000/drift`) pour ouvrir le rapport autonome Evidently-compatible.

#### 2. Studio 3D IA Bi-Modale (`/3d` — Mise en Valeur Visuelle du Pilier Machine Learning)

1. Ouvrez **`http://127.0.0.1:8000/3d`**.
2. Cliquez sur le filtre **`Machine Learning (4)`** (la caméra bascule automatiquement en **`📈 Focus ML`** sur `ML FinOps Engine`, `Prometheus + Grafana` et `OpenTofu + CI/CD`).
3. Cliquez sur **`▶ Suite ML (4/4)`** :
   - **À montrer au jury :** validation live des 4 tests `ML-1` à `ML-4`, badge **`ML : 4/4`** au vert et check-list d'assertions dans l'inspecteur droit.

---

### Partie B — Exécution & Preuves en Ligne de Commande (CLI)

#### Commande CLI ML-1 — Génération du Dataset Multi-Entreprises (60 Jours)

```powershell
python services/finops-ml/generate_synthetic_data.py --output-dir data/generated
```

**Sortie attendue :** `Genere 4320 points horaires FinOps et 600 objets S3 RFM dans data\generated`.

#### Commande CLI ML-2 — Benchmark 3 Modèles Anti-*Noisy Neighbor*

```powershell
python services/finops-ml/noisy_neighbor_benchmark.py --input-csv data/generated/finops_metrics_60d.csv --output-json data/generated/noisy_neighbor_benchmark.json
python -c "import json, pathlib; d=json.loads(pathlib.Path('data/generated/noisy_neighbor_benchmark.json').read_text(encoding='utf-8')); [print(k.ljust(18), 'P=', v['precision'], 'R=', v['recall'], 'F1=', v['f1_score'], 'PR-AUC=', v['pr_auc'], 'FPR=', round(v['false_positive_rate']*100,2), '% lat=', v['inference_latency_ms'], 'ms') for k,v in d['models'].items()]"
```

**Sortie attendue :** `autoencoder_onnx` promu (`F1=0.8732`, `PR-AUC=1.0`, `FPR=0.61 %`, `1.394 ms`) devant `lof` (`F1=0.7045`) et `isolation_forest` (`F1=0.5000`).

#### Commande CLI ML-3 — Prévision Budgétaire J+30 & Diffs Right-Sizing OpenTofu

```powershell
python services/finops-ml/forecast_and_rightsizing.py --input-csv data/generated/finops_metrics_60d.csv --output-json data/generated/finops_forecast_j30.json
python -c "import json, pathlib; d=json.loads(pathlib.Path('data/generated/finops_forecast_j30.json').read_text(encoding='utf-8')); [print(k.ljust(14), 'MAPE=', v['backtest_mape_pct'], '% Budget=', v['monthly_budget_usd'], 'USD J+30=', v['predicted_cost_usd'], 'USD Idle=', v['idle_waste_30d_usd'], 'USD RS=', v['recommended_rightsizing']['recommended_cpu_request'], v['recommended_rightsizing']['recommended_ram_request'], 'Save=-', v['recommended_rightsizing']['estimated_monthly_saving_usd'], 'USD/m') for k,v in d['tenants'].items()]"
```

**Sortie attendue :** `MAPE moyen=4.46%` (`restaurant-b 4.22 %`, `societe-ee 4.62 %`, `telecom-a 4.53 %`, économie cumulée `13.20 USD/mois`).

#### Commande CLI ML-4 — Tiering S3 Prédictif RFM (`HistGradientBoostingClassifier`)

```powershell
python services/finops-ml/s3_tiering_ml.py --input-csv data/generated/s3_objects_rfm.csv --output-json data/generated/s3_tiering_report.json
python -c "import json, pathlib; d=json.loads(pathlib.Path('data/generated/s3_tiering_report.json').read_text(encoding='utf-8')); [print(k.ljust(14), 'Hot=', v['tier_distribution_objects']['hot'], 'Warm=', v['tier_distribution_objects']['warm'], 'Cold=', v['tier_distribution_objects']['cold'], 'Gain=-', v['estimated_saving_pct'], '%') for k,v in d['per_tenant_summary'].items()]"
```

**Sortie attendue :** `ROC-AUC=0.8764`, économie globale **`-26.07 %`** (`restaurant-b -32.67 %`, `societe-ee -23.91 %`, `telecom-a -21.76 %`).

#### Commande CLI ML-5 — Data Drift Statistique (KS + PSI) & Tests Unitaires ML

```powershell
python observability/evidently/drift_report.py --input-csv data/generated/finops_metrics_60d.csv --output-json data/generated/drift_report.json --output-html data/generated/evidently_drift_report.html
python -m unittest tests.test_sprint2_ai_finops.TestMLFinOpsPillars tests.test_sprint2_ai_finops.TestGrafanaDashboardsAndEvidentlyDrift -v
```

**Sortie attendue :** `[CLIA-27] Data Drift KS+PSI : detected=False, share=16.7%` et `Ran 4 tests ... OK`.

#### Commande CLI ML-6 — Contrôle FinOps ML Live, RBAC `403` & Drift `+90 %` (PowerShell)

```powershell
$BASE_URL = "http://127.0.0.1:8000"
$TOKS = Invoke-RestMethod "$BASE_URL/api/v1/demo/tokens"
$TOK_ADMIN = $TOKS.tokens.platform_admin
$TOK_EE_DAF = ($TOKS.users_by_tenant.'societe-ee' | Where-Object { $_.user_key -eq 'ee_daf' }).token
$TOK_EE_JUNIOR = ($TOKS.users_by_tenant.'societe-ee' | Where-Object { $_.user_key -eq 'ee_comptable' }).token

# 1. Simulation pic Noisy Neighbor Télécom A
Invoke-RestMethod -Method Post "$BASE_URL/api/v1/finops/simulate-noisy-neighbor" -Headers @{ Authorization="Bearer $TOK_ADMIN" } -ContentType "application/json" -Body '{"target_tenant_id":"telecom-a","anomaly_type":"NOISY_NEIGHBOR_CPU"}' | Select-Object simulated_target, detected_by_model, cloudevent_valid

# 2. Preuve RBAC 403 : Comptable junior bloqué sur Right-Sizing
try { Invoke-RestMethod -Method Post "$BASE_URL/api/v1/tenants/societe-ee/finops/apply-rightsizing" -Headers @{ Authorization="Bearer $TOK_EE_JUNIOR" } -ContentType "application/json" -Body '{"autopilot":true}' } catch { Write-Output "RBAC 403 attendu : $($_.Exception.Response.StatusCode.value__)" }

# 3. Application live Right-Sizing OpenTofu & Tiering S3 ILM par le DAF
Invoke-RestMethod -Method Post "$BASE_URL/api/v1/tenants/societe-ee/finops/apply-rightsizing" -Headers @{ Authorization="Bearer $TOK_EE_DAF" } -ContentType "application/json" -Body '{"autopilot":true}' | Select-Object status, applied_quotas, monthly_saving_usd
Invoke-RestMethod -Method Post "$BASE_URL/api/v1/tenants/societe-ee/finops/apply-s3-tiering" -Headers @{ Authorization="Bearer $TOK_EE_DAF" } -ContentType "application/json" -Body '{}' | Select-Object status, objects_transitioned_live

# 4. Injection Data Drift (+90 %)
Invoke-RestMethod "$BASE_URL/api/v1/finops/drift?inject_drift=true" -Headers @{ Authorization="Bearer $TOK_ADMIN" } | Select-Object injected_drift_scenario, dataset_drift_detected, drifted_feature_share
```

---

## 5. Tableau Mémo des KPI IA (À Annoncer au Jury)

| Pilier | Indicateur | Cible SLO | Résultat Mesuré |
|---|---|---:|---:|
| **Deep Learning (M3)** | Réduction poids mémoire `FP32 → ONNX INT8` | `>= 40 %` | **`-74.74 %`** (`392.02 Ko`) |
| **Deep Learning (M3)** | Fidélité cosinus logits INT8 | `>= 0.99` | **`0.99988`** |
| **Deep Learning (M3)** | DLP Loi 09-08 & routage HITL DL | `100 %` | `CIN`/`IBAN MA` → `C3` ; `p_max < 0.80` → `dl.hitl.review` |
| **Machine Learning (M4)** | Anti-*Noisy Neighbor* (`autoencoder_onnx`) | `F1 >= 0.85` | **`F1 = 0.8732`**, **`PR-AUC = 1.0`**, **`FPR = 0.61 %`** |
| **Machine Learning (M4)** | Prévision budgétaire J+30 & Right-Sizing | `MAPE <= 15 %` | **`MAPE = 4.46 %`** (gain cumulé `13.20 $/mois`) |
| **Machine Learning (M4)** | Tiering S3 prédictif RFM | `AUC >= 0.80` / `>= 25 %` | **`ROC-AUC = 0.8764`**, **`-26.07 %`** global (**`-32.67 %`** Resto B) |
| **Studio 3D Live** | Suite complète DL + ML (`/3d`) | `100 %` | **`8 / 8 PASS`** (`DL 4/4` + `ML 4/4`, idempotent) |

---

## 6. Dépannage Rapide en Salle

- **Port `8000` occupé :** démarrez sur un autre port (`python services/api-gateway/local_server.py --port 8010`) et adaptez l'URL.
- **Wi-Fi de salle isolé (AP Isolation) :** chaque étudiant utilise `http://127.0.0.1:8000` en local — toute la GUI (`/demo`, `/3d`, `/drift`) et toute la CLI fonctionnent **100 % hors-ligne**.
- **Complément Cloud Computing :** voir [MODE_OPERATOIRE_CLOUD_COMPUTING_CLI.md](./MODE_OPERATOIRE_CLOUD_COMPUTING_CLI.md) et la [Trame de Soutenance Live](./TRAME_SOUTENANCE_LIVE.md).
