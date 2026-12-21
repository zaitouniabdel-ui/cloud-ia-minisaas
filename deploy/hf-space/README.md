---
title: CLIA Multi-Tenant Mini-SaaS
emoji: ☁️
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# CLIA Multi-Tenant Mini-SaaS (`ML FinOps & DL Multimodal`)

Plateforme collaborative multi-locataires Cloud-Native avec **10 utilisateurs isolés par entreprise**, **Coffre PDF sécurisé** (upload/download URL signées HMAC, SHA-256, tests PDF), **collaboration SSE temps réel**, **Deep Learning Multimodal/DLP 09-08/ONNX INT8** et **Machine Learning FinOps prédictif**.

## Routes Directes (Hors Iframe)

Ouvrez directement l'URL `.hf.space` pour profiter des téléchargements PDF et du plein écran :

| Route | Usage |
|---|---|
| `/demo` | **Portail Multi-Locataires** (authentification `1234`, collaboration SSE, Coffre PDF Onglet 5, DL & ML FinOps) |
| `/3d` | **Studio 3D IA Bi-Modale** (`DL 4/4` + `ML 4/4` = **`8/8 PASS`**) |
| `/drift` | **Rapport HTML Data Drift** (KS + PSI) |
| `/healthz` | Healthcheck HTTP (`GET` & `HEAD` pour UptimeRobot / cron-job.org) |

## Comptes Équipe Étudiante & Entreprises (Mot de passe : `1234`)

| Périmètre | Logins | Rôles |
|---|---|---|
| **Équipe CLIA (M1–M4)** | `zaitouniabdel@gmail.com`, `aissati689@gmail.com`, `afraklaabdelaziz@gmail.com`, `nouhaila.salami99@gmail.com`, `admin@clia-platform.ma` | `platform_admin`, `finops_admin`, `compliance_officer`, `tenant_user` |
| **Société E&E (`societe-ee`)** | 10 utilisateurs `@societe-ee.ma` (ex. `sanae.benali@societe-ee.ma`, `karim.tazi@societe-ee.ma`) | Isolation stricte entreprise |
| **Opérateur Télécom A (`telecom-a`)** | 10 utilisateurs `@telecom-a.ma` (ex. `youssef.amrani@telecom-a.ma`, `nadia.idrissi@telecom-a.ma`) | Isolation stricte entreprise |
| **Restaurant B (`restaurant-b`)** | 10 utilisateurs `@restaurant-b.ma` (ex. `omar.chraibi@restaurant-b.ma`, `salma.berrada@restaurant-b.ma`) | Isolation stricte entreprise |

## Maintien en Ligne Sans Veille (UptimeRobot / cron-job.org)

Configurer un moniteur gratuit envoyant une requête `GET` ou `HEAD` toutes les **12 heures** vers :

```text
https://<TON_USER>-<NOM_DU_SPACE>.hf.space/demo
```
