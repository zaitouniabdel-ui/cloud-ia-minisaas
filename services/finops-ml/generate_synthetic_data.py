"""Generateur deterministe de donnees synthetiques FinOps (60 jours) & logs S3 RFM multi-secteurs (CLIA-14).

Modelise 3 locataires metiers (Facturation & Comptabilite) :
- societe-ee   : Energie & Equipements B2B (charge bureau lun-ven, gros PDF comptables)
- telecom-a    : Operateur Telecom A (haute volumetrie + pics facturation fin de mois + Noisy Neighbor)
- restaurant-b : Restaurant B (saisonnalite soirees & week-ends ven-dim, archives tickets Z)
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

DEFAULT_TENANTS = [
    {
        "tenant_id": "societe-ee",
        "cost_center": "cc-ee-01",
        "profile": "b2b_office",
        "cpu_req": 0.50,
        "ram_req": 0.50,
        "base_gb": 14.0,
        "anomaly_prob": 0.018,
    },
    {
        "tenant_id": "telecom-a",
        "cost_center": "cc-tel-01",
        "profile": "telecom_billing",
        "cpu_req": 0.75,
        "ram_req": 0.75,
        "base_gb": 24.0,
        "anomaly_prob": 0.032,
    },
    {
        "tenant_id": "restaurant-b",
        "cost_center": "cc-resto-01",
        "profile": "hospitality_weekend",
        "cpu_req": 0.50,
        "ram_req": 0.50,
        "base_gb": 10.0,
        "anomaly_prob": 0.018,
    },
]


def _activity_wave(profile: str, ts: datetime) -> float:
    dow = ts.weekday()  # 0=Mon .. 6=Sun
    hour = ts.hour
    if profile == "telecom_billing":
        is_weekday = dow < 5
        base = max(0.22, math.sin(((hour - 7) / 15.0) * math.pi)) if is_weekday else 0.20
        eom_boost = 0.22 if ts.day >= 26 else 0.0
        return min(1.0, base + eom_boost)
    if profile == "hospitality_weekend":
        is_weekend = dow >= 4  # Ven-Dim
        if 18 <= hour <= 23:
            evening = 0.85 if is_weekend else 0.55
        elif 11 <= hour <= 14:
            evening = 0.65 if is_weekend else 0.40
        else:
            evening = 0.12
        return evening
    # b2b_office (societe-ee)
    is_weekday = dow < 5
    return max(0.15, math.sin(((hour - 7) / 14.0) * math.pi)) if is_weekday else 0.12


def generate_finops_timeseries(days: int = 60, seed: int = 42) -> list[dict[str, object]]:
    rng = random.Random(seed)
    start = datetime(2026, 10, 1, 0, 0, tzinfo=timezone.utc)

    rows: list[dict[str, object]] = []
    total_hours = days * 24

    for t in DEFAULT_TENANTS:
        storage_gb = float(t["base_gb"])
        cpu_req = float(t["cpu_req"])
        ram_req = float(t["ram_req"])
        profile = str(t["profile"])
        anom_prob = float(t["anomaly_prob"])

        for h in range(total_hours):
            ts = start + timedelta(hours=h)
            wave = _activity_wave(profile, ts)

            is_anomaly = 0
            anomaly_type = "NONE"
            cpu_used = min(cpu_req * 0.82, 0.08 + 0.34 * cpu_req * 1.4 * wave + rng.gauss(0, 0.015))
            ram_used = min(ram_req * 0.84, 0.16 + 0.28 * ram_req * 1.2 * wave + rng.gauss(0, 0.012))
            throttling = max(0.0, rng.gauss(0.014, 0.007))
            s3_put_ops = max(0, int((16 if profile == "telecom_billing" else 10) * wave + rng.gauss(2, 2)))
            ai_inferences = max(0, int((18 if profile == "telecom_billing" else 12) * wave + rng.gauss(1, 2)))

            # Injection controlee d'anomalies Noisy Neighbor
            if rng.random() < anom_prob:
                is_anomaly = 1
                anomaly_type = rng.choice(["NOISY_NEIGHBOR_CPU", "NOISY_NEIGHBOR_S3", "RAM_LEAK"])
                if anomaly_type == "NOISY_NEIGHBOR_CPU":
                    cpu_used = round(cpu_req * rng.uniform(1.55, 2.05), 4)
                    throttling = round(rng.uniform(0.42, 0.88), 4)
                elif anomaly_type == "NOISY_NEIGHBOR_S3":
                    s3_put_ops = rng.randint(220, 560)
                    ai_inferences = rng.randint(150, 380)
                else:
                    ram_used = round(ram_req * rng.uniform(1.45, 1.95), 4)

            storage_gb += s3_put_ops * 0.002
            hourly_cost = (
                UNIT_CPU * max(cpu_req, cpu_used)
                + UNIT_RAM * max(ram_req, ram_used)
                + UNIT_S3_HOT * storage_gb
                + UNIT_AI * ai_inferences
            )
            idle_waste = (
                UNIT_CPU * max(0.0, cpu_req - cpu_used)
                + UNIT_RAM * max(0.0, ram_req - ram_used)
            )

            rows.append(
                {
                    "timestamp": ts.isoformat(),
                    "tenant_id": t["tenant_id"],
                    "cost_center": t["cost_center"],
                    "cpu_request_cores": round(cpu_req, 4),
                    "cpu_used_cores": round(max(0.01, cpu_used), 4),
                    "ram_request_gib": round(ram_req, 4),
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
    rows.sort(key=lambda r: (str(r["timestamp"]), str(r["tenant_id"])))
    return rows


def generate_s3_rfm_objects(n_objects: int = 600, seed: int = 42) -> list[dict[str, object]]:
    rng = random.Random(seed)
    tenants = ["societe-ee", "telecom-a", "restaurant-b"]
    mimes_by_tenant = {
        "societe-ee": ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"],
        "telecom-a": ["application/pdf", "image/png"],
        "restaurant-b": ["image/png", "application/pdf"],
    }
    sensitivities = ["C0", "C1", "C2"]

    rows: list[dict[str, object]] = []
    for idx in range(1, n_objects + 1):
        tenant = tenants[(idx - 1) % len(tenants)]
        if tenant == "restaurant-b":
            age_days = rng.randint(5, 210)
            recency_days = rng.randint(min(10, age_days), age_days)
        elif tenant == "telecom-a":
            age_days = rng.randint(1, 160)
            recency_days = rng.randint(0, age_days)
        else:
            age_days = rng.randint(1, 180)
            recency_days = rng.randint(0, age_days)

        freq_30d = max(0, int(rng.expovariate(0.28))) if recency_days <= 30 else 0
        freq_7d = min(freq_30d, rng.randint(0, max(1, freq_30d // 2))) if recency_days <= 7 else 0
        api_get_hits_30d = rng.randint(0, freq_30d + 2) if recency_days <= 45 else 0
        size_kb = rng.choice([128, 256, 1024, 4096, 16384, 65536])

        # Score latent de probabilite d'acces dans les 30 prochains jours
        logit = 1.35 - 0.045 * recency_days + 0.35 * freq_30d + 0.18 * api_get_hits_30d
        prob = 1.0 / (1.0 + math.exp(-logit))
        accessed_next_30d = 1 if rng.random() < prob else 0
        recommended_tier = "hot" if (prob >= 0.40 or age_days < 7) else ("warm" if prob >= 0.10 else "cold")

        rows.append(
            {
                "object_id": f"obj-{idx:05d}",
                "tenant_id": tenant,
                "mime_type": rng.choice(mimes_by_tenant[tenant]),
                "sensitivity_level": rng.choice(sensitivities),
                "size_kb": size_kb,
                "age_days": age_days,
                "recency_days": recency_days,
                "freq_7d": freq_7d,
                "freq_30d": freq_30d,
                "api_get_hits_30d": api_get_hits_30d,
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
    parser = argparse.ArgumentParser(description="Generateur FinOps 60j et logs S3 RFM multi-secteurs (CLIA-14).")
    parser.add_argument("--output-dir", type=Path, default=Path("data/generated"))
    parser.add_argument("--days", type=int, default=60)
    parser.add_argument("--objects", type=int, default=600)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    ts_rows = generate_finops_timeseries(days=args.days, seed=args.seed)
    rfm_rows = generate_s3_rfm_objects(n_objects=args.objects, seed=args.seed)
    write_csv(args.output_dir / "finops_metrics_60d.csv", ts_rows)
    write_csv(args.output_dir / "s3_objects_rfm.csv", rfm_rows)
    print(f"Genere {len(ts_rows)} points horaires FinOps et {len(rfm_rows)} objets S3 RFM dans {args.output_dir}")


if __name__ == "__main__":
    main()
