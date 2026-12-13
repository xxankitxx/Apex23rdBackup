"""12 Dec: what the screen said against what happened. Reads out/rows.pkl."""
import collections, os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
R = pickle.load(open(os.path.join(HERE, "out", "rows.pkl"), "rb"))
seen = set(); U = []
for r in sorted(R, key=lambda r: (r["book"] != "ts_c20_9y", r["day"], r["t_in"])):       # one row per entry: the Leader's twin shares its entries
    k = (r["day"], round(r["t_in"]), r["rr"]) if r["book"] in ("ts_c20_9y", "c20_9y") else (r["day"], r["t_in"], r["book"])
    if k in seen: continue
    seen.add(k); U.append(r)
def fp(g, up, dn, secs):
    """+up before -dn inside secs on the path: 1 target first, -1 stop first, 0 neither"""
    g = g[: secs + 1]
    a = np.flatnonzero(g >= up); b = np.flatnonzero(g <= -dn)
    ia = a[0] if len(a) else 10**9; ib = b[0] if len(b) else 10**9
    return 0 if ia == ib == 10**9 else (1 if ia < ib else -1)
for r in U:
    g, n = r["g"], r["n"]
    r["won"] = r["ret"] > 0
    for x in (10, 20, 30):
        r[f"t{x}"] = bool(g[: n + 1].max() >= x)                                          # during the trade as the book held it
        m = int((r["minutes"] or 30) * 60); s = r["stop_pct"] or 10
        r[f"c{x}"] = fp(g, x, s, m) == 1                                                  # the card's own claim: +x before the stop inside its clock
    r["cstop"] = fp(g, 20, r["stop_pct"] or 10, int((r["minutes"] or 30) * 60)) == -1
pickle.dump(U, open(os.path.join(HERE, "out", "u.pkl"), "wb"))
C = [r for r in U if r["p10"] is not None and r["status"] != "uncalibrated"]
print(f"entries {len(U)} (unique), with a card {len(C)}; won {sum(r['won'] for r in U)}")
def cal(rows, pk, tk, edges=(0, 10, 20, 30, 40, 50, 60, 70, 101), lab=""):
    print(f"  {lab}")
    tot_n = 0; err = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        v = [r for r in rows if r[pk] is not None and lo <= r[pk] < hi]
        if not v: continue
        s = np.mean([r[pk] for r in v]); h = 100 * np.mean([r[tk] for r in v]); tot_n += len(v); err += len(v) * abs(s - h)
        print(f"    said {lo:3d}-{hi - 1:3d}: {len(v):4d} trades, card said {s:5.1f} in 100, happened {h:5.1f} in 100  ({h - s:+.1f})")
    v = [r for r in rows if r[pk] is not None]
    p = np.array([r[pk] for r in v]) / 100; y = np.array([r[tk] for r in v], float)
    print(f"    all {len(v)}: said {100*p.mean():.1f}, happened {100*y.mean():.1f}; average miss {err/max(1,tot_n):.1f} points; Brier {np.mean((p-y)**2):.4f} against {np.mean((y.mean()-y)**2):.4f} for one flat number; rank link {np.corrcoef(p, y)[0,1]:+.2f}")
for x in (10, 20, 30):
    print(f"\n== card chip 'touches +{x} %'")
    cal(C, f"p{x}", f"c{x}", lab="against the card's own claim (+x before its stop, inside its clock, on the price path)")
    cal(C, f"p{x}", f"t{x}", lab="against what the trade did while the book held it")
print("\n== card 'stop first'"); cal([r for r in C if r["p_stop"] is not None], "p_stop", "cstop", lab="against the path (its stop before +20 inside its clock)")
print("\n== by book: +20 chip against the trade as held, and the share that won")
for b in ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk"):
    v = [r for r in C if r["book"] in (b, "c20_9y" if b == "ts_c20_9y" else b)]
    if v: print(f"  {b:11s} n {len(v):3d}: said +10 {np.mean([r['p10'] for r in v]):4.1f} happened {100*np.mean([r['t10'] for r in v]):4.1f} | said +20 {np.mean([r['p20'] for r in v]):4.1f} happened {100*np.mean([r['t20'] for r in v]):4.1f} | said +30 {np.mean([r['p30'] for r in v]):4.1f} happened {100*np.mean([r['t30'] for r in v]):4.1f} | won {100*np.mean([r['won'] for r in v]):4.1f}")
print("\n== does the card's +20 chance say anything about WINNING?")
for lo, hi in ((0, 15), (15, 25), (25, 35), (35, 101)):
    v = [r for r in C if lo <= r["p20"] < hi]
    if v: print(f"    +20 chance {lo}-{hi-1}: {len(v)} trades, won {100*np.mean([r['won'] for r in v]):.0f} %, average {np.mean([r['ret'] for r in v]):+.1f} %")
print("\n== score and badge against winning")
for lo, hi in ((0, 50), (50, 65), (65, 80), (80, 101)):
    v = [r for r in U if r["score"] is not None and lo <= r["score"] < hi]
    if v: print(f"    score {lo}-{hi-1}: {len(v)} trades, won {100*np.mean([r['won'] for r in v]):.0f} %, average {np.mean([r['ret'] for r in v]):+.1f} %")
for k, v in collections.Counter(r["tier"] for r in U).items():
    w = [r for r in U if r["tier"] == k]; print(f"    badge {str(k):14s}: {len(w)} trades, won {100*np.mean([r['won'] for r in w]):.0f} %, average {np.mean([r['ret'] for r in w]):+.1f} %")
print("\n== forecast pT against winning")
F = [r for r in U if r["pT"] is not None]
for lo, hi in ((0, .3), (.3, .4), (.4, .5), (.5, 1.01)):
    v = [r for r in F if lo <= r["pT"] < hi]
    if v: print(f"    pT {lo:.1f}-{hi:.1f}: {len(v)} trades, said {100*np.mean([r['pT'] for r in v]):.0f}, won {100*np.mean([r['won'] for r in v]):.0f} %, touched +10 {100*np.mean([r['t10'] for r in v]):.0f} %")
