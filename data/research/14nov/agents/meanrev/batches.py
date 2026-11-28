"""variant batches for m03_scan.py (found split only). Times: i = seconds after 09:15 (2700 = 10:00, 15300 = 13:30)."""
MID = dict(t0=2700, t1=15300)
ALL = dict(t0=900, t1=345 * 60)
RE25 = dict(kind="re", tau=300, z0=2.5, f=0.5)
RE20 = dict(kind="re", tau=300, z0=2.0, f=0.75)

BATCHES = {
    "batch1": {
        "n_re300_25_mid_h900": dict(RE25, **MID, hold=900),
        "n_re300_25_mid_h1800": dict(RE25, **MID, hold=1800),
        "n_re300_25_mid_tp1": dict(RE25, **MID, hold=1800, tp_k=1.0),
        "n_re300_25_mid_h600": dict(RE25, **MID, hold=600),
        "n_re300_25_mid_sl10": dict(RE25, **MID, hold=900, sl=0.10),
        "n_re300_25_all_h900": dict(RE25, **ALL, hold=900),
        "n_re300_20_mid_h900": dict(RE20, **MID, hold=900),
        "n_re300_20_all_h900": dict(RE20, **ALL, hold=900),
        "n_re600_25_mid_h1800": dict(kind="re", tau=600, z0=2.5, f=0.5, **MID, hold=1800),
        "n_ex600_20_mid_h1800": dict(kind="ex", tau=600, z0=2.0, **MID, hold=1800),
        "n_union_mid_h900": dict(kind=["re", "ex"], tau=300, z0=2.5, f=0.5, tau_ex=600, z0_ex=2.0, **MID, hold=900),
        "x_re300_20_h300": dict(RE20, norm=False, exp=dict(t0=900, t1=325 * 60, hold=300)),
        "x_re300_20_h600": dict(RE20, norm=False, exp=dict(t0=900, t1=325 * 60, hold=600)),
    },
}

B = dict(RE25, **MID, hold=1800)
EX = dict(kind="ex", tau=600, z0=2.0, **MID, hold=1800)
BATCHES["batch2"] = {
    "n_re300_225_mid_h1800": dict(B, z0=2.25),
    "n_re300_275_mid_h1800": dict(B, z0=2.75),
    "n_re300_25f4_mid_h1800": dict(B, f=0.4),
    "n_re300_25f6_mid_h1800": dict(B, f=0.6),
    "n_re240_25_mid_h1800": dict(B, tau=240),
    "n_re420_25_mid_h1800": dict(B, tau=420),
    "n_re300_25_mid_h1200": dict(B, hold=1200),
    "n_re300_25_mid_h2700": dict(B, hold=2700),
    "n_re300_25_mid_h1800_notrail": dict(B, trail=1000.0),
    "n_re300_25_0945_1400_h1800": dict(B, t0=1800, t1=17100),
    "n_union_mid_h1800": dict(kind=["re", "ex"], tau=300, z0=2.5, f=0.5, tau_ex=600, z0_ex=2.0, **MID, hold=1800),
    "n_union_1000_1400_h1800": dict(kind=["re", "ex"], tau=300, z0=2.5, f=0.5, tau_ex=600, z0_ex=2.0, t0=2700, t1=17100, hold=1800),
    "n_ex600_225_mid_h1800": dict(EX, z0=2.25),
    "n_ex450_20_mid_h1800": dict(EX, tau=450),
}
