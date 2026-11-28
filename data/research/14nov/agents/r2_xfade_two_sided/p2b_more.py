"""pass 2b (FOUND only): the fade book made bigger / sturdier from the same labels: the break fade plus the
confirmation fade as a second chance, and the day-type gauge as a switch that stands the fade down on trend days.
Every variant recorded."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import xlib as XL
import arena

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = "r2_xfade_two_sided"; SP = "found"
E = pd.read_parquet(os.path.join(HERE, f"ev_{SP}_iv.parquet")).set_index("eid")
L = pd.read_parquet(os.path.join(HERE, f"lab_{SP}.parquet"))
REF = pd.read_parquet(os.path.join(HERE, f"ref_{SP}.parquet"))
C = arena.champion_trades()
ND = XL.norm_days(SP)
XN = E[(~E.exp) & E.xday]
RES = []


def run(name, parts, note):
    """parts: list of (event mask, label) -> candidate trades (union, one position at a time)."""
    ks = []
    for m, lb in parts:
        ks.append(pd.DataFrame({"eid": XN.index[m.to_numpy()], "lab": lb}))
    k = pd.concat(ks, ignore_index=True)
    T = XL.account(k.merge(L, on=["eid", "lab"], how="inner"))
    r = XL.score(T, ND, C, name, SP, "normal")
    Rt = REF[REF.day.isin(ND)]; Ct = C[C.day.isin(ND)]
    base = arena.pool(Ct, Rt)
    both = arena.pool(base, T)
    r["cref_gain"] = round(arena.stats(both, ND)["day_sum"] - arena.stats(base, ND)["day_sum"], 1)
    r["tag_pt"] = T.groupby("lab").ret.mean().round(2).to_dict(); r["tag_n"] = T.lab.value_counts().to_dict()
    RES.append(r)
    arena.record(THEME, name, pd.DataFrame([{k_: v for k_, v in r.items() if k_ not in ("tag_pt", "tag_n")}]), note)


ALL = pd.Series(True, index=XN.index)
ER, RT = float(XN.er3600.quantile(0.75)), float(XN.R.quantile(0.6))
trend = (XN.er3600 >= ER) & (XN.R >= RT)
run("U_fx0_cbr", [(ALL, "fx0"), (ALL, "cbr")], "break fade (xfade ladder) + confirmation fade (reversion ladder) as a second chance")
run("U_fx120_cbr120", [(ALL, "fx120"), (ALL, "cbr120")], "as U_fx0_cbr, every entry 120 s late (robustness)")
run("U_fr0_cbr", [(ALL, "fr0"), (ALL, "cbr")], "break fade + confirmation fade, both on the reversion ladder")
run("Gsw_er0.75_R0.6_fadeonly", [(~trend, "fx0")], f"gauge switch: no fade on trend days (er3600 >= {ER:.3f}, R >= {RT:.2f})")
run("Gsw_er0.75_R0.6_fadeonly_d120", [(~trend, "fx120")], "as above, 120 s late (robustness)")
run("Gsw_er0.75_R0.6_U", [(~trend, "fx0"), (~trend, "cbr")], "gauge switch on the union book")
rep = pd.DataFrame(RES)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(rep[["idea", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "pooled_gain", "cref_gain", "tag_pt", "tag_n"]].to_string(index=False))
rep.to_csv(os.path.join(HERE, "p2b_found.csv"), index=False)
