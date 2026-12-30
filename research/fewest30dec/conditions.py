"""30 Dec 2026: the most profitable book and the fewest-loss book on every taped session, split by day type and market condition.
Sessions 21 Oct to 27 Nov come from the engine replays of docs/128, later ones from the live record. After 0.52 % a trade."""
import json, glob, os, pickle, collections, numpy as np
from datetime import datetime, date
R = "D:/ApexOptions/"; COST = 0.52
T = pickle.load(open(R + "research/conductors13dec/trades_full.pkl", "rb"))
D = {d: v["books"] for d, v in T.items() if v["src"] == "replay"}
for f in sorted(glob.glob(R + "data/paper/2026-??-??.json")):
    d = os.path.basename(f)[:10]
    if d > max(d for d, v in T.items() if v["src"] == "replay"):
        j = json.load(open(f, encoding="utf-8")); j = j.get("books") or j
        D[d] = {b: v.get("trades") or [] for b, v in j.items() if isinstance(v, dict)}
days = sorted(D); W = {}
for d in days:                                   # the day's own facts, from any trade's readings
    w = next((t["weather_trig"] for v in D[d].values() for t in v if t.get("weather_trig") and t["weather_trig"].get("expiry_day") is not None), {})
    W[d] = dict(exp=bool(w.get("expiry_day")), eve=bool(w.get("day_before_expiry")), wd=date.fromisoformat(d).weekday(), gap=w.get("gap_pts"))
o = pickle.load(open(R + "research/loss30/orb_right.pkl", "rb"))
for d in days:
    if d > "2026-12-24": continue
    t0 = datetime.fromisoformat(d + "T09:00:00+05:30").timestamp()
    for b in ("spot_orb45", "spot_orb45_r002", "spot_orb45_r003", "spot_orb45_r005"):
        old = D[d].get(b) or []; new = []
        for t in o:
            m = [x for x in old if x["rr"] == t["rr"]]
            if t["day"] == d and (b == "spot_orb45" or m):
                x = next((x for x in m if abs(x["t_in"] - t0 - t["a"]) < 300), None)
                new.append(dict(rr=t["rr"], t_in=t0 + t["a"], t_out=t0 + t["z"], ret_pct=t["cost"] + COST, reason=t["reason"], weather_trig=(x or {}).get("weather_trig"), regime=(x or {}).get("regime")))
        D[d][b] = new
def rows(b): return [(d, t["ret_pct"] - COST, t) for d in days for t in D[d].get(b) or [] if t.get("ret_pct") is not None and t.get("t_out")]
def st(r, nd=None):
    a = np.array([x[1] for x in r]); g = collections.defaultdict(lambda: 1.)
    for d, x, _ in r: g[d] *= 1 + x / 100
    v = np.array([x - 1 for x in g.values()])
    return dict(n=len(a), lost=int((a <= 0).sum()), avg=a.mean(), med=np.median(a), dl=int((v < 0).sum()), dn=len(v), money=v.sum(), no3=np.sort(v)[:-3].sum() if len(v) > 3 else np.nan, wd=100 * v.min(), top=a.max())
def pr(n, s): print(f"  {n:34} lost {s['lost']:3}/{s['n']:3} {100*s['lost']/s['n']:4.0f} %  avg {s['avg']:+6.2f}  days lost {s['dl']:2}/{s['dn']:2}  Rs lakh {s['money']:+6.2f}  w/o best 3 {s['no3']:+6.2f}  worst day {s['wd']:+5.0f}")
if __name__ == "__main__":
    print(len(days), "sessions", days[0], days[-1], "| expiry", [d[5:] for d in days if W[d]["exp"]], "| eve", [d[5:] for d in days if W[d]["eve"]], "| Fri", sum(W[d]["wd"] == 4 for d in days))
    al = [b for b in D[days[-1]] if not b.startswith(("conductor", "trial_")) and b not in ("RAW", "random_entry")]
    al = [b for b in al if sum(b in D[d] for d in days) == len(days) and len(rows(b)) >= 20]; S = {b: st(rows(b)) for b in al}
    print("books on every session", len(al)); print("MOST MONEY"); [pr(b, S[b]) for b in sorted(al, key=lambda b: -S[b]["money"])[:16]]
    print("MOST MONEY without best 3 days"); [pr(b, S[b]) for b in sorted(al, key=lambda b: -S[b]["no3"])[:6]]
    print("FEWEST LOSSES"); [pr(b, S[b]) for b in sorted(al, key=lambda b: S[b]["lost"] / S[b]["n"])[:14]]
    top = max(al, key=lambda b: S[b]["money"]); 
    for b in dict.fromkeys((top, "pm_c20_9y", "apex_edge", "spot_orb45_r003")):
        r = rows(b); print("\n=====", b, "missing days", [d for d in days if b not in D[d]][:3]); pr("all", st(r))
        w = lambda k: (lambda x: (x[2].get("weather_trig") or {}).get(k)); hm = lambda x: ((x[2]["t_in"] + 19800) % 86400) / 60
        best = sorted(((st([x for x in r if x[0] == d])["money"], d) for d in {x[0] for x in r}), reverse=True)[:4]; print("  best days", [(d, round(m, 2), "expiry" if W[d]["exp"] else "") for m, d in best])
        def cut(title, f):
            g = collections.defaultdict(list); [g[f(x)].append(x) for x in r]; print(" ", title); [pr("  " + str(k), st(g[k])) for k in sorted(g, key=str) if g[k]]
        cut("day type", lambda x: "1 expiry" if W[x[0]]["exp"] else "2 not expiry")
        for n, f in (("eve of expiry", lambda x: W[x[0]]["eve"]), ("Friday", lambda x: W[x[0]]["wd"] == 4), ("other normal (not eve, not Fri)", lambda x: not W[x[0]]["eve"] and W[x[0]]["wd"] != 4 and not W[x[0]]["exp"])):
            q = [x for x in r if f(x)]; pr(n, st(q)) if q else print("  ", n, "none")
        cut("half", lambda x: "first" if x[0] < days[len(days) // 2] else "second"); cut("side", lambda x: x[2]["rr"])
        N = [x for x in r if not W[x[0]]["exp"]] if len([x for x in r if W[x[0]]["exp"]]) > 15 else r
        print("  -- conditions at purchase", "(normal days only)" if N is not r else ""); r = N
        cut("regime", lambda x: w("regime")(x) or x[2].get("regime")); cut("time", lambda x: "before 10:30" if hm(x) < 630 else "10:30-12" if hm(x) < 720 else "after 12")
        v = lambda k, lim, a, b_: (lambda x: "no reading" if w(k)(x) is None else (a if w(k)(x) < lim else b_)); med = lambda k: np.median([w(k)(x) for x in r if w(k)(x) is not None])
        for k in ("vix", "er60", "breadth_dir", "range_vs_norm", "rv15_spot"): m = med(k); cut(f"{k} (middle {m:.2f})", v(k, m, "low", "high"))
        cut("gap at open", lambda x: "no reading" if W[x[0]]["gap"] is None else "under 60" if abs(W[x[0]]["gap"]) < 60 else "60+")
        cut("with the day's move", lambda x: "no reading" if w("day_move")(x) is None else w("day_move")(x) > 0)
