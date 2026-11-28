"""s07: the scenario cells that came out of s05/s06 as candidates, tested where it counts: in the LIVE ACCOUNT, the
book added BEHIND the five c20 books and admitted only inside its scenario. The c20 books are never filtered.
Baseline: the live account as it trades today (+935.5 %). The random-entry control's best cell is run too, as a
yardstick of what a scenario picked from this table does by chance."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import pandas as pd

lab = C.lab
pd.set_option("display.width", 280); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
OUT = r"D:\ApexOptions\data\research\16nov\agents\a14_gen2"


def cell(*names):
    fs = [C.SCEN[n][1] for n in names]
    return lambda w, t: all(f(w) for f in fs)


TESTS = [
    ("n02_ctl_mr", "rm_on"), ("n02_ctl_mr", "day_range"), ("n02_ctl_mr", "rm_on+day_range"), ("n02_ctl_mr", "vol_calm"),
    ("n02_ctl_mr", "rv_low"), ("n02_ctl_mr", "t_late"), ("n02_ctl_mr", "sd_decay"), ("n02_ctl_mr", "vix_low"),
    ("n02_ctl_mr", "rm_off"), ("n02_ctl_mr", "day_trend"),
    ("n02_relax", "rm_on"), ("n02_relax", "t_late"), ("n02_relax", "rg_quiet"),
    ("p02_top1", "exp"), ("p02_top1", "vol_calm"), ("p02_top1", "rv_low"), ("p02_top1", "rg_moving"),
    ("premium_momentum", "rm_on"), ("premium_momentum", "rs_lt1"),
    ("futures_only", "t_late"), ("p02_ctl_mom", "t_late"), ("p05_adaptive", "t_early"),
    ("apex_edge", "vwap_with"), ("apex_edge", "sd_decay"),
    ("n06_lead", "day_range"), ("n06_lead", "exp"),
    ("s01_ctl_cash", "pos_low"), ("s01_ctl_cash", "exp"),
    ("m1.5_s0.6", "rs_lt1"), ("m2.0_s0.5_novol", "rs_lt1"),
    ("random_entry", "vol_expand"), ("random_entry", "rg_moving"), ("random_entry", "l30_trend"),
]
rows = []
for book, sc in TESTS:
    r = C.row(C.acct(book, cell(*sc.split("+"))), book=book)
    by = r.pop("by_day")
    rows.append(dict({"book": book, "scenario": sc}, **r, **{k[5:]: v for k, v in by.items()}))
    print(book, sc, r["diff"], r["better"], r["worse"], flush=True)
t = pd.DataFrame(rows)
t.to_csv(OUT + r"\o_admit_cells.csv", index=False)
print(t.to_string(index=False))
