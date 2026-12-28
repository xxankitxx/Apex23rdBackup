"""Task M step 2: validation against the live record, and the tables. Reads out/*.jsonl, K/trades.csv, days.jsonl.
py -3.13 -B tables.py -> tables.txt, trades_hist.csv"""
import csv, datetime as dt, json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); LOT, FREEZE = 65, (1800 // 65) * 65
PB, PS = .0007, .0015                      # K: bought above, sold below the rule price
BK = ("apex_edge", "spot_orb45"); MODES = ("pess", "path", "opt")
SECOND = "second" in sys.argv                 # the second rebuild of the index seconds (sim2.py, out2/)
W = open(os.path.join(H, "tables2.txt" if SECOND else "tables.txt"), "w", encoding="utf-8")
def say(*a):
    print(*a); print(*a, file=W)
def fees(q, v, buy): return 1.18 * (20 * -(-q // FREEZE) + v * .0003563) + v * (.00003 if buy else .0015)
def load(n):
    p = os.path.join(H, "out2" if SECOND and n in ("deg", "hist") else "out", n + ".jsonl")
    r = [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []
    return {x["day"]: x for x in r}
def pair(row, mode, books=BK, key="i"):
    """one position, apex_edge first on a tie"""
    c = sorted([dict(t, book=b) for b in books for t in row[f"{b}:{mode}"]], key=lambda t: (t[key], BK.index(t["book"])))
    out, free = [], -1
    for t in c:
        if t["i"] >= free: out.append(t); free = t["o"] + 1
    return out
def money(tr, k=1.0):
    """all-in from 1 lakh; writes net % of each trade; returns the day's %"""
    cap = 1e5
    for t in tr:
        b, s = t["e"] * (1 + PB * k), t["x"] * (1 - PS * k); lots = int(cap // (b * LOT))
        while lots and lots * LOT * b + k * fees(lots * LOT, lots * LOT * b, True) > cap: lots -= 1
        if not lots: t["net"] = None; continue
        q = lots * LOT; pnl = q * (s - b) - k * (fees(q, q * b, True) + fees(q, q * s, False))
        t["net"] = 100 * pnl / (q * b); cap += pnl
    return (cap / 1e5 - 1) * 100
rng = np.random.default_rng(7)
def summ(days, k=1.0):
    """days: list of (day, trades)"""
    D = [money(tr, k) for _, tr in days]; per = [[t["net"] for t in tr if t["net"] is not None] for _, tr in days]
    a = np.array([x for p in per for x in p]); n = np.array([len(p) for p in per]); s = np.array([sum(p) for p in per])
    if not len(a): return None
    ix = rng.integers(0, len(n), (4000, len(n))); m = s[ix].sum(1) / np.maximum(n[ix].sum(1), 1)
    D = np.array(D); g = np.array([t["ret"] for _, tr in days for t in tr])
    return dict(days=len(D), lose=int((D < 0).sum()), win=int((D > 0).sum()), none=int((n == 0).sum()), n=len(a), lost=int((a < 0).sum()), gross=g.mean(), avg=a.mean(),
                sum=a.sum(), lo=np.percentile(m, 2.5), hi=np.percentile(m, 97.5), daysum=D.sum(), lakh=float(np.prod(1 + D / 100)), top5=float(np.sort(D)[-5:].sum()))
HD = f"{'':34s} days lose  win none | trades lost  lost% | before   after   (95 % range)      sum % | day sum  1 lakh becomes"
def line(name, r):
    if r is None: say(f"{name:34s} no trades"); return
    say(f"{name:34s} {r['days']:4d} {r['lose']:4d} {r['win']:4d} {r['none']:4d} | {r['n']:5d} {r['lost']:5d} {100*r['lost']/r['n']:5.1f}% | {r['gross']:+6.2f}  {r['avg']:+6.2f}  ({r['lo']:+5.2f} to {r['hi']:+5.2f})  {r['sum']:+8.1f} | {r['daysum']:+8.1f}  {r['lakh']*1e5:14,.0f}")
def sel(rows, mode, books=BK, f=lambda t: True, fd=lambda r: True):
    out = []
    for d in sorted(rows):
        if "skip" in rows[d] or not fd(rows[d]): continue
        out.append((d, [t for t in pair(rows[d], mode, books) if f(t)]))
    return out
def q(d): return f"{d[:4]} Q{(int(d[5:7]) + 2) // 3}"
def clock(i): return f"{(33300 + i) // 3600:02d}:{(33300 + i) % 3600 // 60:02d}:{i % 60:02d}"

def sec(x): h, m, s = map(int, x.split(":")); return h * 3600 + m * 60 + s - 33300
live = {}                                   # every trade of the two books' own live records
for r in map(json.loads, open(os.path.join(H, "..", "..", "..", "data", "learning", "days.jsonl"), encoding="utf-8")):
    if r["book"] in BK and "2026-11-09" <= r["day"] <= "2026-12-23":
        for t in r["trades"]:
            live.setdefault(r["day"], []).append(dict(book=r["book"], i=sec(t["time_in"]), K=float(t["key"].split("|")[-2]), rr=t["key"].split("|")[-1], ret=float(t["ret_pct"]), why=t["reason"]))
lpair = {}                                  # the 98 trades one account would have taken (task K)
for r in csv.DictReader(open(os.path.join(H, "..", "K", "trades.csv"), encoding="utf-8")):
    lpair.setdefault(r["day"], []).append(dict(i=sec(r["time_in"]), e=float(r["rule_entry"]), x=float(r["rule_exit"]), ret=float(r["rule_ret"])))
def validate(name):
    R = {d: r for d, r in load(name).items() if d >= "2026-11-09"}; say(f"\n== Check against the live record: {name} ({'true seconds' if name == 'rec' else 'minute bars rebuilt, exactly as the old years'}) ==")
    for mode in ("path",) if name == "rec" else MODES:
        for b in BK:
            L = [dict(t, day=d) for d in R if d in live for t in live[d] if t["book"] == b]; S = [dict(t, day=d) for d in R if d != "x" and "skip" not in R[d] for t in R[d][f"{b}:{mode}"]]
            used = set(); M = []
            for t in L:
                c = [(abs(s["i"] - t["i"]), j) for j, s in enumerate(S) if j not in used and s["day"] == t["day"] and s["rr"] == t["rr"] and abs(s["i"] - t["i"]) <= 120]
                if c: j = min(c)[1]; used.add(j); M.append((t, S[j]))
            same = sum(a["K"] == c["K"] for a, c in M); sg = sum((a["ret"] > 0) == (c["ret"] > 0) for a, c in M)
            say(f"{mode:5s}{b:11s} live {len(L):3d}  sim {len(S):3d}  matched {len(M):3d} ({100*len(M)/max(len(L),1):.0f} %)  same strike {same}  same win/loss {sg} | matched avg live {np.mean([a['ret'] for a,_ in M]):+.2f} sim {np.mean([c['ret'] for _,c in M]):+.2f}"
                f" | all avg live {np.mean([a['ret'] for a in L]):+.2f} (won {100*np.mean([a['ret']>0 for a in L]):.0f} %) sim {np.mean([a['ret'] for a in S]):+.2f} (won {100*np.mean([a['ret']>0 for a in S]):.0f} %) | sim-only {len(S)-len(M)}: {np.mean([s['ret'] for j,s in enumerate(S) if j not in used] or [0]):+.2f}; live-only {len(L)-len(M)}: {np.mean([t['ret'] for t in L if not any(t is a for a,_ in M)] or [0]):+.2f}")
    say(HD); line("pair, the live record itself", summ([(d, sorted(lpair.get(d, []), key=lambda t: t["i"])) for d in sorted(R)]))
    for mode in ("path",) if name == "rec" else MODES:
        line(f"pair, {mode}", summ(sel(R, mode)))
        if mode == "path":
            for b in BK: line(f"  {b} alone, {mode}", summ(sel(R, mode, (b,))))
for n in ("rec", "deg"):
    if load(n): validate(n)
A_, B_ = load("rec"), load("deg"); both = [d for d in A_ if d in B_]
say(f"\n== What the minute bars lose: the same {len(both)} recorded sessions, true seconds against rebuilt minute bars =="); say(HD)
for b, bn in ((BK, "pair"), (BK[:1], BK[0]), (BK[1:], BK[1])):
    line(f"{bn}, true seconds", summ(sel({d: A_[d] for d in both}, "path", b)))
    for m in MODES: line(f"{bn}, rebuilt, {m}", summ(sel({d: B_[d] for d in both}, m, b)))
x = [[np.mean([t["ret"] for t in pair(R_[d], "path")] or [0]) * len(pair(R_[d], "path")) for R_ in (A_, B_)] for d in both]
nA, nB = (np.array([len(pair(R_[d], "path")) for d in both]) for R_ in (A_, B_)); x = np.array(x); ix = rng.integers(0, len(both), (4000, len(both)))
g = x[:, 0][ix].sum(1) / nA[ix].sum(1) - x[:, 1][ix].sum(1) / nB[ix].sum(1); say(f"true seconds minus rebuilt, per trade: {x[:,0].sum()/nA.sum()-x[:,1].sum()/nB.sum():+.2f} (95 % range {np.percentile(g,2.5):+.2f} to {np.percentile(g,97.5):+.2f})")
R = load("hist")
if R:
    CUT = "2026-10-19"
    old = {d: r for d, r in R.items() if d < CUT}
    if not old: sys.exit()
    sk = {}
    for d, r in R.items():
        if "skip" in r: sk.setdefault(r["skip"], []).append(d)
    say(f"\n== Real option minute bars, {min(old)} to {max(old)}: {sum('skip' not in r for r in old.values())} sessions ==")
    say("left out:", {k: (len(v), sorted(v)[:12]) for k, v in sk.items()})
    for k, kn in ((1.0, "cost as measured"), (2.0, "double cost")):
        say(f"\n-- {kn} --"); say(HD)
        for mode in MODES:
            line(f"PAIR {mode}", summ(sel(old, mode), k))
            for b in BK: line(f"  {b} alone {mode}", summ(sel(old, mode, (b,)), k))
    for mode in ("path", "pess"):
        say(f"\n-- by quarter, pair, {mode} --"); say(HD)
        for x in sorted({q(d) for d in old}): line(x, summ(sel(old, mode, fd=lambda r: q(r["day"]) == x)))
        for b in BK:
            for x in sorted({q(d) for d in old}): line(f"  {b} {x}", summ(sel(old, mode, (b,), fd=lambda r: q(r["day"]) == x)))
    for mode in ("path", "pess"):
        say(f"\n-- groups, {mode} (day columns count only that group's trades) --"); say(HD)
        for bs, bn in ((BK, "pair"), (BK[:1], BK[0]), (BK[1:], BK[1])):
            line(f"{bn} expiry day", summ(sel(old, mode, bs, fd=lambda r: r["exp"] == r["day"]))); line(f"{bn} other days", summ(sel(old, mode, bs, fd=lambda r: r["exp"] != r["day"])))
            line(f"{bn} calls", summ(sel(old, mode, bs, f=lambda t: t["rr"] == "CE"))); line(f"{bn} puts", summ(sel(old, mode, bs, f=lambda t: t["rr"] == "PE")))
        for y in ("2024", "2025", "2026"): line(f"pair {y}", summ(sel(old, mode, fd=lambda r: r["day"][:4] == y)))
    T = [dict(t, day=d) for d, tr in sel(old, "path") for t in (money(tr), tr)[1]]
    for b in BK:
        say("\nexits", b, {w: (len(x), round(float(np.mean(x)), 2)) for w in sorted({t["why"] for t in T}) for x in [[t["ret"] for t in T if t["book"] == b and t["why"] == w]] if x})
    say("trades on the edge strike of the stored chain:", sum(t["edge"] for t in T), "fallback strikes:", sum(t["fb"] for t in T), "of", len(T))
    # 31-session stretches: how unusual is the live window?
    D = [money(tr) for _, tr in sel(old, "path")]; w = np.convolve(D, np.ones(31), "valid")
    say(f"any 31 sessions in a row, sum of day %: middle {np.median(w):+.0f}, best {w.max():+.0f}, worst {w.min():+.0f}, share above zero {100*(w>0).mean():.0f} %, share at or above the rebuilt live window (+82) {100*(w>=81.7).mean():.0f} %, at or above the live record (+311) {100*(w>=311.4).mean():.0f} %")
    z = np.sort(D); say(f"day results: worst {z[0]:+.1f} %, best five {np.round(z[-5:], 1)}, sum without the best five {z[:-5].sum():+.0f}; longest run of losing days {max(len(k) for k in ''.join('L' if x < 0 else ' ' for x in D).split())}")
    for extra in ((.94,) if SECOND else (.27, 1.16)): say(f"if the minute bars understate every trade by {extra}: pair average {np.mean([t['net'] for t in T if t['net'] is not None]) + extra:+.2f} per trade")
    rcn = {d: r for d, r in R.items() if CUT <= d < "2026-11-09"}
    say("\n-- 19 Oct to 6 Nov 2026 (days the rules were written on; never part of the tables above) --"); say(HD)
    for mode in MODES: line(f"pair {mode}", summ(sel(rcn, mode)))
    with open(os.path.join(H, "trades_hist2.csv" if SECOND else "trades_hist.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("day expiry mode book time_in time_out side strike entry exit rule_ret net_ret reason".split())
        for m in MODES:
            for d, tr in sel(R, m):
                money(tr)
                for t in tr: w.writerow([d, R[d]["exp"], m, t["book"], clock(t["i"] + 1), clock(t["o"]), t["rr"], t["K"], t["e"], t["x"], t["ret"], "" if t["net"] is None else round(t["net"], 2), t["why"]])
M_, C_ = load("model_run"), load("model_check")
if C_ and R:
    k = [d for d in C_ if d in R and "skip" not in R[d] and "skip" not in C_[d]]
    say(f"\n== Modelled prices tested on {len(k)} sessions that also have real bars =="); say(HD)
    for b, bn in ((BK, "pair"), (BK[:1], BK[0]), (BK[1:], BK[1])):
        line(f"{bn}, real bars", summ(sel({d: R[d] for d in k}, "path", b))); line(f"{bn}, modelled", summ(sel({d: C_[d] for d in k}, "path", b)))
if M_:
    ok = {d: r for d, r in M_.items() if "skip" not in r}
    say(f"\n== MODELLED option prices, {min(ok)} to {max(ok)}: {len(ok)} sessions (weak evidence, never mixed with the above) =="); say(HD)
    for k, kn in ((1.0, ""), (2.0, " double cost")):
        for m in ("pess", "path"):
            line(f"PAIR {m}{kn}", summ(sel(ok, m), k))
            for b in BK: line(f"  {b} {m}{kn}", summ(sel(ok, m, (b,)), k))
    for x in sorted({q(d) for d in ok}): line(f"pair {x}", summ(sel(ok, "path", fd=lambda r: q(r["day"]) == x)))
    for nm, fd in (("expiry day", lambda r: r["exp"] == r["day"]), ("other days", lambda r: r["exp"] != r["day"])): line(f"pair {nm}", summ(sel(ok, "path", fd=fd)))
    for z in ("CE", "PE"): line(f"pair {z}", summ(sel(ok, "path", f=lambda t: t["rr"] == z)))
W.close()
