import pandas as pd
import numpy as np

from src.config import WEIGHT_BANDS


## ── weight difference analysis on remaining parcels ───────────
def run_delta_weight_stats(full):
    if "delta_w" not in full.columns:
        full["delta_w"] = full["ent_w"] - full["weight"]

    print("\n=== Remaining parcels: delta_w summary ===")
    print(full["delta_w"].describe().round(2))
    return full


## ── weight-band comparison ────────────────────────────────────
def describe_band(df, label):
    s = pd.to_numeric(df["delta_w"], errors="coerce")
    desc = s.describe()
    return pd.Series({
        "band":   label,
        "count":  int(desc["count"]),
        "mean":   desc["mean"],
        "std":    desc["std"],
        "min":    desc["min"],
        "25%":    desc["25%"],
        "median": desc["50%"],
        "75%":    desc["75%"],
        "max":    desc["max"],
    })


def run_weight_band_comparison(full):
    if "delta_w" not in full.columns:
        full["delta_w"] = full["ent_w"] - full["weight"]

    band_dfs = {}
    band_descs = []
    for band in WEIGHT_BANDS:
        df_band = full[
            (full["weight"] >= band["low"]) & (full["weight"] < band["high"])
        ].copy()
        band_dfs[band["label"]] = df_band
        band_descs.append(describe_band(df_band, band["label"]))

    summary = pd.concat(band_descs, axis=1).T.set_index("band")
    print("\nWeight-difference summary by band (ent_w − weight):")
    print(summary)
    return band_dfs


## ── weight-bin distribution: % parcels altered by UPS ─────────
def run_weight_bin_distribution(full, orig, step=2):
    max_w = orig["weight"].max()
    bins  = np.arange(0, max_w + step, step)
    labels = [f"{int(b)}–{int(b + step)}" for b in bins[:-1]]

    orig = orig.copy()
    full = full.copy()
    orig["w_bin"] = pd.cut(orig["weight"], bins=bins, labels=labels, right=False)
    full["w_bin"] = pd.cut(full["weight"], bins=bins, labels=labels, right=False)

    orig_cnt = orig.groupby("w_bin").size()
    full_cnt = full.groupby("w_bin").size()

    dist_df = (
        pd.DataFrame({"orig_count": orig_cnt, "full_count": full_cnt})
          .fillna(0)
          .astype(int)
    )
    dist_df["pct_changed"] = np.where(
        dist_df["orig_count"] > 0,
        dist_df["full_count"] / dist_df["orig_count"] * 100,
        np.nan,
    )

    print("\n=== Weight-bin distribution ===")
    print(dist_df)
    return dist_df


## ── decimal entered-weight analysis ───────────────────────────
def run_decimal_analysis(full):
    mask_decimal_entw = (full["ent_w"] % 1) != 0
    num_decimal = mask_decimal_entw.sum()
    total_rows  = len(full)
    pct_decimal = num_decimal / total_rows * 100

    print(f"\nEntered-weight rows with decimals: {num_decimal} / {total_rows} "
          f"({pct_decimal:.2f} %)")

    integer_entw_df = full[~mask_decimal_entw].copy()
    print(f"Rows with integer ent_w: {len(integer_entw_df):,}")
    return integer_entw_df
