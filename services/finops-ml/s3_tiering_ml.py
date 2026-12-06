"""Modele ML de Tiering S3 Predictif (RFM -> Hot / Warm / Cold) avec seuil de rentabilite (CLIA-24).

Entraine un classifieur HistGradientBoosting sur les features RFM d'acces MinIO pour predire
P(access J+30), applique le critere economique de rentabilite de transition ILM et quantifie
les economies mensuelles virtuelles par rapport a un stockage 100% HOT.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split

PRICE_HOT_GB = 0.0230
PRICE_WARM_GB = 0.0125
PRICE_COLD_GB = 0.0040
TRANSITION_COST_PER_OBJ = 0.00001
RETRIEVAL_WARM_GB = 0.0100
RETRIEVAL_COLD_GB = 0.0200
MIN_COLD_SIZE_KB = 128


def _choose_economic_tier(prob_30d: float, age_days: int, size_kb: int) -> tuple[str, float, float]:
    """Selectionne la classe de stockage minimisant le cout total espere (stockage + transition + lecture)."""
    size_gb = size_kb / (1024.0 * 1024.0)
    cost_hot = size_gb * PRICE_HOT_GB

    if age_days < 7 or prob_30d >= 0.40:
        return "hot", cost_hot, cost_hot

    cost_warm_expected = (
        size_gb * PRICE_WARM_GB + TRANSITION_COST_PER_OBJ + prob_30d * size_gb * RETRIEVAL_WARM_GB
    )
    cost_cold_expected = (
        size_gb * PRICE_COLD_GB + TRANSITION_COST_PER_OBJ + prob_30d * size_gb * RETRIEVAL_COLD_GB
    )

    if prob_30d < 0.10 and size_kb >= MIN_COLD_SIZE_KB and cost_cold_expected < min(cost_hot, cost_warm_expected):
        return "cold", cost_hot, cost_cold_expected
    if cost_warm_expected < cost_hot:
        return "warm", cost_hot, cost_warm_expected
    return "hot", cost_hot, cost_hot


def run_s3_tiering_pipeline(csv_path: Path, seed: int = 42) -> dict[str, Any]:
    df = pd.read_csv(csv_path)
    encoded = pd.get_dummies(
        df[["age_days", "recency_days", "freq_7d", "freq_30d", "rag_hits_30d", "size_kb", "mime_type", "sensitivity_level"]],
        columns=["mime_type", "sensitivity_level"],
        dtype=float,
    )
    y = df["accessed_next_30d"].to_numpy(dtype=int)

    x_train, x_test, y_train, y_test = train_test_split(
        encoded,
        y,
        test_size=0.25,
        stratify=y,
        random_state=seed,
    )

    clf = HistGradientBoostingClassifier(
        max_depth=4,
        max_iter=120,
        learning_rate=0.08,
        random_state=seed,
    )
    clf.fit(x_train, y_train)
    test_probs = clf.predict_proba(x_test)[:, 1]
    roc_auc = float(roc_auc_score(y_test, test_probs))
    brier = float(brier_score_loss(y_test, test_probs))

    all_probs = clf.predict_proba(encoded)[:, 1]
    tier_counts = {"hot": 0, "warm": 0, "cold": 0}
    tier_gb = {"hot": 0.0, "warm": 0.0, "cold": 0.0}
    baseline_cost_usd = 0.0
    optimized_cost_usd = 0.0

    for idx, prob in enumerate(all_probs):
        age_days = int(df.iloc[idx]["age_days"])
        size_kb = int(df.iloc[idx]["size_kb"])
        tier, c_hot, c_opt = _choose_economic_tier(float(prob), age_days, size_kb)
        tier_counts[tier] += 1
        tier_gb[tier] += size_kb / (1024.0 * 1024.0)
        baseline_cost_usd += c_hot
        optimized_cost_usd += c_opt

    saving_usd = max(0.0, baseline_cost_usd - optimized_cost_usd)
    saving_pct = (saving_usd / max(baseline_cost_usd, 1e-9)) * 100.0

    return {
        "total_objects": int(len(df)),
        "model_metrics": {
            "roc_auc": round(roc_auc, 4),
            "brier_score": round(brier, 4),
        },
        "tier_distribution_objects": tier_counts,
        "tier_distribution_gb": {k: round(v, 4) for k, v in tier_gb.items()},
        "baseline_hot_monthly_usd": round(baseline_cost_usd, 5),
        "optimized_ilm_monthly_usd": round(optimized_cost_usd, 5),
        "estimated_monthly_saving_usd": round(saving_usd, 5),
        "estimated_saving_pct": round(saving_pct, 2),
        "minio_ilm_tags_ready": ["storage_tier=hot", "storage_tier=warm", "storage_tier=cold"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="ML Tiering S3 Predictif (CLIA-24).")
    parser.add_argument("--input-csv", type=Path, default=Path("data/generated/s3_objects_rfm.csv"))
    parser.add_argument("--output-json", type=Path, default=Path("data/generated/s3_tiering_report.json"))
    args = parser.parse_args()

    report = run_s3_tiering_pipeline(args.input_csv)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        f"[CLIA-24] ML Tiering S3 : ROC-AUC={report['model_metrics']['roc_auc']}, "
        f"Economie simulee={report['estimated_saving_pct']}% ({report['tier_distribution_objects']})"
    )


if __name__ == "__main__":
    main()
