# Mode Opératoire GUI & CLI — Cloud Computing, Zero-Trust Multi-Tenant, IaC, Collaboration & Chaos (`CLIA`)

Guide d'exécution en temps réel par **Interface Graphique Web (GUI)** et par **Ligne de Commande (CLI)** permettant aux quatre étudiants (`M1`–`M4`) de démontrer en direct, chacun depuis son propre ordinateur, l'ensemble du socle **Cloud-Native** (`k3d`, `OpenTofu`, `Kyverno`, `Helm`, `PostgreSQL 16 FORCE RLS`, `MinIO S3`, `RabbitMQ DLQ`), la sécurité **Zero-Trust**, la **collaboration temps réel multi-PC (SSE)**, les **4 scénarios de Chaos Engineering** et la **CI/CD GitHub Actions**.

---

## 1. Répartition des 4 Postes Étudiants (GUI + CLI)

| Poste | Intervenant | Interface Graphique (GUI Web) | Ligne de Commande (CLI) |
|---|---|---|---|
| **Poste M1** | *Cloud Architect / Scrum Master* | **`/demo`** (bascule multi-entreprises, modale **`＋ Onboarder un nouveau client`**, Onglet 3 IaC/RLS), **`/3d`** (**`⚡ Lancer TOUS les Tests Live (8/8)`**), Grafana `k3d`, GitHub Actions CI & Jira `CLIA` | Cluster `k3d`, `tofu fmt/validate/apply`, `kubectl apply` Kyverno (`rogue-pod` rejeté), 6 charts Helm, serveur LAN `--host 0.0.0.0:8000` |
| **Poste M2** | *SecOps / Data / SRE* | **`/demo`** (session **Karim Tazi — DAF**, bouton **`🔒 Preuve Isolation Zero-Trust (401 & 403)`**, validation **`✓ Valider compta`**, Onglet 3 **`⚡ Exécuter l'Audit Chaos (4/4)`**) | `16/16` contrats Cloud (`test_sprint1_contracts.py`), sondes `FORCE RLS` & `RabbitMQ DLQ`, Chaos `4/4`, flux CLI SSE (`curl -N`), build Docker Alpine `0 CVE` |
| **Poste M3** | *Deep Learning & Client A* | **`/demo`** (session **Sanae Benali — Comptable Société E&E** : upload facture, commentaire live, test blocage **`RBAC HTTP 403`**) + volet DL (voir [MODE_OPERATOIRE_ML_DL_CLI.md](./MODE_OPERATOIRE_ML_DL_CLI.md)) | Envoi de commentaire & test RBAC `403` en CLI contre la passerelle de `M1` |
| **Poste M4** | *ML FinOps & Client B* | **`/demo`** (session **Restaurant B** : preuve visuelle de `0` notification/document E&E) + volet ML FinOps (voir [MODE_OPERATOIRE_ML_DL_CLI.md](./MODE_OPERATOIRE_ML_DL_CLI.md)) | Écoute SSE CLI `Restaurant B` (témoin `0` fuite cross-tenant) |

---

## 2. Prérequis & Préparation des 4 Postes

### Mode A — Socle Kubernetes Complet (`k3d` + OpenTofu + Helm) *(Poste M1 ou Codespaces)*

**Prérequis :** Docker Desktop / Engine `>= 24.0` (10 à 12 Go RAM), `k3d >= 5.6`, `kubectl`, `helm >= 3.14`, `tofu` (`OpenTofu >= 1.7`), `git`, `python >= 3.11`.

```powershell
docker --version; k3d version; kubectl version --client; helm version --short; tofu version; python --version
```

### Mode B — Mode Léger Multi-PC & Hors-Ligne *(Postes M2, M3, M4 ou Plan B sans Docker)*

**Prérequis :** uniquement `git` et `python >= 3.11` (ou **GitHub Codespaces** depuis https://github.com/zaitouniabdel-ui/cloud-ia-minisaas).

#### Windows (PowerShell)

```powershell
git clone https://github.com/zaitouniabdel-ui/cloud-ia-minisaas.git
cd cloud-ia-minisaas
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install numpy scipy pandas scikit-learn pyyaml jsonschema
```

#### Linux / macOS / GitHub Codespaces (Bash)

```bash
git clone https://github.com/zaitouniabdel-ui/cloud-ia-minisaas.git
cd cloud-ia-minisaas
python3 -m venv .venv
source .venv/bin/activate
pip install numpy scipy pandas scikit-learn pyyaml jsonschema
```

---

## 3. Poste M1 — Cloud-Native (`k3d`, OpenTofu, Kyverno), Onboarding Live & Studio 3D

### Partie A — Démonstration via l'Interface Graphique (GUI Web)

#### 1. Multi-Locataires & Onboarding Dynamique en 1 Clic (`/demo`)

1. Ouvrez **`http://127.0.0.1:8000/demo`**.
2. Cliquez successivement sur **`Société E&E (cc-ee-01)`**, **`Opérateur Télécom A (cc-tel-01)`** et **`Restaurant B (cc-resto-01)`** :
   - **À montrer au jury :** à chaque clic, le badge JWT signé (`#jwt-identity-badge`) et les personas d'équipe changent, et le coffre comptable n'affiche que les pièces de l'entreprise active.
3. **Onboarding en direct d'une 4e société :**
   - Cliquez sur le bouton vert **`＋ Onboarder un nouveau client`** en haut à droite.
   - Dans la modale **`＋ Onboarding Dynamique d'une Nouvelle Entreprise Cliente`**, vérifiez les champs pré-remplis (`Identifiant slug` : `cabinet-audit-c`, `Centre de coût FinOps` : `cc-audit-01`, `Raison sociale` : `Cabinet Audit C`, `Secteur d'activité` : `Audit & Expertise Comptable`, `Budget mensuel virtuel` : `15.0`, `Quota CPU` : `500m / 1000m`) puis cliquez **`Provisionner en Live`**.
   - **À montrer au jury :** le portail bascule instantanément sur **`Cabinet Audit C`** avec un badge **`ONBOARDÉ EN LIVE`** et un espace comptable vierge (`0` document visible des autres sociétés).
4. Cliquez sur l'onglet **`3. Audit Chaos (4/4), Provisioning OpenTofu & Isolation RLS`** :
   - Dans **`Provisioning Déclaratif IaC & Isolation du Locataire Actif`** (`OpenTofu · Kyverno · PostgreSQL FORCE RLS`), montrez le bloc **`extra_tenants = { "cabinet-audit-c" = { ... } }`** généré à la volée ainsi que le bloc SQL `-- Isolation PostgreSQL 16 FORCE ROW LEVEL SECURITY` et les 3 buckets MinIO cloisonnés.

#### 2. Studio 3D End-to-End (`8 / 8 PASS`) & Gouvernance CI/CD

1. Cliquez **`🌐 Studio 3D End-to-End (/3d)`** (`http://127.0.0.1:8000/3d`).
2. Cliquez **`⚡ Lancer TOUS les Tests Live (8/8)`** : montrez le passage en **`Tests Live : 8 / 8 PASS`** (`DL : 4/4`, `ML : 4/4`), pivotez la scène 3D à la souris et activez **`🎬 Plein écran`** si besoin.
3. Si Internet est disponible, montrez les interfaces de gouvernance :
   - **CI/CD GitHub Actions verte (`4/4` jobs, `0 CVE` Trivy) :** https://github.com/zaitouniabdel-ui/cloud-ia-minisaas/actions
   - **Board Scrum Jira Cloud `CLIA` :** https://abdelilah-zaitouni.atlassian.net/jira/software/projects/CLIA/boards/1
   - **Portails `k3d` locaux (si Mode A actif) :** `http://grafana.localtest.me`, `http://api.localtest.me/docs`, `http://auth.localtest.me/auth/admin/`.

---

### Partie B — Exécution & Preuves en Ligne de Commande (CLI)

#### Commande CLI CLOUD-1 — Validation IaC OpenTofu (Sans Cluster)

```powershell
tofu fmt -check -recursive infra/opentofu
tofu -chdir=infra/opentofu init -backend=false
tofu -chdir=infra/opentofu validate
```

**Sortie attendue :** `Success! The configuration is valid.`

#### Commande CLI CLOUD-2 — Déploiement `k3d` (3 Nœuds), OpenTofu Multi-Tenant & Kyverno `Enforce` *(Mode A)*

```bash
# 1. Cluster k3d multi-nœuds + Traefik
k3d cluster create --config infra/k3d/cluster-config.yaml
kubectl get nodes -o wide

# 2. Provisioning déclaratif des 3 sociétés (societe-ee, telecom-a, restaurant-b)
tofu -chdir=infra/opentofu init
tofu -chdir=infra/opentofu apply -auto-approve
kubectl get namespaces,networkpolicy,resourcequota -A -l finops.cloud/managed-by=opentofu

# 3. Politiques Zero-Trust Kyverno en mode Enforce + test de rejet live
kubectl apply -f infra/kyverno/
kubectl run rogue-pod -n tenant-societe-ee --image=nginx:latest --dry-run=server
```

**Sortie attendue :** 3 nœuds `Ready`, isolation `NetworkPolicy`/`ResourceQuota` par société, et **rejet immédiat** de `rogue-pod` par `validate.kyverno.svc-fail`.

#### Commande CLI CLOUD-3 — Déploiement des 6 Charts Helm (`<= 3,5 Go` RAM) *(Mode A)*

```bash
bash infra/helm/install-platform.sh
kubectl get pods -A
```

#### Commande CLI CLOUD-4 — Onboarding Live `cabinet-audit-c` en CLI *(Mode B hors-ligne)*

```powershell
$BASE_URL = "http://127.0.0.1:8000"
$TOKS = Invoke-RestMethod "$BASE_URL/api/v1/demo/tokens"
$TOK_ADMIN = $TOKS.tokens.platform_admin
$TOK_RESTO = $TOKS.tokens.'restaurant-b'

# 1. Refusé à un locataire standard (HTTP 403)
try { Invoke-RestMethod -Method Post "$BASE_URL/api/v1/tenants/onboard" -Headers @{ Authorization="Bearer $TOK_RESTO" } -ContentType "application/json" -Body '{"tenant_id":"cabinet-audit-c","name":"Cabinet Audit C","cost_center":"cc-audit-01"}' } catch { Write-Output "Protection platform_admin (403) : $($_.Exception.Response.StatusCode.value__)" }

# 2. Provisionné par platform_admin (HTTP 200) -> buckets S3 + HCL OpenTofu + JWT isolé
$ob = Invoke-RestMethod -Method Post "$BASE_URL/api/v1/tenants/onboard" -Headers @{ Authorization="Bearer $TOK_ADMIN" } -ContentType "application/json" -Body '{"tenant_id":"cabinet-audit-c","name":"Cabinet Audit C","sector":"Audit & Expertise Comptable","cost_center":"cc-audit-01","monthly_budget_usd":15.0}'
Write-Output "Statut: $($ob.status) | Buckets: $($ob.minio_buckets -join ', ')"
Invoke-RestMethod "$BASE_URL/api/v1/documents" -Headers @{ Authorization="Bearer $($ob.demo_jwt)" } | Select-Object tenant_id, count
```

---

## 4. Poste M2 — Zero-Trust (`401`/`403`), `FORCE RLS`, `RabbitMQ DLQ`, Chaos `4/4` & Docker

### Partie A — Démonstration via l'Interface Graphique (GUI Web)

1. **Preuve Isolation Zero-Trust (`401` & `403`) sur `/demo` :**
   - Dans la bannière supérieure de l'entreprise active, cliquez sur **`🔒 Preuve Isolation Zero-Trust (401 & 403)`**.
   - **À montrer au jury :** dans la carte *Preuve d'Isolation Zero-Trust (Live HTTP)*, le badge passe au vert **`401 & 403 BLOQUÉS ✓`** avec les 3 preuves JSON (`whoami_without_jwt: 401`, `cross_tenant_context: 403`, `cross_tenant_finops_forecast: 403`).
2. **Audit Chaos Engineering (`4 / 4 PASS`) sur `/demo` :**
   - Ouvrez l'onglet **`3. Audit Chaos (4/4), Provisioning OpenTofu & Isolation RLS`**.
   - Dans **`Suite Chaos Engineering & Audit IGOV (4 Scénarios)`**, cliquez **`⚡ Exécuter l'Audit Chaos (4/4)`**.
   - **À montrer au jury :** badge **`4 / 4 PASS`** et les 4 cartes détaillées (`S1_ONBOARDING_ZERO_TRUST`, `S2_DL_MULTIMODAL_DLP_HITL`, `S3_CHAOS_WORKER_OUTAGE_DLQ` avec `message_loss_pct: 0.0`, `S4_NOISY_NEIGHBOR_ML_FINOPS_PIPELINE`).

---

### Partie B — Exécution & Preuves en Ligne de Commande (CLI)

#### Commande CLI SEC-1 — 16 Contrats Cloud-Native & Sécurité

```powershell
python -m unittest tests/test_sprint1_contracts.py -v
```

**Sortie attendue :** `Ran 16 tests ... OK` (`k3d`, OpenTofu, Kyverno, 6 charts Helm, Keycloak, PostgreSQL `FORCE RLS`, RabbitMQ DLQ, MinIO/R2, Dockerfile non-root, CI GitHub Actions).

#### Commande CLI SEC-2 — Preuves Live `PostgreSQL 16 FORCE RLS` & `RabbitMQ DLQ` *(Mode A `k3d`)*

```bash
kubectl exec -n platform-data rabbitmq-0 -- rabbitmqctl list_queues name messages
kubectl exec -n platform-core postgresql-0 -- psql -U clia_admin -d clia_saas -c "\
  SELECT relname, relrowsecurity, relforcerowsecurity \
  FROM pg_class WHERE relname IN ('documents','hitl_reviews','s3_access_events','finops_forecasts');"
```

**Sortie attendue :** 4 files RabbitMQ actives (`clia.dlq`, `dl.ingest`, `dl.hitl.review`, `finops.anomalies`) et `relrowsecurity = t` + `relforcerowsecurity = t` sur les 4 tables métier.

#### Commande CLI SEC-3 — Chaos Engineering `4/4` & Suite Complète `27/27`

```powershell
python tests/chaos/run_all_scenarios.py --output-json data/generated/chaos_audit_report.json
python -m unittest discover -s tests -p "test_*.py" -v
```

**Sortie attendue :** `4 / 4` scénarios Chaos `PASS` (`0.0 %` perte DLQ) et **`Ran 27 tests ... OK`**.

#### Commande CLI SEC-4 — Build & Smoke Test Docker Alpine Non-Root (`0 CVE`) *(Si Docker actif)*

```bash
docker build -t clia/api-gateway:local services/api-gateway
docker run -d --name clia-gw-test -p 18000:8000 clia/api-gateway:local
sleep 3
curl -fsS http://127.0.0.1:18000/healthz
curl -s -o /dev/null -w "HTTP sans JWT = %{http_code}\n" http://127.0.0.1:18000/api/v1/whoami
docker rm -f clia-gw-test
```

**Sortie attendue :** `{"status":"ok","service":"clia-api-gateway","version":"2.0.0-demo"}` et `HTTP sans JWT = 401`.

---

## 5. Démonstration Collaborative Temps Réel des 4 Ordinateurs (Hybride GUI + CLI)

Cette séquence de **2 minutes** fait travailler **les 4 étudiants en simultané, chacun depuis son ordinateur**, en combinant navigateur (GUI) et terminal (CLI) sur le flux **SSE cloisonné par entreprise**.

### Étape 0 — PC de M1 : Démarrer le Serveur Partagé sur le Réseau Local (`LAN / Wi-Fi`)

```powershell
# Relever votre IPv4 locale (ex: 192.168.1.25) et la communiquer à M2, M3 et M4
ipconfig | Select-String "IPv4"

# Démarrer la passerelle accessible par les 4 postes
python services/api-gateway/local_server.py --host 0.0.0.0 --port 8000
```

*(Autorisez Python sur réseau privé si le pare-feu Windows s'affiche ; sur Linux/macOS utilisez `hostname -I`.)*

### Étape 1 — Connexion Simultanée des 4 Postes *(Remplacer `192.168.1.25` par l'IP de M1)*

| Poste | Fenêtre Navigateur (GUI) à Ouvrir | Terminal CLI Parallèle (Optionnel) |
|---|---|---|
| **PC M1** | `http://127.0.0.1:8000/3d` *(ou `/demo` projeté)* | Serveur actif `local_server.py --host 0.0.0.0` |
| **PC M2 (Karim — DAF E&E)** | `http://192.168.1.25:8000/demo?tenant=societe-ee&user=ee_daf` | `curl -N "http://192.168.1.25:8000/api/v1/events/stream?token=$TOK_DAF"` |
| **PC M3 (Sanae — Comptable E&E)** | `http://192.168.1.25:8000/demo?tenant=societe-ee&user=ee_comptable` | Envoi commentaire / test RBAC `403` en PowerShell |
| **PC M4 (Salma — Restaurant B)** | `http://192.168.1.25:8000/demo?tenant=restaurant-b&user=resto_gerant` | `curl -N "http://192.168.1.25:8000/api/v1/events/stream?token=$TOK_RESTO"` |

### Étape 2 — Scénario Live (Chaque Action Se Propage Sans Rechargement)

1. **PC M3 (Sanae — GUI ou CLI) :**
   - **GUI :** sur la ligne `FAC-2026-1042_fournisseur_turbines.pdf`, saisissez `@Karim TVA 20% vérifiée depuis le PC M3 !` dans `Commenter en direct…` puis cliquez **`Envoyer`**. Cliquez ensuite sur **`✓ Valider compta`** → bandeau rouge **`RBAC HTTP 403`** (`tenant_user` insuffisant).
   - **CLI équivalent (PowerShell) :**

```powershell
$SERVER = "http://192.168.1.25:8000"
$TOKS = Invoke-RestMethod "$SERVER/api/v1/demo/tokens"
$TOK_SANAE = ($TOKS.users_by_tenant.'societe-ee' | Where-Object { $_.user_key -eq 'ee_comptable' }).token
$DOC_ID = ((Invoke-RestMethod "$SERVER/api/v1/documents" -Headers @{ Authorization="Bearer $TOK_SANAE" }).documents | Where-Object { $_.filename -like "FAC-2026-1042*" }).doc_id
Invoke-RestMethod -Method Post "$SERVER/api/v1/documents/$DOC_ID/comments" -Headers @{ Authorization="Bearer $TOK_SANAE" } -ContentType "application/json" -Body '{"text":"@Karim TVA 20% verifiee depuis le PC M3 !"}'
try { Invoke-RestMethod -Method Post "$SERVER/api/v1/documents/$DOC_ID/validate" -Headers @{ Authorization="Bearer $TOK_SANAE" } -ContentType "application/json" -Body '{}' } catch { Write-Output "RBAC 403 attendu : $($_.Exception.Response.StatusCode.value__)" }
```

2. **PC M2 (Karim — GUI + CLI) :**
   - **Résultat temps réel sans F5 :** le commentaire de Sanae apparaît instantanément dans la **GUI** (`Flux Collaboratif Temps Réel (SSE isolé)` + ligne de la facture) **et** dans le terminal `curl -N` (`event: comment_added`).
   - Cliquez **`✓ Valider compta`** dans la GUI de **M2** (ou en CLI `POST /api/v1/documents/$DOC_ID/validate` avec `$TOK_DAF`) → la facture passe en **`VALIDEE_COMPTA ✓`** en direct sur les écrans de **M2** et **M3** !
3. **PC M4 (Restaurant B — GUI + CLI) :**
   - **Résultat temps réel :** **`0` commentaire et `0` notification** reçus de Société E&E (étanchéité multi-locataires démontrée sur 4 postes réels).

---

## 6. Plan B Salle & Nettoyage Post-Soutenance

- **En cas de Wi-Fi bloquant les connexions inter-PC (`AP Isolation`) :** chaque étudiant utilise `http://127.0.0.1:8000` en local sur son propre poste (ouvrez 2 onglets côte à côte pour `ee_comptable` et `ee_daf`) — **100 % des tests GUI et CLI fonctionnent hors-ligne**.
- **Nettoyage après soutenance (libération RAM sur `M1`) :**

```bash
k3d cluster delete clia-minisaas
```

- **Complément ML & DL :** voir [MODE_OPERATOIRE_ML_DL_CLI.md](./MODE_OPERATOIRE_ML_DL_CLI.md) et la [Trame de Soutenance Live](./TRAME_SOUTENANCE_LIVE.md).
