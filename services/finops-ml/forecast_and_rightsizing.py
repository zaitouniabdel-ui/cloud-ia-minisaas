"""Prevision FinOps J+30 (Regression Quantile & Tendance) et Right-Sizing Kubernetes (CLIA-23).

Calcule par locataire :
- Backtesting MAPE sur les 14 derniers jours
- Prevision quotidienne et cumulee J+30 avec intervalle de confiance a 90% [p05, p95]
- Detection precoce de depassement budgetaire (Burn-Rate Alert)
- Recommandation de Right-Sizing Kubernetes (P95 * 1.20) + diff OpenTofu pret pour validation FinOps
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

TENANT_BUDGETS_USD = {
    "societe-ee": 16.00,
    "telecom-a": 22.00,
    "restaurant-b": 14.00,
}

UNIT_CPU_MONTH = 0.0316 * 720.0
UNIT_RAM_MONTH = 0.0042 * 720.0


def _build_daily_features(daily_df: pd.DataFrame) -> pd.DataFrame:
    feat = daily_df.copy()
    feat["day_index"] = np.arange(len(feat), dtype=float)
    feat["dow"] = feat["date"].dt.day_of_week.astype(float)
    feat["is_weekend"] = (feat["dow"] >= 5).astype(float)
    feat["lag_1d"] = feat["daily_cost_usd"].shift(1).bfill()
    feat["lag_7d"] = feat["daily_cost_usd"].shift(7).bfill()
    feat["rolling_7d"] = feat["daily_cost_usd"].rolling(7, min_periods=1).mean()
    return feat


def forecast_tenant_finops(
    df: pd.DataFrame,
    tenant_id: str,
    horizon_days: int = 30,
    seed: int = 42,
) -> dict[str, Any]:
    tdf = df[df["tenant_id"] == tenant_id].copy()
    tdf["ts"] = pd.to_datetime(tdf["timestamp"], utc=True)
    tdf["date"] = tdf["ts"].dt.floor("D")

    daily = (
        tdf.groupby("date", as_index=False)
        .agg(
            daily_cost_usd=("hourly_cost_usd", "sum"),
            daily_idle_usd=("idle_waste_usd", "sum"),
            storage_gb=("s3_storage_gb", "max"),
        )
        .sort_values("date")
        .reset_index(drop=True)
    )

    feat = _build_daily_features(daily)
    feature_cols = ["day_index", "dow", "is_weekend", "lag_1d", "lag_7d", "rolling_7d", "storage_gb"]

    # Backtesting chronologique sur les 14 derniers jours
    val_days = min(14, max(5, len(feat) // 4))
    train = feat.iloc[:-val_days]
    val = feat.iloc[-val_days:]

    model_p50 = HistGradientBoostingRegressor(
        loss="quantile",
        quantile=0.50,
        max_depth=3,
        max_iter=120,
        min_samples_leaf=5,
        random_state=seed,
    )
    model_p05 = HistGradientBoostingRegressor(
        loss="quantile",
        quantile=0.05,
        max_depth=3,
        max_iter=120,
        min_samples_leaf=5,
        random_state=seed,
    )
    model_p95 = HistGradientBoostingRegressor(
        loss="quantile",
        quantile=0.95,
        max_depth=3,
        max_iter=120,
        min_samples_leaf=5,
        random_state=seed,
    )

    model_p50.fit(train[feature_cols], train["daily_cost_usd"])
    val_pred = model_p50.predict(val[feature_cols])
    actual = val["daily_cost_usd"].to_numpy(dtype=float)
    mape = float(np.mean(np.abs((actual - val_pred) / np.maximum(actual, 1e-6))) * 100.0)

    # Re-entrainement sur l'historique complet pour projection J+30
    model_p50.fit(feat[feature_cols], feat["daily_cost_usd"])
    model_p05.fit(feat[feature_cols], feat["daily_cost_usd"])
    model_p95.fit(feat[feature_cols], feat["daily_cost_usd"])

    history_costs = list(feat["daily_cost_usd"].to_numpy(dtype=float))
    last_date = feat["date"].iloc[-1]
    last_storage = float(feat["storage_gb"].iloc[-1])
    daily_storage_growth = max(
        0.01,
        float((feat["storage_gb"].iloc[-1] - feat["storage_gb"].iloc[0]) / max(1, len(feat) - 1)),
    )

    p50_sum = 0.0
    p05_sum = 0.0
    p95_sum = 0.0
    daily_series: list[dict[str, Any]] = []

    for step in range(1, horizon_days + 1):
        f_date = last_date + pd.Timedelta(days=step)
        dow = float(f_date.day_of_week)
        storage_proj = last_storage + step * daily_storage_growth
        row = pd.DataFrame(
            [
                {
                    "day_index": float(len(feat) - 1 + step),
                    "dow": dow,
                    "is_weekend": 1.0 if dow >= 5 else 0.0,
                    "lag_1d": history_costs[-1],
                    "lag_7d": history_costs[-7] if len(history_costs) >= 7 else history_costs[0],
                    "rolling_7d": float(np.mean(history_costs[-7:])),
                    "storage_gb": storage_proj,
                }
            ]
        )
        y50 = max(0.01, float(model_p50.predict(row)[0]))
        y05 = max(0.01, min(y50, float(model_p05.predict(row)[0])))
        y95 = max(y50, float(model_p95.predict(row)[0]))
        history_costs.append(y50)
        p50_sum += y50
        p05_sum += y05
        p95_sum += y95
        daily_series.append(
            {
                "date": f_date.strftime("%Y-%m-%d"),
                "predicted_usd": round(y50, 4),
                "p05_usd": round(y05, 4),
                "p95_usd": round(y95, 4),
            }
        )

    # Algorithme de Right-Sizing Kubernetes (P95 * 1.20 sur le trafic normal)
    normal_tdf = tdf[tdf["is_anomaly"] == 0]
    curr_cpu = float(tdf["cpu_request_cores"].iloc[-1])
    curr_ram = float(tdf["ram_request_gib"].iloc[-1])
    opt_cpu = round(min(curr_cpu, float(np.percentile(normal_tdf["cpu_used_cores"], 95) * 1.20)), 3)
    opt_ram = round(min(curr_ram, float(np.percentile(normal_tdf["ram_used_gib"], 95) * 1.20)), 3)

    cpu_m_curr = int(round(curr_cpu * 1000))
    cpu_m_opt = max(100, int(round(opt_cpu * 1000)))
    ram_mi_curr = int(round(curr_ram * 1024))
    ram_mi_opt = max(128, int(round(opt_ram * 1024)))

    monthly_saving = max(
        0.0,
        (curr_cpu - cpu_m_opt / 1000.0) * UNIT_CPU_MONTH + (curr_ram - ram_mi_opt / 1024.0) * UNIT_RAM_MONTH,
    )
    budget_cap = TENANT_BUDGETS_USD.get(tenant_id, 15.0)
    idle_30d = float(daily["daily_idle_usd"].tail(30).sum())

    tofu_diff = (
        f"--- infra/opentofu/variables.tf (tenant={tenant_id})\n"
        f"- cpu_request = \"{cpu_m_curr}m\"\n"
        f"+ cpu_request = \"{cpu_m_opt}m\"\n"
        f"- ram_request = \"{ram_mi_curr}Mi\"\n"
        f"+ ram_request = \"{ram_mi_opt}Mi\""
    )

    return {
        "tenant_id": tenant_id,
        "horizon_days": horizon_days,
        "backtest_mape_pct": round(mape, 2),
        "monthly_budget_usd": budget_cap,
        "predicted_cost_usd": round(p50_sum, 2),
        "confidence_interval_90": [round(p05_sum, 2), round(p95_sum, 2)],
        "budget_overrun_risk": bool(p50_sum > budget_cap),
        "idle_waste_30d_usd": round(idle_30d, 2),
        "recommended_rightsizing": {
            "current_cpu_request": f"{cpu_m_curr}m",
            "recommended_cpu_request": f"{cpu_m_opt}m",
            "current_ram_request": f"{ram_mi_curr}Mi",
            "recommended_ram_request": f"{ram_mi_opt}Mi",
            "estimated_monthly_saving_usd": round(monthly_saving, 2),
            "opentofu_diff": tofu_diff,
        },
        "daily_forecast_sample": daily_series[:5],
        "daily_forecast": daily_series,
    }


def run_finops_forecast(csv_path: Path, horizon_days: int = 30) -> dict[str, Any]:
    df = pd.read_csv(csv_path)
    tenants = sorted(df["tenant_id"].unique().tolist())
    forecasts = {t: forecast_tenant_finops(df, t, horizon_days=horizon_days) for t in tenants}
    return {
        "horizon_days": horizon_days,
        "tenants": forecasts,
        "avg_backtest_mape_pct": round(
            float(np.mean([f["backtest_mape_pct"] for f in forecasts.values()])),
            2,
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Prevision FinOps J+30 & Right-Sizing K8s (CLIA-23).")
    parser.add_argument("--input-csv", type=Path, default=Path("data/generated/finops_metrics_60d.csv"))
    parser.add_argument("--output-json", type=Path, default=Path("data/generated/finops_forecast_j30.json"))
    args = parser.parse_args()

    result = run_finops_forecast(args.input_csv)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"[CLIA-23] Prevision J+30 generee (MAPE moyen={result['avg_backtest_mape_pct']}%)")


if __name__ == "__main__":
    main()
