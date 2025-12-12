from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Tuple

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "date",
    "income",
    "c1",
    "c2",
    "btcCourseInUsd",
    "power",
    "maintenanceByGmt",
    "toAddress",
]

_COL_RENAMES: Dict[str, str] = {
    "c1+c2 in GMT": "c1_c2_in_gmt",
    "c1 in USD": "c1_usd",
    "c2 in USD": "c2_usd",
    "btcCourseInUsd": "btc_usd",
    "maintenanceByGmt": "maintenance_by_gmt",
    "toAddress": "to_address",
    "discountByMaintenanceInGmt": "discount_gmt_maintenance",
    "dailyMaintenanceDiscount": "discount_daily_maintenance",
    "levelDiscount": "discount_level",
    "rewardDistributionDiscount": "discount_reward_distribution",
    "reinvestmentInPowerNftStatusExecuted": "reinvest_power_nft_executed",
    "reinvestmentInToken": "reinvest_token",
}

DISCOUNT_COLS_INTERNAL = [
    "discount_gmt_maintenance",
    "discount_daily_maintenance",
    "discount_level",
    "discount_reward_distribution",
]


@dataclass(frozen=True)
class DataQualityReport:
    missing_required: Tuple[str, ...]
    coerced_numeric_nans: Dict[str, int]


def _coerce_numeric(df: pd.DataFrame, cols: Iterable[str]) -> Dict[str, int]:
    nans: Dict[str, int] = {}
    for c in cols:
        if c in df.columns:
            before = int(df[c].isna().sum())
            df[c] = pd.to_numeric(df[c], errors="coerce")
            after = int(df[c].isna().sum())
            nans[c] = int(after - before)
    return nans


def load_and_prepare(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, DataQualityReport]:
    df = raw_df.copy()

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    dq = DataQualityReport(missing_required=tuple(missing), coerced_numeric_nans={})
    if missing:
        return df, dq

    df = df.rename(columns=_COL_RENAMES)

    df["date"] = pd.to_datetime(df["date"], utc=True, errors="coerce")
    df["day"] = df["date"].dt.date

    if "to_address" in df.columns:
        df["to_address"] = df["to_address"].fillna("Unassigned")

    numeric_cols = [
        "income",
        "c1",
        "c2",
        "btc_usd",
        "power",
        "gmtPrice",
        "c1_c2_in_gmt",
        "c1_usd",
        "c2_usd",
        "nfts",
    ] + DISCOUNT_COLS_INTERNAL
    dq_nans = _coerce_numeric(df, numeric_cols)
    dq = DataQualityReport(missing_required=dq.missing_required, coerced_numeric_nans=dq_nans)

    for bcol in ["maintenance_by_gmt", "reinvest_token", "reinvest_power_nft_executed"]:
        if bcol in df.columns and df[bcol].dtype != bool:
            df[bcol] = df[bcol].astype(str).str.lower().isin(["true", "1", "yes", "y"])

    # Correct accounting
    df["gross_btc"] = df["income"]
    df["cost_btc"] = df["c1"] + df["c2"]
    df["net_btc"] = df["gross_btc"] - df["cost_btc"]

    # USD conversions
    if "c1_usd" in df.columns and "c2_usd" in df.columns and df[["c1_usd", "c2_usd"]].notna().any().any():
        df["cost_usd"] = df["c1_usd"].fillna(0) + df["c2_usd"].fillna(0)
        df["gross_usd"] = df["gross_btc"] * df["btc_usd"]
        df["net_usd"] = df["gross_usd"] - df["cost_usd"]
        df["usd_cost_recon_delta"] = df["cost_usd"] - (df["cost_btc"] * df["btc_usd"])
    else:
        df["gross_usd"] = df["gross_btc"] * df["btc_usd"]
        df["cost_usd"] = df["cost_btc"] * df["btc_usd"]
        df["net_usd"] = df["net_btc"] * df["btc_usd"]
        df["usd_cost_recon_delta"] = np.nan

    # Efficiency
    df["net_usd_per_th"] = np.where(df["power"] > 0, df["net_usd"] / df["power"], np.nan)
    df["cost_usd_per_th"] = np.where(df["power"] > 0, df["cost_usd"] / df["power"], np.nan)

    # Discounts (explanatory only)
    for c in DISCOUNT_COLS_INTERNAL:
        if c not in df.columns:
            df[c] = 0.0
    df["discount_total"] = df[DISCOUNT_COLS_INTERNAL].sum(axis=1).clip(lower=0, upper=0.95)

    denom = (1.0 - df["discount_total"]).replace({0.0: np.nan})
    df["est_cost_nodiscount_btc"] = df["cost_btc"] / denom
    df["est_savings_btc"] = df["est_cost_nodiscount_btc"] - df["cost_btc"]
    df["est_savings_usd"] = df["est_savings_btc"] * df["btc_usd"]

    return df, dq


def summarize(df: pd.DataFrame) -> dict:
    if df.empty:
        return {}

    gross_usd = float(df["gross_usd"].sum())
    cost_usd = float(df["cost_usd"].sum())
    net_usd = float(df["net_usd"].sum())
    gross_btc = float(df["gross_btc"].sum())
    cost_btc = float(df["cost_btc"].sum())
    net_btc = float(df["net_btc"].sum())

    margin = float(net_usd / gross_usd) if gross_usd else np.nan

    days = int(df["day"].nunique())
    profitable_days = int((df.groupby("day")["net_usd"].sum() > 0).sum())

    return {
        "rows": int(len(df)),
        "days": days,
        "date_min": str(df["day"].min()),
        "date_max": str(df["day"].max()),
        "gross_usd": gross_usd,
        "cost_usd": cost_usd,
        "net_usd": net_usd,
        "gross_btc": gross_btc,
        "cost_btc": cost_btc,
        "net_btc": net_btc,
        "margin": margin,
        "profitable_days": profitable_days,
        "avg_discount": float(df["discount_total"].mean()),
        "est_savings_usd": float(df["est_savings_usd"].sum(skipna=True)),
        "usd_cost_recon_abs": float(df["usd_cost_recon_delta"].abs().sum(skipna=True)),
    }
