"""pass 6 (FOUND labels only): sequential one-position simulation of timing x side rules on the real-IV label table
(each label row IS arena.run_day's single trade from flat at 60 m + 59, so chaining them with the 60-s cooldown
reproduces the arena account for minute-aligned signals), pooled with the cached champion via arena.pool/stats."""
import os, sys, itertools, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import arena
pd.set_option("display.width", 250)
A = pd.read_parquet(os.path.join(HERE, "screen_found.parquet"))
L = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\auditor\labels_realiv.parquet")
L = L[L.split == "found"]
IO = L.pivot_table(index=["day", "minute"], columns="side", values="i_out").reset_index().rename(columns={"CE": "io_CE", "PE": "io_PE"})
A = A.merge(IO, on=["day", "minute"], how="left").sort_values(["day", "minute"]).reset_index(drop=True)
C = arena.champion_trades()
DAYS = {typ: sorted(A[A.typ == typ].day.unique()) for typ in ("normal", "expiry")}


def run(mask, side, typ, state=True):
    S = A[(A.typ == typ)]
    on = mask(S).fillna(False).to_numpy() & (np.nan_to_num(side(S).to_numpy()) != 0)
    sd = np.nan_to_num(side(S).to_numpy())
    if not state:
        same = np.r_[False, S.day.to_numpy()[1:] == S.day.to_numpy()[:-1]]
        on = on & ~(np.r_[False, on[:-1]] & same)
    out = []
    day = S.day.to_numpy(); mi = S.minute.to_numpy(); ce = S.CE.to_numpy(); pe = S.PE.to_numpy(); ioc = S.io_CE.to_numpy(); iop = S.io_PE.to_numpy()
    free_day, free = None, -1
    for k in np.flatnonzero(on):
        i = 60 * mi[k] + 59
        if day[k] != free_day:
            free_day, free = day[k], -1
        if i < free:
            continue
        r, io = (ce[k], ioc[k]) if sd[k] > 0 else (pe[k], iop[k])
        if not np.isfinite(r):
            continue
        out.append(dict(day=day[k], i_in=i + 1, i_out=int(io), ret=r, side="CE" if sd[k] > 0 else "PE"))
        free = int(io) + 60
    return pd.DataFrame(out)


def score(T, typ):
    dd = DAYS[typ]
    s = arena.stats(T, dd)
    Ct = C[C.day.isin(dd)]
    sb = arena.stats(arena.pool(Ct, T) if len(T) else Ct, dd); sc = arena.stats(Ct, dd)
    return dict(trades=s.get("trades", 0), per_day=s.get("per_day"), winners=s.get("winners"), per_trade=s.get("per_trade"), day_sum=s.get("day_sum"),
                t=s.get("t"), days_up=s.get("days_up"), pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1), champ=sc.get("day_sum"))


SIDE = {"fade20": lambda d: d.fade20, "follow20": lambda d: -d.fade20, "fade60": lambda d: d.fade60, "skew_rel": lambda d: np.sign(d.skew_rel),
        "ivgap_rel": lambda d: np.sign(d.ivgap_rel), "ivgap_atm_rel": lambda d: np.sign(d.ivgap_atm_rel), "vwap_fade": lambda d: -np.sign(d.vwap_d),
        "sis_lead": lambda d: np.sign(d.sis_lead5)}
TIM = {}
for e in (0.25, 0.3, 0.35, 0.4):
    TIM[f"er>={e}"] = (lambda e: lambda d: d.er20 >= e)(e)
for s in (0.3, 0.4, 0.5):
    TIM[f"st20>={s}"] = (lambda s: lambda d: d.stretch20 >= s)(s)
for e, s in ((0.3, 0.4), (0.25, 0.3)):
    TIM[f"er>={e}|st20>={s}"] = (lambda e, s: lambda d: (d.er20 >= e) | (d.stretch20 >= s))(e, s)
TIM["er>=0.3&m60-300"] = lambda d: (d.er20 >= 0.3) & (d.minute >= 60) & (d.minute < 300)
TIM["every minute"] = lambda d: d.minute >= 0
rows = []
for typ in ("normal", "expiry"):
    for (tn, tm), (sn, sf) in itertools.product(TIM.items(), SIDE.items()):
        T = run(tm, sf, typ)
        rows.append(dict(typ=typ, timing=tn, side=sn, **score(T, typ)))
    # timing alone: coin = the side-averaged value at the SAME entries taken by a fade20 account (expected per trade)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "p6_simgrid_found.csv"), index=False)
for typ in ("normal", "expiry"):
    print(f"\n=== {typ} (found, labels): day_sum by timing x side (per_day in brackets) ===")
    X = R[R.typ == typ]
    print(X.pivot_table(index="timing", columns="side", values="day_sum").round(0).to_string())
    print(X.pivot_table(index="timing", columns="side", values="per_trade").round(2).to_string())
    print(X.pivot_table(index="timing", columns="side", values="per_day").round(2).to_string())
    print(X.pivot_table(index="timing", columns="side", values="pooled_gain").round(0).to_string())
print("variants", len(R))
