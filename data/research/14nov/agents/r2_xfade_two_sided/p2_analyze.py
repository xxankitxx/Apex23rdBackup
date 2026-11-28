"""pass 2 (FOUND only): the IV spot-vol norm fit, diagnostics by IV residual / day type, and every account variant
replayed exactly from the isolated harness labels (each one recorded with arena.record)."""
import sys, os, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import xlib as XL
import arena

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = "r2_xfade_two_sided"
SP = "found"
E = pd.read_parquet(os.path.join(HERE, f"ev_{SP}.parquet"))
L = pd.read_parquet(os.path.join(HERE, f"lab_{SP}.parquet"))
REF = pd.read_parquet(os.path.join(HERE, f"ref_{SP}.parquet"))
C = arena.champion_trades()
ND, XD = XL.norm_days(SP), XL.exp_days(SP)
RECORD = "--record" in sys.argv
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)

# ── 1. the spot-vol norm, fitted once on the found half's normal-day minute rows ────────────────────────────────────
rows = []
for d in ND:
    p = os.path.join(arena.FE, f"{d}.parquet")
    if os.path.exists(p):
        rows.append(pd.read_parquet(p, columns=["minute", "o_iv5", "o_iv15", "f_mom5", "f_mom15"]))
Mf = pd.concat(rows, ignore_index=True)
FIT = {}
for a, b in (("o_iv5", "f_mom5"), ("o_iv15", "f_mom15")):
    q = Mf[[a, b]].dropna(); q = q[(q[a].abs() < q[a].abs().quantile(0.995))]
    B1, B0 = np.polyfit(q[b], q[a], 1)
    res = q[a] - (B0 + B1 * q[b])
    FIT[a] = (float(B0), float(B1), float(res.std()))
    print(f"fit {a} ~ {B0:+.4f} {B1:+.6f} x {b}   resid sd {res.std():.3f}  n={len(q)}  R2={1 - res.var() / q[a].var():.3f}")
json.dump(FIT, open(os.path.join(HERE, "ivfit_found.json"), "w"), indent=1)
E["ivx5"] = E.o_iv5 - (FIT["o_iv5"][0] + FIT["o_iv5"][1] * E.f_mom5)
E["ivx15"] = E.o_iv15 - (FIT["o_iv15"][0] + FIT["o_iv15"][1] * E.f_mom15)
E["z5"] = E.ivx5 / FIT["o_iv5"][2]; E["z15"] = E.ivx15 / FIT["o_iv15"][2]

# ── 2. diagnostics: isolated per-trade results by IV residual and day type (normal xday events) ─────────────────────
W = L.pivot_table(index="eid", columns="lab", values="ret")
Ex = E.set_index("eid").join(W)
xn = Ex[(~Ex.exp) & Ex.xday]
print(f"\nnormal xday events {len(xn)} on {xn.day.nunique()} days; top10-only {((~Ex.exp) & Ex.top10 & ~Ex.xday).sum()}")
for col in ("z5", "z15", "er3600", "R", "minute"):
    b = pd.qcut(xn[col], 5, duplicates="drop")
    g = xn.groupby(b, observed=True)[["fx0", "fx120", "fr0", "fn0", "fn120", "fl0", "cbx", "cbr", "chn"]].mean().round(2)
    g["n"] = xn.groupby(b, observed=True).size()
    print(f"\nby {col}\n{g}")


# ── 3. account variants ─────────────────────────────────────────────────────────────────────────────────────────────
def cand(ev, labs):
    """ev: event frame; labs: Series (index = eid) of label names (None = no trade). -> candidate trades."""
    s = labs.dropna()
    s = s[s.index.isin(ev.index)]
    k = pd.DataFrame({"eid": s.index, "lab": s.values})
    out = k.merge(L, on=["eid", "lab"], how="inner")
    return out


def run(name, ev, labs, typ="normal", note="", extra=None):
    T = XL.account(cand(ev, labs))
    days = ND if typ == "normal" else XD
    r = XL.score(T, days, C, name, SP, typ)
    Rt = REF[REF.day.isin(days)]; Ct = C[C.day.isin(days)]
    base = arena.pool(Ct, Rt) if len(Rt) else Ct
    if len(T):
        both = arena.pool(base, T[T.day.isin(days)])
        r["cref_gain"] = round(arena.stats(both, days).get("day_sum", 0) - arena.stats(base, days).get("day_sum", 0), 1)
        ov = 0
        for day, d in T.groupby("day"):
            q = Rt[Rt.day == day]
            for a, b in zip(d.i_in, d.i_out):
                ov += bool(((q.i_in <= b) & (q.i_out >= a)).any())
        r["ref_overlap"] = round(ov / len(T), 2)
    if len(T):
        r["tags"] = T.lab.value_counts().to_dict()
        r["tag_pt"] = T.groupby("lab").ret.mean().round(2).to_dict()
    RES.append(r)
    if RECORD:
        arena.record(THEME, name, pd.DataFrame([{k: v for k, v in r.items() if k not in ("tags", "tag_pt")}]), note)
    return T


RES = []
EN = Ex[~Ex.exp].copy(); EE = Ex[Ex.exp].copy()
XN = EN[EN.xday]


def lab_where(ev, cond, a, b):
    return pd.Series(np.where(cond, a, b), index=ev.index).where(lambda s: s != "", None)


TT = {}
TT["B0_xfade"] = run("B0_xfade_realiv", XN, pd.Series("fx0", index=XN.index), note="round-1 xfade re-scored (real-IV)")
TT["B0d"] = run("B0_xfade_delay120", XN, pd.Series("fx120", index=XN.index), note="xfade, entry 120 s late")
TT["B0r"] = run("B0_xfade_RVladder", XN, pd.Series("fr0", index=XN.index), note="xfade entries, reversion ladder")
TT["B0rd"] = run("B0_xfade_RVladder_d120", XN, pd.Series("fr120", index=XN.index), note="as B0r, 120 s late")
TT["CB"] = run("CB_confback_XE", XN, pd.Series("cbx", index=XN.index), note="fade at first minute close back inside the box")
TT["CBr"] = run("CB_confback_RV", XN, pd.Series("cbr", index=XN.index), note="as CB, reversion ladder")
TT["CBrd"] = run("CB_confback_RV_d120", XN, pd.Series("cbr120", index=XN.index), note="as CBr, 120 s late")
TT["FOL"] = run("FOL_all_norm", XN, pd.Series("fn0", index=XN.index), note="follow every xday break, champion ladder")
for zc, A in (("z5", 0.5), ("z5", 1.0), ("z15", 0.5), ("z15", 1.0)):
    cond = XN[zc] >= A
    for fol, fad in (("fn0", "fx0"), ("fn0", "fr0"), ("fl0", "fx0")):
        nm = f"S_{zc}_{A}_{fol}_{fad}"
        TT[nm] = run(nm, XN, lab_where(XN, cond, fol, fad), note=f"two-sided: follow ({fol}) when {zc} >= {A}, else fade ({fad})")
    nm = f"S_{zc}_{A}_fadeonly"
    TT[nm] = run(nm, XN, lab_where(XN, cond, "", "fx0"), note=f"fade only when {zc} < {A}")
    nm = f"S_{zc}_{A}_followonly"
    TT[nm] = run(nm, XN, lab_where(XN, cond, "fn0", ""), note=f"follow only when {zc} >= {A}")

# confirmation fades inside the two-sided book (the delay cure): follow at the break when IV is bid, otherwise fade
# only once the forward has closed a minute back inside the broken box
for A in (0.5, 1.0):
    cond = XN.z5 >= A
    for fad in ("cbx", "cbr"):
        nm = f"SC_z5_{A}_fn0_{fad}"
        TT[nm] = run(nm, XN, lab_where(XN, cond, "fn0", fad), note=f"follow (fn0) when z5 >= {A}, else confirmation fade {fad}")
    nm = f"SC_z5_{A}_fn120_cbr120"
    TT[nm] = run(nm, XN, lab_where(XN, cond, "fn120", "cbr120"), note="as SC fn0/cbr, every entry 120 s late (robustness)")
    nm = f"S_z5_{A}_fn120_fx120"
    TT[nm] = run(nm, XN, lab_where(XN, cond, "fn120", "fx120"), note="as S fn0/fx0, every entry 120 s late (robustness)")
    nm = f"S_z5_{A}_fn120_fr120"
    TT[nm] = run(nm, XN, lab_where(XN, cond, "fn120", "fr120"), note="as S fn0/fr0, every entry 120 s late (robustness)")

# the day-type gauge as a SWITCH (trend day -> follow the break, otherwise fade); thresholds = found quantiles
for qe, qr in ((0.6, 0.5), (0.75, 0.6)):
    ER, RT = float(XN.er3600.quantile(qe)), float(XN.R.quantile(qr))
    gauge = (XN.er3600 >= ER) & (XN.R >= RT)
    nm = f"G_er{qe}_R{qr}"
    TT[nm] = run(nm, XN, lab_where(XN, gauge, "fn0", "fx0"), note=f"gauge switch er3600 >= {ER:.3f} and R >= {RT:.2f} -> follow, else fade")
    for A in (0.5, 1.0):
        nm = f"GI_er{qe}_R{qr}_z5_{A}"
        TT[nm] = run(nm, XN, lab_where(XN, gauge | (XN.z5 >= A), "fn0", "fx0"), note=f"follow when gauge (er {ER:.3f}, R {RT:.2f}) or z5 >= {A}, else fade")
    print(f"gauge q{qe}/q{qr}: ER {ER:.3f} RT {RT:.2f}  trend-flagged events {gauge.mean():.2%}")

# near-extreme (top10) breaks, only with the IV split
XT = EN[EN.xday | EN.top10]
for A in (0.5, 1.0):
    nm = f"T10_z5_{A}_fn0_fx0"
    TT[nm] = run(nm, XT, lab_where(XT, XT.z5 >= A, "fn0", "fx0"), note=f"top10 or xday breaks, follow when z5 >= {A}, else fade")

# expiry days: the same two-sided book (EXP ladder for the follow), and each half
XE_ = EE[EE.xday]
for A in (0.5, 1.0):
    nm = f"E_z5_{A}_fe0_fx0"
    TT[nm] = run(nm, XE_, lab_where(XE_, XE_.z5 >= A, "fe0", "fx0"), typ="expiry", note=f"expiry: follow (EXP ladder) when z5 >= {A}, else fade")
TT["E_fade"] = run("E_fade_all", XE_, pd.Series("fx0", index=XE_.index), typ="expiry", note="expiry: fade every xday break")
TT["E_follow"] = run("E_follow_all", XE_, pd.Series("fe0", index=XE_.index), typ="expiry", note="expiry: follow every xday break")

rep = pd.DataFrame(RES)
cols =["idea", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "champ_day_sum", "pooled_day_sum", "pooled_gain", "tag_pt"]
print("\n" + rep[[c for c in cols if c in rep]].to_string(index=False))
rep.to_csv(os.path.join(HERE, f"p2_{SP}_part1.csv"), index=False)
E.to_parquet(os.path.join(HERE, f"ev_{SP}_iv.parquet"))
