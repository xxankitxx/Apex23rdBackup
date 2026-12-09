"""7 Dec, owner: every combination, find where the win rate is above 55 %. Step 2 (after grid_build.py).
Event = panel bar (extra >= max(1.5, 1.5 %), dearer in plain terms, 2 x spread). Scenario = side x kind x up to three
conditions from different groups. Cases = first qualifying minute per day and side after 10 minutes without one.
Win = +10 % before -10 % on the bid within 30 minutes of buying at the ask (also +5 before -5).
PASS = 30+ cases, win above 55 % overall AND in each half of the tapes (12+ cases each).
Because thousands of combinations are tried, the same search is repeated with the outcomes shuffled: that count is
how many passes luck alone gives."""
import os, sys, itertools
import numpy as np, pandas as pd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
R = pd.read_parquet(os.path.join(OUT, "grid.parquet"))
days = sorted(R.day.unique()); half = days[len(days) // 2]; didx = {d: i for i, d in enumerate(days)}
R["di"] = R.day.map(didx); R["h2"] = R.day >= half
sg = np.where(R.side == "CE", 1.0, -1.0)
R["win"] = R.u10 < R.d10; R["lose"] = R.d10 < R.u10; R["win5"] = R.u5 < R.d5; R["lose5"] = R.d5 < R.u5
ev = R.src != "base"
bar = np.maximum(1.5, 0.015 * R.p1)
R = R[(~ev) | (R.extra >= bar)].copy(); sg = np.where(R.side == "CE", 1.0, -1.0); ev = (R.src != "base").values; bar = np.maximum(1.5, 0.015 * R.p1)
# consecutive minutes flagged (same day, side, kind, strike)
R = R.sort_values(["src", "day", "side", "strike", "m"]).reset_index(drop=True); sg = np.where(R.side == "CE", 1.0, -1.0); ev = (R.src != "base").values; bar = np.maximum(1.5, 0.015 * R.p1)
run = np.ones(len(R), int)
same = (R.src.values[1:] == R.src.values[:-1]) & (R.day.values[1:] == R.day.values[:-1]) & (R.side.values[1:] == R.side.values[:-1]) & \
       (R.strike.values[1:] == R.strike.values[:-1]) & (R.m.values[1:] - R.m.values[:-1] == 1)
for i in range(1, len(R)):
    if same[i - 1]: run[i] = run[i - 1] + 1
R["run"] = run
xp = 100 * R.extra / R.p1
G = {   # group -> {value name: (mask, is it context-only i.e. also defined for no-reason rows)}
 "size":   {"extra 2.5+ pts": R.extra >= 2.5, "extra 4+ pts": R.extra >= 4, "extra 3 %+": xp >= 3, "extra 5 %+": xp >= 5},
 "vol":    {"volatility part 2+": R.vol >= 2, "volatility part 1+": R.vol >= 1, "volatility part 0 or less": R.vol <= 0},
 "fwd":    {"forward part 2+": R.basis >= 2, "forward part 1+": R.basis >= 1, "forward part 0 or less": R.basis <= 0},
 "other":  {"opposite option cheaper": R.other < -bar / 2, "opposite option dearer too": R.other > bar / 2, "opposite option about fair": R.other.abs() <= bar / 2},
 "gap":    {"compared 5-9 min back": R.gap < 10, "compared 10-19 min back": (R.gap >= 10) & (R.gap < 20), "compared 20+ min back": R.gap >= 20},
 "rise":   {"plain rise 2 %+": 100 * R.raw / R.p1 >= 2, "plain rise 3 %+": 100 * R.raw / R.p1 >= 3},
 "run":    {"flagged 3rd minute running": R.run >= 3, "flagged 5th minute running": R.run >= 5},
 "tod":    {"09:20-10:15": R.m < 60, "10:15-13:30": (R.m >= 60) & (R.m < 255), "after 13:30": R.m >= 255, "after 14:30": R.m >= 315},
 "dte":    {"expiry day": R.dte == 0, "day before expiry": R.dte == 1, "2+ days to expiry": R.dte >= 2, "not expiry day": R.dte >= 1},
 "tr30":   {"index with it 15+ in 30 min": sg * R.d30 > 15, "index against it 15+ in 30 min": sg * R.d30 < -15, "index flat 30 min": R.d30.abs() <= 15},
 "tr5":    {"index with it last 5 min": sg * R.d5 > 2, "index against it last 5 min": sg * R.d5 < -2},
 "pos":    {"near its side of day range": np.where(sg > 0, R.pos > 0.67, R.pos < 0.33), "far side of day range": np.where(sg > 0, R.pos < 0.33, R.pos > 0.67), "middle of day range": (R.pos >= 0.33) & (R.pos <= 0.67)},
 "open":   {"index its side of the open": sg * R.vs_open > 10, "index wrong side of the open": sg * R.vs_open < -10},
 "oi":     {"OI supports": (sg * R.dpe15 > 0) & (sg * R.dce15 < 0), "OI against": (sg * R.dpe15 < 0) & (sg * R.dce15 > 0),
            "OI mixed": R.dpe15.notna() & ~((sg * R.dpe15 > 0) & (sg * R.dce15 < 0)) & ~((sg * R.dpe15 < 0) & (sg * R.dce15 > 0))},
 "pcr":    {"put-call ratio its side": np.where(sg > 0, R.pcr > 1, R.pcr < 1), "put-call ratio other side": np.where(sg > 0, R.pcr < 1, R.pcr > 1)},
 "basis":  {"futures premium rising 15 min": sg * R.db15 > 1, "futures premium falling 15 min": sg * R.db15 < -1},
 "quiet":  {"index range under 25 in 30 min": R.rng30 < 25, "index range over 50 in 30 min": R.rng30 > 50},
 "price":  {"option under 60": R.p1 < 60, "option 60-120": (R.p1 >= 60) & (R.p1 < 120), "option 120+": R.p1 >= 120},
 "rank":   {"nearest strike": R["rank"] == 0, "second strike": R["rank"] == 1},
}
CTX = {"tod", "dte", "tr30", "tr5", "pos", "open", "oi", "pcr", "basis", "quiet", "price", "rank"}
M = {(g, n): np.asarray(m, bool) for g, d in G.items() for n, m in d.items()}
KIND = {"sat still (within 12)": (R.src == "sat").values, "very still (within 6)": ((R.src == "sat") & (R.rng < 6)).values,
        "sat, moved 6-12": ((R.src == "sat") & (R.rng >= 6)).values, "came back (12+ away)": (R.src == "away").values}
combos = [()] + [(a,) for a in M] + [c for c in itertools.combinations(M, 2) if c[0][0] != c[1][0]] + \
         [c for c in itertools.combinations(M, 3) if len({x[0] for x in c}) == 3]
print(len(combos), "condition sets x", len(KIND), "kinds x 2 sides =", len(combos) * len(KIND) * 2, "scenarios", flush=True)

def run_search(perm=None):
    res = []
    for side in ("CE", "PE"):
        for kn, km in KIND.items():
            sub = np.flatnonzero(km & (R.side == side).values)
            S = R.iloc[sub].sort_values(["di", "m", "extra"], ascending=[True, True, False])
            sub = S.index.values; key = (S.di * 400 + S.m).values; h2 = S.h2.values
            O = np.stack([S.win.values, S.lose.values, S.win5.values, S.lose5.values], 1).astype(float)
            if perm is not None:
                O = O[perm.permutation(len(O))]
            ms = {k: v[sub] for k, v in M.items()}
            for c in combos:
                mk = np.ones(len(sub), bool)
                for k in c: mk &= ms[k]
                idx = np.flatnonzero(mk)
                if len(idx) < 30: continue
                k = key[idx]; first = np.r_[True, k[1:] != k[:-1]]; idx, k = idx[first], k[first]
                st = np.r_[True, (k[1:] - k[:-1]) > 10]; idx = idx[st]
                n = len(idx)
                if n < 30: continue
                o = O[idx]; b = h2[idx]; n2 = int(b.sum()); n1 = n - n2
                if n1 < 12 or n2 < 12: continue
                w = o[:, 0].mean(); w1 = o[~b, 0].mean(); w2 = o[b, 0].mean()
                if perm is not None:
                    res.append((w > 0.55, w > 0.55 and w1 > 0.55 and w2 > 0.55)); continue
                res.append(dict(side=side, kind=kn, cond=" + ".join(x[1] for x in c) or "(nothing more)", nc=len(c), n=n, win=w, lose=o[:, 1].mean(),
                                win5=o[:, 2].mean(), lose5=o[:, 3].mean(), n1=n1, w1=w1, n2=n2, w2=w2, c=c))
    return res

res = pd.DataFrame(run_search())
res["pass"] = (res.win > 0.55) & (res.w1 > 0.55) & (res.w2 > 0.55)
rng = np.random.default_rng(7)
null = [np.array(run_search(rng)).sum(0) for _ in range(5)]
nullm = np.mean(null, 0)
# no-reason rate in the same context (the conditions that exist without an event)
B = R[R.src == "base"]
def base_rate(r):
    mk = np.array((B.side == r.side).values, bool)
    for k in r.c:
        if k[0] in CTX: mk &= M[k][B.index.values]
    d = B[mk]
    return pd.Series(dict(base_n=len(d), base_win=d.win.mean() if len(d) else np.nan))
top = res[res["pass"]].copy()
top = pd.concat([top, top.apply(base_rate, axis=1)], axis=1) if len(top) else top
res.drop(columns="c").to_parquet(os.path.join(OUT, "grid_results.parquet"))
L = [f"{len(res)} scenarios had 30+ cases with 12+ in each half.",
     f"Win above 55 % overall: {int((res.win > 0.55).sum())}   (shuffled outcomes, mean of 5: {nullm[0]:.0f})",
     f"PASS (above 55 % overall and in both halves): {int(res['pass'].sum())}   (shuffled outcomes, mean of 5: {nullm[1]:.0f}; runs {[int(x[1]) for x in null]})", ""]
for (side, kn), g in res.groupby(["side", "kind"]):
    L.append(f"{side} {kn}: scenarios {len(g)}, above 55 % {int((g.win > 0.55).sum())}, PASS {int(g['pass'].sum())}; the plain event: " +
             "; ".join(f"n={int(r.n)} win {100*r.win:.1f}% lose {100*r.lose:.1f}%" for r in g[g.nc == 0].itertuples()))
L.append("")
if len(top):
    top["lift"] = top.win - top.base_win; top["minhalf"] = top[["w1", "w2"]].min(axis=1)
    for (side, kn), g in top.groupby(["side", "kind"]):
        L.append(f"===== {side} {kn}: {len(g)} passes; best 15 by the weaker half =====")
        for r in g.sort_values(["minhalf", "n"], ascending=False).head(15).itertuples():
            L.append(f"  n={r.n:3d} win {100*r.win:4.1f}% lose {100*r.lose:4.1f}% | halves {100*r.w1:3.0f}% of {r.n1} / {100*r.w2:3.0f}% of {r.n2} | +5 first {100*r.win5:4.1f}% | no-reason same context {100*r.base_win:4.1f}% of {int(r.base_n)} | {r.cond}")
    L.append("\n===== how often each condition appears among the passes (of %d) =====" % len(top))
    cnt = pd.Series([k[1] for c in top.c for k in c]).value_counts()
    allc = pd.Series([k[1] for c in res.c for k in c]).value_counts()
    for nme, v in cnt.head(25).items():
        L.append(f"  {v:4d} of {allc[nme]:5d} scenarios with it ({100*v/allc[nme]:4.1f}%)  {nme}")
    top.drop(columns="c").to_parquet(os.path.join(OUT, "grid_pass.parquet"))
txt = "\n".join(L); open(os.path.join(OUT, "grid.txt"), "w", encoding="utf-8").write(txt); print(txt)
