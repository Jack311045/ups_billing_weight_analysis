import numpy as np
import matplotlib.pyplot as plt

from src.config import WEIGHT_BANDS


## ── actual weight + delta_w histograms ────────────────────────
def plot_remaining_distributions(full):
    if "delta_w" not in full.columns:
        full["delta_w"] = full["ent_w"] - full["weight"]

    plt.figure()
    plt.hist(full["weight"], bins=30)
    plt.xlabel("Actual Weight (kg)")
    plt.ylabel("Frequency")
    plt.title("Distribution of Actual Weight (Remaining Packages)")
    plt.tight_layout()
    plt.show()

    plt.figure()
    plt.hist(full["delta_w"], bins=30)
    plt.xlabel("Billed − Actual Weight (kg)")
    plt.ylabel("Frequency")
    plt.title("Distribution of Weight Difference (Remaining Packages)")
    plt.axvline(0, linestyle="--")
    plt.tight_layout()
    plt.show()


## ── % parcels altered by weight bin ───────────────────────────
def plot_weight_bin_pct(dist_df):
    plt.figure()
    plt.bar(dist_df.index.astype(str), dist_df["pct_changed"])
    plt.xticks(rotation=45)
    plt.ylabel("UPS-changed parcels (%)")
    plt.xlabel("Actual weight bin (kg)")
    plt.title("Share of parcels whose billed weight was altered by UPS\n(per 2 kg bin)")
    plt.tight_layout()
    plt.show()


## ── weight-band delta histograms ──────────────────────────────
def plot_weight_band_histograms(band_dfs):
    for band in WEIGHT_BANDS:
        label = band["label"]
        df_band = band_dfs.get(label)
        if df_band is None or df_band.empty:
            continue

        plt.figure()
        plt.hist(df_band["delta_w"], bins=20)
        plt.axvline(0, linestyle="--")
        plt.xlabel("Billed − Actual Weight (kg)")
        plt.ylabel("Frequency")
        plt.title(f"Δ Weight Distribution • {label} Band")
        plt.tight_layout()
        plt.show()
