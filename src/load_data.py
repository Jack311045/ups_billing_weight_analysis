import pandas as pd
import numpy as np

from src.config import (
    DATA_FILE, BILL_SHEET, SIZE_SHEET,
    BILL_RENAME, BILL_COLS, SIZE_RENAME, SIZE_COLS,
    VOL_DIVISOR,
)


## flatten multi-level column headers into a single string
def flatten(midx):
    parts = [str(p) for p in midx if p and not pd.isna(p)]
    return "_".join(parts)


## aggregation helper: return first non-empty/non-zero value
def first_nonempty(series):
    for v in series:
        if pd.notna(v) and str(v).strip() not in ("", "0", "0.0"):
            return v
    return np.nan


## ── load billing sheet ────────────────────────────────────────
def load_bill_sheet():
    raw = pd.read_excel(DATA_FILE, sheet_name=BILL_SHEET)
    raw.columns = [flatten(c) for c in raw.columns]
    df = raw.rename(columns=BILL_RENAME)
    df_bill = df[BILL_COLS]

    ## aggregate duplicate tracking numbers
    agg_dict = {
        "ent_w":   "max",
        "bil_w":   "max",
        "pac_dim": first_nonempty,
        "det_dim": first_nonempty,
    }
    df_bill = df_bill.groupby("tr_num", as_index=False).agg(agg_dict)
    return df_bill


## ── load size sheet ───────────────────────────────────────────
def load_size_sheet():
    raw = pd.read_excel(DATA_FILE, sheet_name=SIZE_SHEET)
    raw.columns = [flatten(c) for c in raw.columns]
    df = raw.rename(columns=SIZE_RENAME)
    df_size = df[SIZE_COLS]
    df_size = df_size.iloc[1:, :]          # skip sub-header row
    return df_size


## ── merge both sheets on tracking number ──────────────────────
def load_and_merge():
    df_bill = load_bill_sheet()
    df_size = load_size_sheet()

    final_df = df_bill.merge(df_size, on="tr_num", how="inner")

    ## coerce numeric columns
    for col in ["ent_w", "weight"]:
        final_df[col] = pd.to_numeric(final_df[col], errors="coerce")

    print(f"Merged rows: {len(final_df):,}")
    print(final_df.head())
    return final_df


## ── parse L×W×H from det_dim string ──────────────────────────
def parse_dimensions(series):
    dims = (
        series
          .fillna("")
          .str.strip()
          .str.lower()
          .str.extract(r'(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)')
          .astype(float)
          .rename(columns={0: "len_dim", 1: "wid_dim", 2: "hei_dim"})
    )
    return dims


## ── classify each parcel row into a mask rule ─────────────────
##
##   mask_type meanings:
##     0 = unclassified (UPS altered weight — unexplained)
##     1 = ent_w == 0
##     2 = ent_w == ceil(weight, 0.1 kg)
##     3 = ent_w == ceil(L×W×H / 250)   (volumetric weight)
##     4 = ent_w == ceil(weight)          (whole-kg rounding)
##     5 = remaining rows where ent_w has a decimal
##
def classify_masks(final_df):
    final_df = final_df.copy()
    final_df["mask_type"] = 0

    ## Rule 1: ent_w == 0
    mask_1 = final_df["ent_w"] == 0
    final_df.loc[mask_1, "mask_type"] = 1

    ## Rule 2: ent_w == weight ceiled to nearest 0.1 kg
    weight_ceil_0_1 = np.ceil(final_df["weight"] * 10) / 10
    mask_2 = (final_df["mask_type"] == 0) & (final_df["ent_w"] == weight_ceil_0_1)
    final_df.loc[mask_2, "mask_type"] = 2

    ## Rule 3: ent_w == volumetric weight ceiled to whole kg
    dims = parse_dimensions(final_df["det_dim"])
    final_df = pd.concat([final_df, dims], axis=1)

    dims_cols = ["len_dim", "wid_dim", "hei_dim"]
    final_df["vol_w"] = final_df[dims_cols].prod(axis=1) / VOL_DIVISOR
    final_df["vol_w_ceil"] = np.ceil(final_df["vol_w"])

    mask_3 = (final_df["mask_type"] == 0) & (final_df["ent_w"] == final_df["vol_w_ceil"])
    final_df.loc[mask_3, "mask_type"] = 3

    ## Rule 4: ent_w == weight ceiled to whole kg
    weight_ceil_int = np.ceil(final_df["weight"])
    mask_4 = (final_df["mask_type"] == 0) & (final_df["ent_w"] == weight_ceil_int)
    final_df.loc[mask_4, "mask_type"] = 4

    ## Rule 5: remaining rows where ent_w has a decimal
    mask_5 = (final_df["mask_type"] == 0) & ((final_df["ent_w"] % 1) != 0)
    final_df.loc[mask_5, "mask_type"] = 5

    print("\n=== Mask type distribution ===")
    print(final_df["mask_type"].value_counts().sort_index())

    return final_df


## ── iterative filtering to isolate UPS-altered parcels ────────
##
##   progressively removes rows that match known rules,
##   returning (full, orig) where:
##     full = rows that couldn't be explained
##     orig = copy of the merged df before filtering
##
def iterative_filter(final_df):
    orig = final_df.copy()

    ## step 1: remove ent_w == 0 and ent_w == ceil(weight, 0.1)
    weight_ceil = np.ceil(final_df["weight"] * 10) / 10
    mask_zero    = final_df["ent_w"] == 0
    mask_matched = weight_ceil == final_df["ent_w"]

    full = final_df[~(mask_zero | mask_matched)].copy()
    print(f"\nAfter removing zero + ceil-0.1 matches: {len(full):,}")

    ## step 2: parse dims and remove volumetric-weight matches
    dims = parse_dimensions(full["det_dim"])
    full = pd.concat([full, dims], axis=1)

    dims_cols = ["len_dim", "wid_dim", "hei_dim"]
    full["vol_w"] = full[dims_cols].prod(axis=1) / VOL_DIVISOR
    full["vol_w_ceil"] = np.ceil(full["vol_w"])

    mask_vol_billed = full["ent_w"] == full["vol_w_ceil"]
    print(f"Volumetric-weight matches removed: {mask_vol_billed.sum():,}")
    full = full[~mask_vol_billed].copy()

    ## step 3: remove whole-kg ceiling matches
    weight_ceil_int = np.ceil(full["weight"])
    mask_ceil = weight_ceil_int == full["ent_w"]
    print(f"Whole-kg ceiling matches removed: {mask_ceil.sum():,}")
    full = full[~mask_ceil].copy()

    print(f"Remaining unexplained rows: {len(full):,}")
    return full, orig
