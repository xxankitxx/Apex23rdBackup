"""scan 3 (found, expiry): the momentum generator through arena.run_day (second-exact): exits, gate and scales."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
import pandas as pd
import xlab
from gen_mom import make, W_EXIT

A = ((10, 0.3),)
U = ((5, 0.3), (10, 0.3), (20, 0.45))
V = {
    "A_W": make(A),
    "A_W_tr30": make(A, exits=dict(W_EXIT, trail=30.0)),
    "A_W_tr60": make(A, exits=dict(W_EXIT, trail=60.0)),
    "A_W_sl20": make(A, exits=dict(W_EXIT, sl=0.20)),
    "A_W_sl40": make(A, exits=dict(W_EXIT, sl=0.40)),
    "A_W_h900": make(A, exits=dict(W_EXIT, hold=900)),
    "A_W_h2700": make(A, exits=dict(W_EXIT, hold=2700)),
    "A_W_tp50": make(A, exits=dict(W_EXIT, tp=0.5)),
    "A_W_nofloor": make(A, exits=dict(W_EXIT, floor=None)),
    "A_W_noptrail": make(A, exits=dict(W_EXIT, ptrail=False)),
    "A_E": make(A, exits={}),
    "A_W_rv08": make(A, rvmin=0.8),
    "A_W_rv12": make(A, rvmin=1.2),
    "A_W_norv": make(A, rvmin=None),
    "U_W": make(U),
    "U_W_norv": make(U, rvmin=None),
    "U_W_rv08": make(U, rvmin=0.8),
}
out = xlab.evaluate_many(V, "found", note="scan3: gen_mom variants through arena.run_day, found split, expiry days",
                         save_trades=xlab.OUT + r"\scan3_found_trades.parquet")
xlab.show(out)
