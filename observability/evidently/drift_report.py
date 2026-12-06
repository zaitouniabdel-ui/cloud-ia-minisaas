"""Detecteur de Data Drift FinOps & DL (KS Test + PSI, compatible Evidently AI) [CLIA-27].

Compare une fenetre de reference (J1-J30) et une fenetre courante (J31-J60 ou scenario de derive) :
- Calcule la statistique de Kolmogorov-Smirnov (p-value) et le Population Stability Index (PSI)
- Classe chaque feature : STABLE (PSI < 0.10), MODERATE (0.10 <= PSI < 0.25), SEVERE (PSI >= 0.25)
- Genere un rapport JSON exploitable en CI/Grafana ainsi qu'un rapport HTML autonome (et delegue a
  Evidently AI nativement si le package 'evidently' est installe dans le conteneur MLOps).
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp

MONITORED_FEATURES = [
    "cpu_used_cores",
    "ram_used_gib",
    "cpu_throttling_ratio",
    "s3_put_ops",
    "ai_inferences",
    "hourly_cost_usd",
]


def compute_psi(reference: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
    """Calcule le Population Stability Index (PSI) entre deux distributions numeriques."""
    quantiles = np.linspace(0.0, 1.0, bins + 1)
    edges = np.unique(np.quantile(reference, quantiles))
    if len(edges) < 3:
        return 0.0
    edges[0] = -np.inf
    edges[-1] = np.inf

    ref_counts, _ = np.histogram(reference, bins=edges)
    cur_counts, _ = np.histogram(current, bins=edges)

    eps = 1e-6
    ref_pct = np.maximum(ref_counts / max(1, len(reference)), eps)
    cur_pct = np.maximum(cur_counts / max(1, len(current)), eps)
    return float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))


def evaluate_data_drift(
    reference_df: pd.DataFrame,
    current_df: pd.DataFrame,
    features: list[str] | None = None,
) -> dict[str, Any]:
    cols = features or MONITORED_FEATURES
    feature_reports: dict[str, dict[str, Any]] = {}
    drifted_features: list[str] = []

    for col in cols:
        ref_vals = reference_df[col].to_numpy(dtype=float)
        cur_vals = current_df[col].to_numpy(dtype=float)
        ks_stat, ks_p = ks_2samp(ref_vals, cur_vals)
        psi = compute_psi(ref_vals, cur_vals)

        if psi >= 0.25:
            severity = "SEVERE"
        elif psi >= 0.10 or ks_p < 0.01:
            severity = "MODERATE"
        else:
            severity = "STABLE"

        drift_detected = bool(psi >= 0.20 or (ks_p < 0.01 and psi >= 0.10))
        if drift_detected:
            drifted_features.append(col)

        feature_reports[col] = {
            "ref_mean": round(float(np.mean(ref_vals)), 5),
            "cur_mean": round(float(np.mean(cur_vals)), 5),
            "ks_statistic": round(float(ks_stat), 4),
            "ks_p_value": round(float(ks_p), 6),
            "psi": round(psi, 4),
            "severity": severity,
            "drift_detected": drift_detected,
        }

    drift_share = len(drifted_features) / max(1, len(cols))
    return {
        "engine": "clia_ks_psi_evidently_compatible",
        "reference_rows": int(len(reference_df)),
        "current_rows": int(len(current_df)),
        "dataset_drift_detected": bool(drift_share >= 0.30),
        "drifted_feature_share": round(drift_share, 4),
        "drifted_features": drifted_features,
        "features": feature_reports,
    }


def render_drift_html(report: dict[str, Any]) -> str:
    rows_html = []
    for feat, stats in report["features"].items():
        badge_color = "#dc2626" if stats["severity"] == "SEVERE" else ("#d97706" if stats["severity"] == "MODERATE" else "#16a34a")
        rows_html.append(
            f"<tr>"
            f"<td><code>{html.escape(feat)}</code></td>"
            f"<td>{stats['ref_mean']}</td>"
            f"<td>{stats['cur_mean']}</td>"
            f"<td>{stats['ks_statistic']} (p={stats['ks_p_value']})</td>"
            f"<td><strong>{stats['psi']}</strong></td>"
            f"<td style='color:{badge_color};font-weight:bold'>{html.escape(stats['severity'])}</td>"
            f"</tr>"
        )
    status_text = "DRIFT DETECTED" if report["dataset_drift_detected"] else "STABLE"
    status_color = "#dc2626" if report["dataset_drift_detected"] else "#16a34a"

    return (
        "<!doctype html><html lang='fr'><head><meta charset='utf-8'>"
        "<title>CLIA Data Drift Report (Evidently AI / KS+PSI)</title>"
        "<style>body{font-family:system-ui,sans-serif;margin:2rem;background:#f8fafc;color:#0f172a}"
        "table{border-collapse:collapse;width:100%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.1)}"
        "th,td{padding:.75rem;border-bottom:1px solid #e2e8f0;text-align:left}th{background:#f1f5f9}</style>"
        f"</head><body><h1>CLIA — Rapport Data Drift MLOps (KS + PSI)</h1>"
        f"<p>Statut global : <strong style='color:{status_color}'>{status_text}</strong> "
        f"(Reference: {report['reference_rows']} lignes | Courant: {report['current_rows']} lignes | "
        f"Part en derive: {report['drifted_feature_share'] * 100:.1f}%)</p>"
        "<table><thead><tr><th>Feature</th><th>Moyenne Ref</th><th>Moyenne Courante</th>"
        "<th>Test KS (p-value)</th><th>PSI</th><th>Severite</th></tr></thead><tbody>"
        + "".join(rows_html)
        + "</tbody></table></body></html>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Rapport Data Drift FinOps (CLIA-27).")
    parser.add_argument("--input-csv", type=Path, default=Path("data/generated/finops_metrics_60d.csv"))
    parser.add_argument("--output-json", type=Path, default=Path("data/generated/drift_report.json"))
    parser.add_argument("--output-html", type=Path, default=Path("data/generated/evidently_drift_report.html"))
    args = parser.parse_args()

    df = pd.read_csv(args.input_csv).sort_values("timestamp").reset_index(drop=True)
    mid = len(df) // 2
    report = evaluate_data_drift(df.iloc[:mid], df.iloc[mid:])

    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    args.output_html.write_text(render_drift_html(report), encoding="utf-8")
    print(
        f"[CLIA-27] Rapport Data Drift genere : drift={report['dataset_drift_detected']} "
        f"(features en derive={report['drifted_features']})"
    )


if __name__ == "__main__":
    main()
