"""13 Dec, writer angle, PHASE 2 step 2: the Conductor's trades against the writers' state. Reads trades_joined.parquet
(p2_join.py, where every rule is written down), labels.parquet, state.parquet.   -> out_p2.txt

    py -3.13 research/oiregime13dec/writer/p2_report.py
A describe  B+C rules (discovery | held back, losers first)  D chance (10,000 within-book random refusals; day bootstrap)
E states for the card, and onsets as new entries measured on the forward  F anatomy of the 10 worst and 10 best held-back trades.
"""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
j = pd.read_parquet(os.path.join(HERE, "trades_joined.parquet"))
out = open(os.path.join(HERE, "out_p2.txt"), "w", encoding="utf-8")
def P(*a):
    print(*a); print(*a, file=out)
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 500); pd.set_option("display.float_format", lambda v: f"{v:,.1f}")
BOOKS = {"ts_c20_9y": "Leader", "apex_edge": "Pullback", "spot_orb45": "OpenRange", "noise_brk": "Breakout"}
j["bk"] = j.book.map(BOOKS)
def cell(g):
    return f"{len(g):3d} tr {int(g.lost.sum()):3d} lost {g.ret_pct.sum():+7.0f}% (avg {g.ret_pct.mean():+5.1f})" if len(g) else "  0 tr"
def split_table(col, title, order=None):
    P(f"\n-- {title}")
    vals = order or sorted(j[col].dropna().unique(), key=str)
    for v in vals:
        g = j[j[col] == v]
        P(f"  {str(v):22s} DISC {cell(g[g.disc]):46s} | HELD {cell(g[~g.disc])}")
        for b in BOOKS.values():
            gb = g[g.bk == b]
            if len(gb):
                P(f"      {b:18s} DISC {cell(gb[gb.disc]):46s} | HELD {cell(gb[~gb.disc])}")
P("#### LOSERS FIRST.  all trades: DISC " + cell(j[j.disc]) + " | HELD " + cell(j[~j.disc]))
for b in BOOKS.values():
    g = j[j.bk == b]; P(f"  {b:10s} DISC {cell(g[g.disc]):46s} | HELD {cell(g[~g.disc])}")

P("\n================ A. DESCRIBE: the state at entry ================")
j["A_regime"] = j.regime
split_table("A_regime", "regime at entry")
j["A_regime_side"] = j.regime_side.map({1: "with regime", -1: "against regime", 0: "no direction"})
split_table("A_regime_side", "trade against the regime's expected direction", ["with regime", "against regime", "no direction"])
j["A_Sopp"] = np.where(j.S_opp.isna(), "n/a", np.where(j.S_opp >= 0.25, "opp trapped (S>=.25)", np.where(j.S_opp >= 0, "opp losing (0..25)", "opp in profit")))
split_table("A_Sopp", "stress of the writers the trade must beat", ["opp trapped (S>=.25)", "opp losing (0..25)", "opp in profit"])
j["A_wpi"] = j.wpi_side.map({1: "with WPI", -1: "against WPI", 0: "zero"})
split_table("A_wpi", "trade with the writers' pressure index (losing writers are the ones it squeezes)", ["with WPI", "against WPI"])
def gcat(v):
    return np.where(v.isna(), "n/a (before 09:45/gap)", np.where(v > 0.03, "writing (>+3%)", np.where(v < -0.03, "covering (<-3%)", "flat")))
j["A_gopp"] = gcat(j.g_opp); j["A_gown"] = gcat(j.g_own)
split_table("A_gopp", "30-minute OI flow of the OPPOSING writers", ["writing (>+3%)", "flat", "covering (<-3%)", "n/a (before 09:45/gap)"])
split_table("A_gown", "30-minute OI flow of the trade's OWN-side writers", ["writing (>+3%)", "flat", "covering (<-3%)", "n/a (before 09:45/gap)"])
j["A_mp"] = np.where(j.to_maxpain > 0, "toward max pain", "away from max pain")
split_table("A_mp", "trade toward or away from max pain")
j["A_wall"] = pd.cut(j.wall_ahead, [-1e9, -0.001, 25, 75, 150, 1e9], labels=["wall behind/none", "0-25 pts", "25-75", "75-150", ">150"]).astype(str)
split_table("A_wall", "points to the largest opposing OI strike ahead", ["0-25 pts", "25-75", "75-150", ">150", "wall behind/none", "nan"])
j["A_touch"] = j.touch_own30
split_table("A_touch", "latest wall touch in the trade's direction, last 30 minutes", ["defence", "capitulation", "flat", "none"])
j["A_roll"] = j.roll_side.map({1: "with call-wall roll", -1: "against roll", 0: "no roll"})
split_table("A_roll", "latest call-wall roll, last 30 minutes", ["with call-wall roll", "against roll", "no roll"])
j["A_cb"] = np.where(j.cb30_side.isna(), "n/a", np.where(j.cb30_side > 20, "book moved >20 with", np.where(j.cb30_side < -20, "book moved >20 against", "book within 20")))
split_table("A_cb", "30-minute shift of the book centre, in the trade's direction", ["book moved >20 with", "book within 20", "book moved >20 against", "n/a"])
j["A_exp"] = np.where(j.expiry_day, "expiry day", "normal day")
split_table("A_exp", "expiry and normal days")

RULES = [c for c in j.columns if c[:2] in ("B1", "B2", "B3", "B4", "X_") or (c[0] == "C" and c[1].isdigit())]
P("\n================ B, C. RULES (True = refuse).  refused: n, LOSERS, winners, sum of their ret_pct; then the account after ================")
P("(refusing a trade frees the all-in account for a later signal; that cannot be replayed here, so 'after' is the same trades minus the refused)")
rng = np.random.default_rng(13)
def rule_line(g, c):
    r = g[g[c]]; k = g[~g[c]]
    return (f"refused {len(r):3d}: {int(r.lost.sum()):3d} LOSERS {int((~r.lost).sum()):3d} winners, sum {r.ret_pct.sum():+7.0f}% | "
            f"after: {len(k):3d} tr {int(k.lost.sum()):3d} lost {k.ret_pct.sum():+7.0f}%")
H = j[~j.disc]
def chance(c):
    """share of 10,000 random within-book refusals (same count per book) whose refused sum is as low or lower; and a 90 % day bootstrap of the gain"""
    act = H[H[c]].ret_pct.sum(); sims = np.zeros(10000)
    for b, g in H.groupby("book"):
        kk = int(g[c].sum())
        if kk:
            v = g.ret_pct.values
            idx = np.argsort(rng.random((10000, len(v))), axis=1)[:, :kk]
            sims += v[idx].sum(1)
    p = float((sims <= act).mean()) if H[c].sum() else np.nan
    dg = (-H.ret_pct * H[c]).groupby(H.day).sum().reindex(sorted(H.day.unique()), fill_value=0).values
    bs = rng.choice(dg, (4000, len(dg))).sum(1)
    return p, np.quantile(bs, .05), np.quantile(bs, .95), int((dg > 0).sum()), int((dg < 0).sum())
for c in RULES:
    P(f"\n{c}")
    P("   DISC " + rule_line(j[j.disc], c)); P("   HELD " + rule_line(H, c))
    for b, nm in BOOKS.items():
        gd, gh = j[j.disc & (j.book == b)], H[H.book == b]
        if gd[c].sum() + gh[c].sum():
            rd, rh = gd[gd[c]], gh[gh[c]]
            P(f"      {nm:10s} DISC refused {len(rd):2d}: {int(rd.lost.sum()):2d} L {int((~rd.lost).sum()):2d} W {rd.ret_pct.sum():+6.0f}% | HELD refused {len(rh):2d}: {int(rh.lost.sum()):2d} L {int((~rh.lost).sum()):2d} W {rh.ret_pct.sum():+6.0f}%")
    p, lo, hi, dpos, dneg = chance(c)
    P(f"   D. held back: gain {-H[H[c]].ret_pct.sum():+.0f}% ; random same-count refusals did as well in {100 * p:.1f} % of 10,000 ; day-bootstrap 90 % of gain [{lo:+.0f}, {hi:+.0f}] ; days helped {dpos}, hurt {dneg}")

P("\n================ E1. states where the trades TAKEN did better (mirror flags, for the trade card) ================")
for c, nm in (("b1_cap", "latest own-direction wall touch (30 min) was a CAPITULATION"), ("b2_with", "trade WITH the latest call-wall roll"), ("b3_with", "CE bought while regime CALL_CTRL")):
    g = j[j[c]]; P(f"  {nm:60s} DISC {cell(g[g.disc]):46s} | HELD {cell(g[~g.disc])}")

P("\n================ E2. regime ONSETS as new entries, measured on the forward only (points; mean of day means, days up / days) ================")
st = pd.read_parquet(os.path.join(HERE, "state.parquet")).reset_index(drop=True)
L = pd.read_parquet(os.path.join(HERE, "labels.parquet")).reset_index(drop=True)
n = len(st); st["move_15"] = st.groupby("day").F.shift(-15) - st.F
L = L.join(st[["move_15", "move_30", "move_60"]]); L["past30"] = L.groupby("day").F.diff(30)
on = L[(L.since_onset == 0) & (L.regime != "NONE")].copy(); on["disc"] = on.day <= "2026-11-20"
def ds(v, day):
    s = pd.Series(np.asarray(v), index=np.asarray(day)).dropna().groupby(level=0).mean()
    return f"{s.mean():+6.1f} ({int((s > 0).sum())}/{len(s)})" if len(s) else "   n/a"
tests = [("SQUEEZE buy CE", on.regime == "SQUEEZE", 1), ("SLIDE buy PE", on.regime == "SLIDE", -1), ("PUT_CTRL buy CE", on.regime == "PUT_CTRL", 1),
         ("CALL_CTRL buy PE (the label's sense)", on.regime == "CALL_CTRL", -1), ("CALL_CTRL buy CE (phase-1 lead 3)", on.regime == "CALL_CTRL", 1),
         ("FIGHT_C buy PE", on.regime == "FIGHT_C", -1), ("FIGHT_C buy CE (against the defenders)", on.regime == "FIGHT_C", 1), ("BOXED either way: |move|", on.regime == "BOXED", 0),
         ("QUIET either way: |move|", on.regime == "QUIET", 0)]
for nm, sel, dr in tests:
    for w, dsel in (("DISC", on.disc), ("HELD", ~on.disc)):
        e = on[sel & dsel]
        s = f"  {nm:38s} {w} onsets {len(e):3d} |"
        for h in (15, 30, 60):
            mv = e[f"move_{h}"]
            s += f" h{h}: {ds(dr * mv if dr else mv.abs(), e.day)} mom {ds(np.sign(e.past30) * mv if dr else np.nan * mv, e.day)} |"
        P(s)
P("  baseline, all onsets, always-up:")
for w, dsel in (("DISC", on.disc), ("HELD", ~on.disc)):
    e = on[dsel]; P(f"  {'':38s} {w} onsets {len(e):3d} | " + " | ".join(f"h{h}: {ds(e[f'move_{h}'], e.day)}  |move| {ds(e[f'move_{h}'].abs(), e.day)}" for h in (15, 30, 60)))

P("\n================ F. ANATOMY: held back, 10 biggest losers then 10 biggest winners ================")
Lk = L.set_index(["day", "minute"])
def line(r):
    pre = L[(L.day == r.day) & (L.minute >= r.minute - 30) & (L.minute < r.minute)]
    regs = "/".join(pd.unique(pre.regime)) if len(pre) else "-"
    flags = ",".join(c.split("_")[0] for c in RULES if r[c]) or "-"
    return (f"  {r.day} {9 + (15 + r.minute) // 60:02d}:{(15 + r.minute) % 60:02d} {BOOKS[r.book]:9s} {r.side} {r.ret_pct:+6.1f}% | regime {r.regime:9s} (30 min before: {regs}) | "
            f"opp S {r.S_opp:+.2f} flow {r.fl_opp_cr:+6.0f} cr, own flow {r.fl_own_cr:+6.0f} cr | wall ahead {r.wall_ahead:+5.0f} | to max pain {r.to_maxpain:+5.0f} | F past30 {r.d * r.past30:+5.0f} book {r.cb30_side:+4.0f} | touch {r.touch_own30} | rules {flags}")
P("LOSERS"); [P(line(r)) for _, r in H.sort_values("ret_pct").head(10).iterrows()]
P("WINNERS"); [P(line(r)) for _, r in H.sort_values("ret_pct", ascending=False).head(10).iterrows()]
out.close()
