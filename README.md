# UPS Billing Weight Analysis

Analysis of how UPS billing weights differ from entered/actual package weights, and classification of the discrepancy rules.

## What This Does

- **Loads** a multi-sheet xlsx with billing details (账单明细) and package sizes (买单尺寸)
- **Merges** both sheets on tracking number, aggregating duplicate rows
- **Classifies** each parcel into one of 5 mask rules explaining how the entered weight was derived:
  - `mask_type = 1`: entered weight is 0
  - `mask_type = 2`: entered weight = actual weight ceiled to nearest 0.1 kg
  - `mask_type = 3`: entered weight = volumetric weight (L×W×H / 250) ceiled to whole kg
  - `mask_type = 4`: entered weight = actual weight ceiled to whole kg
  - `mask_type = 5`: remaining rows where entered weight has a decimal
  - `mask_type = 0`: unexplained — UPS altered the billed weight
- **Iteratively filters** out explained rows to isolate the truly UPS-altered parcels
- **Plots** weight distributions, per-bin % of altered parcels, and weight-band comparisons (60–70 kg, 80–90 kg)
- **Exports** the classified dataframe to xlsx

## Project Structure

```
ups-billing-weight-analysis/
├── main.py                 # runs the full pipeline
├── requirements.txt
├── .gitignore
├── data/                   # place your xlsx here (not tracked)
│   └── .gitkeep
├── output/                 # classified xlsx output goes here
│   └── .gitkeep
└── src/
    ├── __init__.py
    ├── config.py            # file paths, sheet names, column maps, thresholds
    ├── load_data.py         # sheet loading, merging, mask classification, filtering
    ├── analysis.py          # delta weight stats, weight-band comparison, decimal analysis
    └── visualize.py         # all matplotlib plots
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Place your data file in the `data/` folder:
   - `UPS账单尺寸反馈0723.xlsx` (multi-sheet xlsx with 账单明细 and 买单尺寸 sheets)

3. Run:
```bash
python main.py
```

## Data Format

The input xlsx has two sheets:

**账单明细 (Billing Details)**

| Original Header              | Renamed    |
|------------------------------|------------|
| Tracking Number              | `tr_num`   |
| Entered Weight               | `ent_w`    |
| Billed Weight                | `bil_w`    |
| Package Dimensions           | `pac_dim`  |
| Detail Keyed Dim             | `det_dim`  |

**买单尺寸 (Package Sizes)**

| Original Header              | Renamed    |
|------------------------------|------------|
| 运单号                       | `tr_num`   |
| 系统尺寸 (col 1)             | `length`   |
| (col 2)                     | `width`    |
| (col 3)                     | `height`   |
| (col 4)                     | `weight`   |

## Dependencies

- pandas, numpy, matplotlib, openpyxl
