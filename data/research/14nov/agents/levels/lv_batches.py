"""levels: variant batches for lv_scan.py. Times: i = seconds after 09:15 (2700 = 10:00, 16200 = 13:45)."""
PDX = ("pdh", "pdl", "p5h", "p5l")
ALL = ("pdh", "pdl", "p5h", "p5l", "pdc", "open", "r100")
H30 = dict(hold=1800)

BATCHES = {
    "batch1": {
        "rej_pdx": dict(kind="REJ", lv=PDX),
        "rej_pdx_first": dict(kind="REJ", lv=PDX, first=True),
        "rej_pdx_d04": dict(kind="REJ", lv=PDX, dmin=0.4),
        "rej_r100": dict(kind="REJ", lv=("r100",)),
        "rej_r100_d04": dict(kind="REJ", lv=("r100",), dmin=0.4),
        "rej_pdc_open": dict(kind="REJ", lv=("pdc", "open")),
        "rej_all_late": dict(kind="REJ", lv=ALL, t0=16200),
        "rej_r50r100": dict(kind="REJ", lv=("r100", "r50")),
        "fail_pdx": dict(kind="FAIL", lv=PDX),
        "fail_all": dict(kind="FAIL", lv=ALL),
        "hf_pdx": dict(kind="HF", lv=PDX),
        "hf_pdc": dict(kind="HF", lv=("pdc",)),
        "hf_all": dict(kind="HF", lv=ALL),
        "hf_all_mid": dict(kind="HF", lv=ALL, t0=2700, t1=10800),
        "hw_pdx": dict(kind="HW", lv=PDX),
        "hw_all": dict(kind="HW", lv=ALL),
        "anc_open_05": dict(kind="ANC", anchor="open", z=0.5),
        "anc_open_075": dict(kind="ANC", anchor="open", z=0.75),
        "anc_open_10": dict(kind="ANC", anchor="open", z=1.0),
        "anc_pdc_075": dict(kind="ANC", anchor="pdc", z=0.75),
        "anc_pdc_10": dict(kind="ANC", anchor="pdc", z=1.0),
        "fade_pdx": dict(kind=["REJ", "FAIL", "HF"], lv=PDX),
        "fade_all": dict(kind=["REJ", "FAIL", "HF"], lv=ALL),
        "rej_pdx_h30": dict(kind="REJ", lv=PDX, exits=H30),
        "hf_all_h30": dict(kind="HF", lv=ALL, exits=H30),
        "anc_open_075_h30": dict(kind="ANC", anchor="open", z=0.75, exits=H30),
    },
}

MID = dict(t0=2700, t1=10800)
HFM = dict(kind="HF", lv=ALL, days="normal", **MID)
ANC = dict(kind="ANC", anchor="open", z=0.5, days="normal")
HWX = dict(kind="HW", lv=ALL, days="expiry")
BATCHES["batch2"] = {
    "hf_mid_h180": dict(HFM, h=180),
    "hf_mid_h600": dict(HFM, h=600),
    "hf_mid_p8": dict(HFM, pmax=8.0),
    "hf_mid_p20": dict(HFM, pmax=20.0),
    "hf_0945_1215": dict(HFM, t0=1800),
    "hf_1000_1300": dict(HFM, t1=13500),
    "hf_0920_1215": dict(HFM, t0=300),
    "hf_mid_pdxpdc": dict(HFM, lv=PDX + ("pdc",)),
    "hf_mid_r100": dict(HFM, lv=("r100",)),
    "hf_mid_open": dict(HFM, lv=("open",)),
    "hf_mid_h30": dict(HFM, exits=dict(hold=1800)),
    "hf_mid_tp30": dict(HFM, exits=dict(tp=0.30)),
    "hf_mid_first": dict(HFM, first=True),
    "hf_mid_away15": dict(HFM, away=15.0),
    "anc_open_04": dict(ANC, z=0.4),
    "anc_open_06": dict(ANC, z=0.6),
    "anc_open_05_t0945": dict(ANC, t0=1800),
    "anc_open_05_t1215": dict(ANC, t1=10800),
    "anc_open_05_h45": dict(ANC, exits=dict(hold=2700)),
    "u_hfmid_anc05": dict(parts=[HFM, ANC]),
    "hw_x_h120": dict(HWX, h=120),
    "hw_x_h600": dict(HWX, h=600),
    "hw_x_p8": dict(HWX, pmax=8.0),
    "hw_x_p20": dict(HWX, pmax=20.0),
    "hw_x_pdxpdc": dict(HWX, lv=PDX + ("pdc",)),
    "hw_x_r100": dict(HWX, lv=("r100",)),
    "hw_x_open": dict(HWX, lv=("open",)),
    "hw_x_t1300": dict(HWX, t1=13500),
    "hw_x_t1100": dict(HWX, t0=6300),
    "hw_x_first": dict(HWX, first=True),
}

F1 = dict(HFM, exits=dict(hold=1800))                    # break-and-hold fade, 10:00-12:15, hold 30 min
F2 = dict(HWX, lv=("r100",))                              # expiry: break-and-hold follow at round hundreds
WALLS = ("cwall", "pwall")
BATCHES["batch3"] = {
    "f1_hold20": dict(HFM, exits=dict(hold=1200)),
    "f1_hold45": dict(HFM, exits=dict(hold=2700)),
    "f1_0945": dict(F1, t0=1800),
    "f1_p8": dict(F1, pmax=8.0),
    "f1_hh600": dict(F1, h=600),
    "f1_hh180": dict(F1, h=180),
    "f1_allday": dict(F1, t0=300, t1=20700),
    "f1_1000_1300": dict(F1, t1=13500),
    "f2_h120": dict(F2, h=120),
    "f2_h600": dict(F2, h=600),
    "f2_p8": dict(F2, pmax=8.0),
    "f2_p20": dict(F2, pmax=20.0),
    "f2_r50r100": dict(F2, lv=("r100", "r50")),
    "wall_hw_x": dict(HWX, lv=WALLS),
    "wall_hf_n": dict(F1, lv=WALLS),
    "wall_rej_n": dict(kind="REJ", lv=WALLS, days="normal"),
    "u_f1_anc": dict(parts=[F1, dict(ANC, exits=dict(hold=2700))]),
}

# after the finals (round-2 groundwork, FOUND only): the open-anchored stretch fade was the one part that held on judged
A45 = dict(ANC, exits=dict(hold=2700))
BATCHES["batch4"] = {
    "anc45_z04": dict(A45, z=0.4),
    "anc45_z06": dict(A45, z=0.6),
    "anc45_z075": dict(A45, z=0.75),
    "anc45_z05_t0945": dict(A45, t0=1800),
    "anc30_z05": dict(ANC, exits=dict(hold=1800)),
    "anc45_ladder": dict(parts=[dict(A45, z=0.5), dict(A45, z=0.75), dict(A45, z=1.0)]),
    "anc45_pdc_z05": dict(A45, anchor="pdc"),
}
