## Résumé des changements

- **Ticket Jira lié :** `CLIA-XX`
- **Sprint :** `Sprint 1` / `Sprint 2` / `Sprint 3`
- **Propriétaire :** `M1` / `M2` / `M3` / `M4`

Décrire en 2–3 points l'objectif technique de cette Pull Request.

## Checklist Definition of Done (DoD)

- [ ] Le nom de branche et les commits suivent la convention Jira Smart Commits (`feat/CLIA-XX-...`)
- [ ] Tous les tests automatisés passent (`python -m unittest discover -s tests -p "test_*.py" -v`)
- [ ] Les manifests Kubernetes/OpenTofu incluent les labels FinOps obligatoires (`finops.cloud/tenant`, `finops.cloud/cost-center`)
- [ ] Les conteneurs tournent en non-root avec `requests`/`limits` et tags d'images épinglés (conformité Kyverno)
- [ ] Aucune donnée sensible, clé API ou PII réelle n'est présente dans le diff (RGPD / Loi 09-08)
- [ ] La preuve d'exécution (log, capture Grafana/MLflow ou résultat Chaos) est jointe au ticket Jira
