"""Generateur deterministe de donnees synthetiques FinOps (60 jours) & logs S3 RFM (CLIA-14).

Produit deux jeux CSV reproductibles (zero dependance externe, Python stdlib uniquement) :
1. finops_metrics_60d.csv : telemetrie horaire CPU/RAM/throttling/cout virtuel + anomalies Noisy Neighbor labellisees
2. s3_objects_rfm.csv : catalogue d'objets S3 avec features RFM et cible d'acces J+30 pour le ML Tiering Hot/Warm/Cold
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


UNIT_CPU = 0.0316
UNIT_RAM = 0.0042
UNIT_S3_HOT = 0.0230 / 720.0
UNIT_AI = 0.0005


def generate_finops_timeseries(days: int = 60, seed: int = 42) -> list[dict[str, object]]:
    rng = random.Random(seed)
    start = datetime(2026, 10, 1, 0, 0, tzinfo=timezone.utc)
    tenants = [
        {"tenant_id": "finance", "cost_center": "cc-fin-01", "cpu_req": 0.50, "ram_req": 0.50, "base_gb": 12.0},
        {"tenant_id": "tech", "cost_center": "cc-tech-01", "cpu_req": 0.50, "ram_req": 0.50, "base_gb": 18.0},
    ]

    rows: list[dict[str, object]] = []
    total_hours = days * 24

    for t in tenants:
        storage_gb = t["base_gb"]
        for h in range(total_hours):
            ts = start + timedelta(hours=h)
            is_weekday = ts.weekday() < 5
            business_wave = max(0.15, math.sin(((ts.hour - 7) / 14.0) * math.pi)) if is_weekday else 0.12

            is_anomaly = 0
            anomaly_type = "NONE"
            cpu_used = min(t["cpu_req"] * 0.85, 0.08 + 0.28 * business_wave + rng.gauss(0, 0.02))
            ram_used = min(t["ram_req"] * 0.88, 0.18 + 0.16 * business_wave + rng.gauss(0, 0.015))
            throttling = max(0.0, rng.gauss(0.015, 0.008))
            s3_put_ops = max(0, int(10 * business_wave + rng.gauss(2, 2)))
            ai_inferences = max(0, int(12 * business_wave + rng.gauss(1, 2)))

            # Injection controlee d'anomalies Noisy Neighbor (~2.5% des heures)
            if rng.random() < 0.025:
                is_anomaly = 1
                anomaly_type = rng.choice(["NOISY_NEIGHBOR_CPU", "NOISY_NEIGHBOR_S3", "RAM_LEAK"])
                if anomaly_type == "NOISY_NEIGHBOR_CPU":
                    cpu_used = round(t["cpu_req"] * rng.uniform(1.45, 1.95), 4)
                    throttling = round(rng.uniform(0.35, 0.82), 4)
                elif anomaly_type == "NOISY_NEIGHBOR_S3":
                    s3_put_ops = rng.randint(180, 520)
                    ai_inferences = rng.randint(120, 350)
                else:
                    ram_used = round(t["ram_req"] * rng.uniform(1.30, 1.85), 4)

            storage_gb += s3_put_ops * 0.002
            hourly_cost = (
                UNIT_CPU * max(t["cpu_req"], cpu_used)
                + UNIT_RAM * max(t["ram_req"], ram_used)
                + UNIT_S3_HOT * storage_gb
                + UNIT_AI * ai_inferences
            )
            idle_waste = (
                UNIT_CPU * max(0.0, t["cpu_req"] - cpu_used)
                + UNIT_RAM * max(0.0, t["ram_req"] - ram_used)
            )

            rows.append(
                {
                    "timestamp": ts.isoformat(),
                    "tenant_id": t["tenant_id"],
                    "cost_center": t["cost_center"],
                    "cpu_request_cores": round(t["cpu_req"], 4),
                    "cpu_used_cores": round(max(0.01, cpu_used), 4),
                    "ram_request_gib": round(t["ram_req"], 4),
                    "ram_used_gib": round(max(0.05, ram_used), 4),
                    "cpu_throttling_ratio": round(min(1.0, max(0.0, throttling)), 4),
                    "s3_storage_gb": round(storage_gb, 4),
                    "s3_put_ops": s3_put_ops,
                    "ai_inferences": ai_inferences,
                    "hourly_cost_usd": round(hourly_cost, 6),
                    "idle_waste_usd": round(idle_waste, 6),
                    "is_anomaly": is_anomaly,
                    "anomaly_type": anomaly_type,
                }
            )
    return rows


def generate_s3_rfm_objects(n_objects: int = 400, seed: int = 42) -> list[dict[str, object]]:
    rng = random.Random(seed)
    tenants = ["finance", "tech"]
    mimes = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "image/png"]
    sensitivities = ["C0", "C1", "C2"]

    rows: list[dict[str, object]] = []
    for idx in range(1, n_objects + 1):
        tenant = tenants[idx % 2]
        age_days = rng.randint(1, 180)
        recency_days = rng.randint(0, age_days)
        freq_30d = max(0, int(rng.expovariate(0.25))) if recency_days <= 30 else 0
        freq_7d = min(freq_30d, rng.randint(0, max(1, freq_30d // 2))) if recency_days <= 7 else 0
        rag_hits_30d = rng.randint(0, freq_30d + 2) if recency_days <= 45 else 0
        size_kb = rng.choice([64, 256, 1024, 4096, 16384, 65536])

        # Score latent de probabilite d'acces dans les 30 prochains jours
        logit = 1.4 - 0.045 * recency_days + 0.35 * freq_30d + 0.18 * rag_hits_30d
        prob = 1.0 / (1.0 + math.exp(-logit))
        accessed_next_30d = 1 if rng.random() < prob else 0
        recommended_tier = "hot" if (prob >= 0.40 or age_days < 7) else ("warm" if prob >= 0.10 else "cold")

        rows.append(
            {
                "object_id": f"obj-{idx:05d}",
                "tenant_id": tenant,
                "mime_type": rng.choice(mimes),
                "sensitivity_level": rng.choice(sensitivities),
                "size_kb": size_kb,
                "age_days": age_days,
                "recency_days": recency_days,
                "freq_7d": freq_7d,
                "freq_30d": freq_30d,
                "rag_hits_30d": rag_hits_30d,
                "true_access_prob_30d": round(prob, 4),
                "accessed_next_30d": accessed_next_30d,
                "recommended_tier": recommended_tier,
            }
        )
    return rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generateur FinOps 60j et logs S3 RFM (CLIA-14).")
    parser.add_argument("--output-dir", type=Path, default=Path("data/generated"))
    parser.add_argument("--days", type=int, default=60)
    parser.add_argument("--objects", type=int, default=400)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    ts_rows = generate_finops_timeseries(days=args.days, seed=args.seed)
    rfm_rows = generate_s3_rfm_objects(n_objects=args.objects, seed=args.seed)
    write_csv(args.output_dir / "finops_metrics_60d.csv", ts_rows)
    write_csv(args.output_dir / "s3_objects_rfm.csv", rfm_rows)
    print(f"Genere {len(ts_rows)} points horaires FinOps et {len(rfm_rows)} objets S3 RFM dans {args.output_dir}")


if __name__ == "__main__":
    main()
