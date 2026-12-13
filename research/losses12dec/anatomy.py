"""12 Dec: the losing trades of today's account taken apart. Reads out/acct.pkl (build.py). Prints; writes out/joined.pkl."""
import collections, os, pickle, statistics as st, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
A = pickle.load(open(os.path.join(OUT, "acct.pkl"), "rb"))
T = []
for t in A["trades"]:
    src = [x for x in A["books"][t["day"]].get(t["src"], []) if abs(x["t_in"] - t["t_in"]) < 1.5 and x["key"] == t["key"]]
    x = src[0] if src else {}
    e = float(t["entry"]); r = float(t["ret_pct"])
    wh = (x.get("weather_hold") or [{}])[-1]
    T.append(dict(day=t["day"], kind=t["kind"], src=t["src"], key=t["key"], rr=t["rr"], t_in=t["t_in"], t_out=t["t_out"], ret=r, lost=r <= 0,
                  reason=("BOOK at a level" if str(t.get("reason") or "").startswith("BOOK at") else str(t.get("reason") or "").replace("COUNCIL ", "")), hold=(t["t_out"] - t["t_in"]) / 60.0, entry=e,
                  peak=(100.0 * x["peak_pts"] / e) if x.get("peak_pts") is not None else None,
                  worst=(100.0 * x["worst_pts"] / e) if x.get("worst_pts") is not None else None,
                  t_peak=wh.get("time_to_peak_s"), fut_fav=wh.get("fut_fav_pts"), fut_best=wh.get("fut_best_fav_pts"),
                  a_delta=wh.get("attr_delta_pts"), a_theta=wh.get("attr_theta_pts"), a_res=wh.get("attr_resid_pts"),
                  slip=x.get("fill_slip"), fdelay=x.get("fill_delay_s"), xdelay=x.get("exit_fill_delay_s"), ret_mid=x.get("ret_pct_mid"),
                  spread_in=(float(x["entry_ask"]) - float(x["entry_bid"])) / e * 100 if x.get("entry_ask") and x.get("entry_bid") else None,
                  expiry_day=t["key"].split("|")[2] == t["day"], dte=x.get("dte_in"), delta=x.get("delta_in"), seq=t["seq"],
                  time_in=t.get("time_in") or __import__("datetime").datetime.fromtimestamp(t["t_in"], __import__("datetime").timezone(__import__("datetime").timedelta(hours=5, minutes=30))).strftime("%H:%M:%S"), x=x))
pickle.dump(T, open(os.path.join(OUT, "joined.pkl"), "wb"))
L = [t for t in T if t["lost"]]; W = [t for t in T if not t["lost"]]
def s(v): return sum(v)
print(f"ALL {len(T)} trades, {len(L)} lost, {len(W)} won | winners sum {s(t['ret'] for t in W):+.1f} losers sum {s(t['ret'] for t in L):+.1f} | avg win {st.mean(t['ret'] for t in W):+.2f} avg loss {st.mean(t['ret'] for t in L):+.2f} median loss {st.median(t['ret'] for t in L):+.2f}")
def tab(name, keyf, rows=T):
    print(f"\n== by {name}")
    g = collections.defaultdict(list)
    for t in rows: g[keyf(t)].append(t)
    for k in sorted(g, key=lambda k: s(t["ret"] for t in g[k] if t["lost"])):
        v = g[k]; l = [t for t in v if t["lost"]]; w = [t for t in v if not t["lost"]]
        print(f"  {str(k):34s} n {len(v):3d} lost {len(l):3d} ({100*len(l)/len(v):3.0f} %) losers sum {s(t['ret'] for t in l):+8.1f} avg {st.mean([t['ret'] for t in l]) if l else 0:+6.2f} | winners sum {s(t['ret'] for t in w):+8.1f} avg {st.mean([t['ret'] for t in w]) if w else 0:+6.2f} | net {s(t['ret'] for t in v):+8.1f}")
QUIET = len(sys.argv) > 1
tab("hour in", lambda t: t["time_in"][:2])
tab("trade number of the day", lambda t: min(t["seq"] + 1, 6))
print("\n== loss size")
tot = s(t["ret"] for t in L)
for lo, hi, nm in ((-2, 0.0001, "0 to -2 (scratch)"), (-5, -2, "-2 to -5"), (-10, -5, "-5 to -10"), (-15, -10, "-10 to -15"), (-100, -15, "worse than -15")):
    v = [t for t in L if lo < t["ret"] <= hi] if hi < 0.001 and lo != -2 else [t for t in L if lo < t["ret"] <= 0] if lo == -2 else []
    v = [t for t in L if (lo < t["ret"] <= hi)] if lo != -2 else [t for t in L if t["ret"] > -2]
    print(f"  {nm:20s} n {len(v):3d} sum {s(t['ret'] for t in v):+8.1f} share of all loss {100*s(t['ret'] for t in v)/tot:4.0f} %  by book {dict(collections.Counter(t['src'] for t in v))}")
P = [t for t in T if t["peak"] is not None]
print(f"\n== path facts (trades with a recorded peak and worst point: {len(P)} of {len(T)}; the stand-in Breakout trades have none)")
LP = [t for t in P if t["lost"]]; WP = [t for t in P if not t["lost"]]
for th in (1, 2, 3, 5, 8, 10, 15, 20):
    print(f"  losers that had shown +{th:2d} % or more: {sum(t['peak'] >= th for t in LP):3d} of {len(LP)}   | winners that had been -{th:2d} % or worse: {sum(t['worst'] <= -th for t in WP):3d} of {len(WP)}")
print(f"  losers: median peak {st.median(t['peak'] for t in LP):+.1f} %, median worst {st.median(t['worst'] for t in LP):+.1f} %, median minutes held {st.median(t['hold'] for t in LP):.1f}")
print(f"  winners: median peak {st.median(t['peak'] for t in WP):+.1f} %, median worst {st.median(t['worst'] for t in WP):+.1f} %, median minutes held {st.median(t['hold'] for t in WP):.1f}")
for nm, f in (("held under 3 min", lambda t: t["hold"] < 3), ("3-10 min", lambda t: 3 <= t["hold"] < 10), ("10-30 min", lambda t: 10 <= t["hold"] < 30), ("30-90", lambda t: 30 <= t["hold"] < 90), ("over 90", lambda t: t["hold"] >= 90)):
    v = [t for t in T if f(t)]
    print(f"  {nm:18s} n {len(v):3d} lost {sum(t['lost'] for t in v):3d} net {s(t['ret'] for t in v):+8.1f}")
print("\n== where a loser's money went (premium points; trades with an exit mark)")
for b in ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk"):
    v = [t for t in LP if t["src"] == b and t["a_delta"] is not None]
    if v:
        tp = s(t["x"]["pnl_pts"] for t in v)
        print(f"  {b:11s} n {len(v):3d} points lost {tp:8.1f}: index move {s(t['a_delta'] for t in v):8.1f} ({100*s(t['a_delta'] for t in v)/tp:3.0f} %), time decay {s(t['a_theta'] for t in v):7.1f} ({100*s(t['a_theta'] for t in v)/tp:3.0f} %), rest (volatility, spread, fill) {tp - s(t['a_delta'] for t in v) - s(t['a_theta'] for t in v):7.1f}")
        print(f"              index against the trade at exit on {sum((t['fut_fav'] or 0) < 0 for t in v)} of {len(v)}; index never went the trade's way at all (best favourable move under 3 points) on {sum((t['fut_best'] or 0) < 3 for t in v)}")
print("\n== days")
g = collections.defaultdict(list)
for t in T: g[t["day"]].append(t)
dl = sorted(g, key=lambda d: s(t["ret"] for t in g[d] if t["lost"]))
for d in dl[:8]:
    v = g[d]; print(f"  {d} {v[0]['kind']:6s} trades {len(v):2d} lost {sum(t['lost'] for t in v):2d} losers sum {s(t['ret'] for t in v if t['lost']):+7.1f} winners sum {s(t['ret'] for t in v if not t['lost']):+7.1f}")
print(f"  the 5 days with the most loss hold {100*s(s(t['ret'] for t in g[d] if t['lost']) for d in dl[:5])/tot:.0f} % of all loss; days with 0 losers: {sum(1 for d in g if not any(t['lost'] for t in g[d]))} of {len(g)}")
print("\n== after the previous account trade")
for d in g:
    v = sorted(g[d], key=lambda t: t["t_in"])
    for i, t in enumerate(v):
        t["prev"] = None if i == 0 else ("after a loss" if v[i - 1]["lost"] else "after a win")
        t["gap"] = None if i == 0 else (t["t_in"] - v[i - 1]["t_out"]) / 60.0
        t["same_side_prev"] = None if i == 0 else t["rr"] == v[i - 1]["rr"]
        t["same_key_prev"] = None if i == 0 else t["key"] == v[i - 1]["key"]
tab("previous result", lambda t: t["prev"] or "first of the day")
tab("previous result x side", lambda t: (t["prev"] or "first", "same side" if t["same_side_prev"] else "other side" if t["same_side_prev"] is not None else ""))
tab("minutes since the last exit", lambda t: "first" if t["gap"] is None else "under 2" if t["gap"] < 2 else "2-10" if t["gap"] < 10 else "10-30" if t["gap"] < 30 else "over 30")
print("\n== costs (live and replay fills with a recorded mid)")
v = [t for t in T if t["ret_mid"] is not None]
print(f"  n {len(v)}: result at the fill {s(t['ret'] for t in v):+.1f}, at the mid prices {s(t['ret_mid'] for t in v):+.1f}; losers that are winners at mid: {sum(1 for t in v if t['lost'] and t['ret_mid'] > 0)}; entry spread median {st.median(t['spread_in'] for t in v if t['spread_in'] is not None):.2f} %")
pickle.dump(T, open(os.path.join(OUT, "joined.pkl"), "wb"))
