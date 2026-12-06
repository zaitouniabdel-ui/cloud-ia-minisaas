#!/usr/bin/env bash
set -euo pipefail
python tests/chaos/run_all_scenarios.py --output-json data/generated/chaos_audit_report.json
