from pathlib import Path

## file paths — point these to wherever you put the raw data
DATA_FILE = Path("data/UPS账单尺寸反馈0723.xlsx")
OUTPUT_FILE = Path("output/df_final_masked.xlsx")

## sheet names in the xlsx
BILL_SHEET = "账单明细"
SIZE_SHEET = "买单尺寸"

## column rename maps (mangled Chinese headers → English)
BILL_RENAME = {
    "T_r_a_c_k_i_n_g_ _N_u_m_b_e_r": "tr_num",
    "E_n_t_e_r_e_d_ _W_e_i_g_h_t": "ent_w",
    "B_i_l_l_e_d_ _W_e_i_g_h_t": "bil_w",
    "P_a_c_k_a_g_e_ _D_i_m_e_n_s_i_o_n_s": "pac_dim",
    "D_e_t_a_i_l_ _K_e_y_e_d_ _D_i_m": "det_dim",
}
BILL_COLS = ["tr_num", "ent_w", "bil_w", "pac_dim", "det_dim"]

SIZE_RENAME = {
    "运_单_号": "tr_num",
    "系_统_尺_寸": "length",
    "U_n_n_a_m_e_d_:_ _2": "width",
    "U_n_n_a_m_e_d_:_ _3": "height",
    "U_n_n_a_m_e_d_:_ _4": "weight",
}
SIZE_COLS = ["tr_num", "length", "width", "height", "weight"]

## volumetric weight divisor (L×W×H / 250)
VOL_DIVISOR = 250

## weight bin step size for distribution plots (kg)
WEIGHT_BIN_STEP = 2

## weight bands for detailed comparison
WEIGHT_BANDS = [
    {"label": "60–70 kg", "low": 60, "high": 70},
    {"label": "80–90 kg", "low": 80, "high": 90},
]
