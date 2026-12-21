# Jeu de Documents PDF Brandés par Entreprise (`CLIA`)

Catalogue de **12 documents PDF 1.4 vectoriels** générés par entreprise avec une identité visuelle dédiée (palette corporate, logo vectoriel, en-tête, tableaux structurés, métadonnées `/Info` et texte indexable) pour tester l'upload, le téléchargement par URL signée et l'analyse IA/DLP dans le **Coffre PDF Sécurisé** (Onglet 5 de [`/demo`](../../docs/demo-portal.html)).

## Identités Visuelles par Entreprise

| Entreprise (`company_id`) | Centre de coût | Palette corporate | Emblème vectoriel | ICE Maroc |
|---|---|---|---|---|
| **Société E&E** (`societe-ee`) | `cc-ee-01` | Bleu nuit `#0F172A` / Cyan `#0284C7` | Éclair industriel | `001528941000042` |
| **Opérateur Télécom A** (`telecom-a`) | `cc-tel-01` | Indigo `#1E1B4B` / Violet `#7C3AED` | Barres signal 5G | `002310488000019` |
| **Restaurant B** (`restaurant-b`) | `cc-resto-01` | Expresso `#292524` / Ambre `#D97706` | Cloche gastronomique | `001887412000077` |
| **Cabinet Audit C** (`cabinet-audit-c`) | `cc-audit-01` | Forêt `#064E3B` / Émeraude `#059669` | Bouclier conformité | `003194205000088` |

## Catalogue des 12 Documents de Test

| Entreprise | Fichier PDF | Profil DLP attendu | Résultat d'analyse attendu |
|---|---|---|---|
| `societe-ee` | [`FAC-2026-2055_Societe_EE_Maintenance_HT.pdf`](./societe-ee/FAC-2026-2055_Societe_EE_Maintenance_HT.pdf) | Propre (`C1`) | `STORE_CLASSIFIED` · `PASS (4/4)` · `86 400 MAD TTC` |
| `societe-ee` | [`PAIE-2026-12_Societe_EE_Bulletin_Ingenieur_PII.pdf`](./societe-ee/PAIE-2026-12_Societe_EE_Bulletin_Ingenieur_PII.pdf) | PII 09-08 (`C3`) | `QUARANTINE` · `WARN (3/4)` · `CIN`, `IBAN MA`, `Tél` |
| `societe-ee` | [`BILAN-Q4-2026_Societe_EE_Synthese_Financiere.pdf`](./societe-ee/BILAN-Q4-2026_Societe_EE_Synthese_Financiere.pdf) | Propre (`C1`) | `STORE_CLASSIFIED` · `PASS (4/4)` · Domaine `Comptabilite` |
| `telecom-a` | [`FAC-2026-9910_Telecom_A_Fibre_Entreprise.pdf`](./telecom-a/FAC-2026-9910_Telecom_A_Fibre_Entreprise.pdf) | Propre (`C1`) | `STORE_CLASSIFIED` · `PASS (4/4)` · `252 000 MAD TTC` |
| `telecom-a` | [`CONTRAT-5G-2026_Telecom_A_Abonne_Pro_PII.pdf`](./telecom-a/CONTRAT-5G-2026_Telecom_A_Abonne_Pro_PII.pdf) | PII 09-08 (`C3`) | `QUARANTINE` · `WARN (3/4)` · `CIN`, `IBAN MA`, `Tél`, `Email` |
| `telecom-a` | [`TVA-Q4-2026_Telecom_A_Journal_Rapprochement.pdf`](./telecom-a/TVA-Q4-2026_Telecom_A_Journal_Rapprochement.pdf) | Propre (`C1`) | `STORE_CLASSIFIED` · `PASS (4/4)` · Domaine `Comptabilite` |
| `restaurant-b` | [`TZ-2026-1219_Restaurant_B_Ticket_Z_Service.pdf`](./restaurant-b/TZ-2026-1219_Restaurant_B_Ticket_Z_Service.pdf) | Propre (`C1`) | `STORE_CLASSIFIED` · `PASS (4/4)` · `22 800 MAD TTC` |
| `restaurant-b` | [`PAIE-2026-12_Restaurant_B_Chef_Cuisine_PII.pdf`](./restaurant-b/PAIE-2026-12_Restaurant_B_Chef_Cuisine_PII.pdf) | PII 09-08 (`C3`) | `QUARANTINE` · `WARN (3/4)` · `CIN`, `IBAN MA`, `Tél` |
| `restaurant-b` | [`FAC-2026-3319_Restaurant_B_Fournisseur_Marche_Gros.pdf`](./restaurant-b/FAC-2026-3319_Restaurant_B_Fournisseur_Marche_Gros.pdf) | Propre (`C1`) | `STORE_CLASSIFIED` · `PASS (4/4)` · `12 600 MAD TTC` |
| `cabinet-audit-c` | [`HON-2026-0412_Cabinet_Audit_C_Mission_CAC.pdf`](./cabinet-audit-c/HON-2026-0412_Cabinet_Audit_C_Mission_CAC.pdf) | Propre (`C1`) | `STORE_CLASSIFIED` · `PASS (4/4)` · `42 000 MAD TTC` |
| `cabinet-audit-c` | [`MANDAT-2026_Cabinet_Audit_C_Client_KYC_PII.pdf`](./cabinet-audit-c/MANDAT-2026_Cabinet_Audit_C_Client_KYC_PII.pdf) | PII 09-08 (`C3`) | `QUARANTINE` · `WARN (3/4)` · `CIN`, `IBAN MA`, `Tél` |
| `cabinet-audit-c` | [`RAPPORT-Q4-2026_Cabinet_Audit_C_Conformite_IGOV.pdf`](./cabinet-audit-c/RAPPORT-Q4-2026_Cabinet_Audit_C_Conformite_IGOV.pdf) | Propre (`C1`) | `STORE_CLASSIFIED` · `PASS (4/4)` · Audit IGOV |

Le fichier d'inventaire [`manifest.json`](./manifest.json) recense également la taille et l'empreinte **SHA-256** de chaque fichier.

## Utilisation dans les Tests et la Soutenance Live

### Prérequis
- Python `>= 3.11` avec les dépendances du projet.
- Serveur local démarré : `python services/api-gateway/local_server.py --host 127.0.0.1 --port 8000`.

### 1. Upload depuis le portail web (`/demo`)
1. Ouvrez `http://127.0.0.1:8000/demo` et connectez-vous avec un compte de l'entreprise cible (mot de passe `1234`), par exemple `sanae.benali@societe-ee.ma`.
2. Ouvrez l'onglet **5. Coffre PDF Sécurisé & Tests**.
3. Cliquez sur le sélecteur de fichier, choisissez un fichier dans `data/sample_pdfs/<entreprise>/` puis cliquez **Uploader le PDF**.
4. Lancez **Exécuter les Tests PDF** et téléchargez le PDF ou le rapport JSON via URL signée.

### 2. Régénérer les 12 PDF et vérifier la suite automatisée

```bash
python scripts/generate_sample_pdfs.py
python -m unittest tests.test_pdf_vault_and_analysis -v
```
