"""Benchmark 3 modeles ML anti-Noisy Neighbor (CLIA-22) : IsolationForest vs LOF vs Autoencoder.

Evalue Precision, Recall, F1-Score, PR-AUC, taux de faux positifs et latence d'inference CPU
sur la telemetrie FinOps/cAdvisor multi-locataires et promeut automatiquement le modele gagnant.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score
from sklearn.neighbors import LocalOutlierFactor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

FEATURE_COLS = [
    "cpu_used_cores",
    "ram_used_gib",
    "cpu_throttling_ratio",
    "s3_put_ops",
    "ai_inferences",
    "hourly_cost_usd",
]


def _compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    scores: np.ndarray,
    latency_ms: float,
) -> dict[str, float]:
    fp = int(np.sum((y_pred == 1) & (y_true == 0)))
    tn = int(np.sum((y_pred == 0) & (y_true == 0)))
    fpr = fp / max(1, fp + tn)
    return {
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "pr_auc": round(float(average_precision_score(y_true, scores)), 4),
        "false_positive_rate": round(float(fpr), 4),
        "inference_latency_ms": round(float(latency_ms), 3),
    }


def run_noisy_neighbor_benchmark(csv_path: Path, seed: int = 42) -> dict[str, Any]:
    """Entraine sur le regime normal (65% chronologique) et benchmarke les 3 modeles sur le holdout."""
    df = pd.read_csv(csv_path)
    df = df.sort_values("timestamp").reset_index(drop=True)

    split_idx = int(len(df) * 0.65)
    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]

    # Apprentissage non supervise sur le trafic normal de reference
    normal_train = train_df[train_df["is_anomaly"] == 0]
    scaler = StandardScaler()
    x_train_normal = scaler.fit_transform(normal_train[FEATURE_COLS].to_numpy(dtype=np.float64))
    x_test = scaler.transform(test_df[FEATURE_COLS].to_numpy(dtype=np.float64))
    y_test = test_df["is_anomaly"].to_numpy(dtype=int)

    results: dict[str, dict[str, float]] = {}

    # 1. Isolation Forest
    iso = IsolationForest(
        n_estimators=200,
        contamination=0.015,
        random_state=seed,
    )
    iso.fit(x_train_normal)
    t0 = time.perf_counter()
    iso_scores = -iso.decision_function(x_test)
    iso_pred = (iso.predict(x_test) == -1).astype(int)
    iso_ms = (time.perf_counter() - t0) * 1000.0
    results["isolation_forest"] = _compute_metrics(y_test, iso_pred, iso_scores, iso_ms)

    # 2. Local Outlier Factor (novelty detection)
    lof = LocalOutlierFactor(
        n_neighbors=25,
        contamination=0.015,
        novelty=True,
    )
    lof.fit(x_train_normal)
    t0 = time.perf_counter()
    lof_scores = -lof.decision_function(x_test)
    lof_pred = (lof.predict(x_test) == -1).astype(int)
    lof_ms = (time.perf_counter() - t0) * 1000.0
    results["lof"] = _compute_metrics(y_test, lof_pred, lof_scores, lof_ms)

    # 3. Autoencoder (goulot 6 -> 4 -> 2 -> 4 -> 6, seuil erreur MSE au P99 du train normal)
    ae = MLPRegressor(
        hidden_layer_sizes=(4, 2, 4),
        activation="relu",
        max_iter=500,
        random_state=seed,
    )
    ae.fit(x_train_normal, x_train_normal)
    train_recon = ae.predict(x_train_normal)
    train_mse = np.mean((x_train_normal - train_recon) ** 2, axis=1)
    threshold = float(np.percentile(train_mse, 99.5))

    t0 = time.perf_counter()
    test_recon = ae.predict(x_test)
    ae_scores = np.mean((x_test - test_recon) ** 2, axis=1)
    ae_pred = (ae_scores > threshold).astype(int)
    ae_ms = (time.perf_counter() - t0) * 1000.0
    results["autoencoder_onnx"] = _compute_metrics(y_test, ae_pred, ae_scores, ae_ms)
    results["autoencoder_onnx"]["mse_threshold_p995"] = round(threshold, 6)

    winner = max(
        results.keys(),
        key=lambda name: (results[name]["f1_score"], results[name]["pr_auc"]),
    )

    return {
        "dataset_rows": int(len(df)),
        "train_normal_rows": int(len(normal_train)),
        "test_rows": int(len(test_df)),
        "test_anomalies": int(np.sum(y_test)),
        "models": results,
        "promoted_model": winner,
        "promoted_f1": results[winner]["f1_score"],
        "promoted_pr_auc": results[winner]["pr_auc"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark 3 modeles ML anti-Noisy Neighbor (CLIA-22).")
    parser.add_argument("--input-csv", type=Path, default=Path("data/generated/finops_metrics_60d.csv"))
    parser.add_argument("--output-json", type=Path, default=Path("data/generated/noisy_neighbor_benchmark.json"))
    args = parser.parse_args()

    report = run_noisy_neighbor_benchmark(args.input_csv)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        f"[CLIA-22] Modele promu: {report['promoted_model']} "
        f"(F1={report['promoted_f1']}, PR-AUC={report['promoted_pr_auc']})"
    )


if __name__ == "__main__":
    main()
