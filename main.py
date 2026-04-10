import pandas as pd

from src.config import OUTPUT_FILE
from src.load_data import load_and_merge, classify_masks, iterative_filter
from src.analysis import (
    run_delta_weight_stats,
    run_weight_band_comparison,
    run_weight_bin_distribution,
    run_decimal_analysis,
)
from src.visualize import (
    plot_remaining_distributions,
    plot_weight_bin_pct,
    plot_weight_band_histograms,
)


def main():
    ## ── 1. load and merge both sheets ─────────────────────────
    print("Loading data...")
    final_df = load_and_merge()

    ## ── 2. classify every row into a mask rule ────────────────
    print("\n" + "=" * 60)
    print("MASK CLASSIFICATION")
    print("=" * 60)
    final_df = classify_masks(final_df)

    ## save classified output
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    final_df.to_excel(OUTPUT_FILE, index=False)
    print(f"\nSaved classified data → {OUTPUT_FILE}")

    ## ── 3. iterative filtering to isolate UPS-altered rows ────
    print("\n" + "=" * 60)
    print("ITERATIVE FILTERING")
    print("=" * 60)
    full, orig = iterative_filter(final_df)

    ## ── 4. delta-weight analysis on remaining parcels ─────────
    print("\n" + "=" * 60)
    print("REMAINING PARCEL ANALYSIS")
    print("=" * 60)
    full = run_delta_weight_stats(full)
    plot_remaining_distributions(full)

    ## ── 5. weight-bin distribution ────────────────────────────
    print("\n" + "=" * 60)
    print("WEIGHT-BIN DISTRIBUTION")
    print("=" * 60)
    dist_df = run_weight_bin_distribution(full, orig)
    plot_weight_bin_pct(dist_df)

    ## ── 6. weight-band comparison ─────────────────────────────
    print("\n" + "=" * 60)
    print("WEIGHT-BAND COMPARISON")
    print("=" * 60)
    band_dfs = run_weight_band_comparison(full)
    plot_weight_band_histograms(band_dfs)

    ## ── 7. decimal entered-weight analysis ────────────────────
    print("\n" + "=" * 60)
    print("DECIMAL ENTERED-WEIGHT ANALYSIS")
    print("=" * 60)
    run_decimal_analysis(full)

    print("\n✓ Analysis complete.")


if __name__ == "__main__":
    main()
