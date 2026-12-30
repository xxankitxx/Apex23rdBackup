"""30 Dec 2026: every book, group and account ranked by FEWEST LOSSES on the recorded sessions. Reads data/paper only; no replay.
A trade is lost when its result at rule prices, less COST (spread and charges, docs/193), is not above zero."""
import json, glob, os, sys, itertools, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "D:/ApexOptions")
COST = 0.52; R = "D:/ApexOptions/"
days = [os.path.basename(f)[:10] for f in sorted(glob.glob(R + "data/paper/2026-??-??.json"))]
days = [d for d in days if d >= "2026-10-28"]
ACC = ("conductor", "trial_"); SKIP = {"RAW", "random_entry"}

def load():
    X = {}
    for i, d in enumerate(days):
        j = json.load(open(R + f"data/paper/{d}.json", encoding="utf-8")); B = j.get("books") or j
        for b, v in B.items():
            if isinstance(v, dict):
                X.setdefault(b, {})[i] = sorted((t["t_in"], t["t_out"], t["ret_pct"] - COST, t["strike"], t["rr"]) for t in v.get("trades") or [] if t.get("t_out") and t.get("ret_pct") is not None)
    # Opening range with the right 09:15-10:00 range up to 24 Dec (docs/191, 193): those trades are already after costs
    from datetime import datetime
    o = pickle.load(open(R + "research/loss30/orb_right.pkl", "rb"))
    for b in ("spot_orb45", "spot_orb45_r002", "spot_orb45_r003", "spot_orb45_r005"):
        for i, d in enumerate(days):
            if d > "2026-12-24" or i not in X.get(b, {}): continue
            t0 = datetime.fromisoformat(d + "T09:15:00+05:30").timestamp(); side = {t[4] for t in X[b][i]}
            X[b][i] = sorted((t0 + t["a"], t0 + t["z"], t["cost"], t["strike"], t["rr"]) for t in o if t["day"] == d and (b == "spot_orb45" or t["rr"] in side))
    return X

def stat(per):                      # per: {day index: [results]}
    a = np.array([x for v in per.values() for x in v]); D = np.array([np.prod([1 + x / 100 for x in v]) - 1 for v in per.values() if v])
    if not len(a): return None
    return dict(n=len(a), lost=int((a <= 0).sum()), rate=100 * (a <= 0).mean(), avg=a.mean(), days=len(per), traded=len(D), dlost=int((D < 0).sum()), wd=100 * D.min(), fresh=D.sum(), no3=np.sort(D)[:-3].sum(), big=a.min())

def walk(X, g, dd):                 # one position at a time; the first book of the group wins a tie
    out = {}
    for d in dd:
        q = sorted((t[0], k, t[1], t[2]) for k, b in enumerate(g) for t in X[b].get(d, ())); free = 0; r = []
        for a, _, z, x in q:
            if a > free: r.append(x); free = z
        out[d] = r
    return out

def line(name, s): return f"{name:52} lost {s['lost']:4}/{s['n']:4} {s['rate']:5.1f} %  avg {s['avg']:+6.2f}  days lost {s['dlost']:2}/{s['days']:2} worst day {s['wd']:+6.1f}  Rs lakh made {s['fresh']:+6.2f}  w/o best 3 days {s['no3']:+6.2f}"

G = None
def init(x): global G; G = x
def job(a): g, dd = a; return g, {n: stat(walk(G, g, v)) for n, v in dd.items()}

if __name__ == "__main__":
    X = load(); s17 = days.index("2026-11-17"); al = list(range(s17, len(days))); h = len(al) // 2; A, B = al[:h], al[h:]
    print("sessions", len(al), days[s17], "to", days[-1], "| halves split at", days[B[0]])
    print("\n-- the live pair and its parts, all sessions from 28 Oct")
    full = list(range(len(days)))
    for g in (("apex_edge",), ("spot_orb45",), ("apex_edge", "spot_orb45")): print(line("+".join(g), stat(walk(X, g, full))))
    P2 = ("apex_edge", "spot_orb45"); F4 = ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk"); sub = lambda a, b="2099": [i for i, d in enumerate(days) if a <= d <= b]
    print("\n-- two books against the old four, same sessions")
    for nm, dd in (("2 Dec to 30 Dec", sub("2026-12-02")), ("16 Dec to 30 Dec", sub("2026-12-16"))):
        for lab, g in (("pair", P2), ("four", F4), ("pair+Leader", P2 + ("ts_c20_9y",)), ("pair+Breakout", P2 + ("noise_brk",))): print(nm, line(lab, stat(walk(X, g, dd))))
        for b in F4: print("     alone", line(b, stat(walk(X, (b,), dd))))
    print("-- the live account itself"); act = lambda b, dd: stat({d: [t[2] for t in X[b].get(d, [])] for d in dd if d in X[b]})
    print(line("as traded, 9 Nov to 23 Dec", act("conductor", sub("2026-11-09", "2026-12-23")))); print(line("as traded, the pair, from 24 Dec", act("conductor", sub("2026-12-24")))); print(line("old rules (y23), from 24 Dec", act("conductor_y23", sub("2026-12-24"))))
    bk = [b for b in X if not b.startswith(ACC) and b not in SKIP and sum(i in X[b] for i in al) == len(al)]
    late = [b for b in X if not b.startswith(ACC) and b not in SKIP and b not in bk]
    print("\nbooks with the whole period:", len(bk), "| started later:", len(late))
    S = {b: stat({d: [t[2] for t in X[b][d]] for d in al}) for b in bk}; S = {b: s for b, s in S.items() if s}
    ok = [b for b in S if S[b]["n"] >= 20]
    print("-- fewest losses, 20+ trades"); [print(line(b, S[b])) for b in sorted(ok, key=lambda b: S[b]["rate"])[:16]]
    print("-- most money"); [print(line(b, S[b])) for b in sorted(ok, key=lambda b: -S[b]["fresh"])[:12]]
    print("books over 50 % won:", sum(S[b]["rate"] < 50 for b in ok), "of", len(ok), "| with a profit:", sum(S[b]["fresh"] > 0 for b in ok))
    print("-- live since 2 Dec or later"); [print(line(f"{b} (from {days[min(X[b])]})", s)) for b in late for s in [stat({d: [t[2] for t in v] for d, v in X[b].items()})] if s and s["n"] >= 8]
    print("\n-- accounts, whole period"); ac = {b: stat({d: [t[2] for t in X[b].get(d, [])] for d in al if d in X[b]}) for b in X if b.startswith(ACC)}
    for b in sorted((b for b in ac if ac[b]), key=lambda b: ac[b]["rate"]): print(line(f"{b} (from {days[min(X[b])][5:]})", ac[b]))
    # one name for books that are nearly the same trades
    key = {b: {(d, t[3], t[4], round(t[0] / 5)) for d in al for t in X[b][d]} for b in ok}; rep = []
    for b in sorted(ok, key=lambda b: -S[b]["fresh"]):
        if all(len(key[b] & key[r]) < .8 * min(len(key[b]), len(key[r])) for r in rep) or b in ("apex_edge", "spot_orb45", "ts_c20_9y"): rep.append(b)
    top = sorted(rep, key=lambda b: S[b]["rate"])[:22] + sorted(rep, key=lambda b: -S[b]["fresh"])[:22]; top = list(dict.fromkeys(top + ["apex_edge", "spot_orb45", "ts_c20_9y"]))
    gs = [g for g in itertools.combinations(rep, 2)] + [g for n in (3, 4) for g in itertools.combinations(top[:26], n)]
    # Pullback and Opening range lead when they are in the group, as in the live account
    lead = {"apex_edge": 0, "spot_orb45": 1}; gs = [tuple(sorted(g, key=lambda b: (lead.get(b, 9), S[b]["rate"]))) for g in gs]
    print("\ndistinct books", len(rep), "groups tried", len(gs), flush=True)
    dd = {"all": al, "A": A, "B": B}
    with Pool(8, init, ({b: X[b] for b in rep},)) as p: W = [w for w in p.imap_unordered(job, [(g, dd) for g in gs], chunksize=100) if w[1]["all"] and w[1]["A"] and w[1]["B"]]
    P = job.__globals__["stat"]; pair = {n: P(walk(X, ("apex_edge", "spot_orb45"), v)) for n, v in dd.items()}
    for n in dd: print(line("LIVE PAIR " + n, pair[n]))
    big = [w for w in W if w[1]["all"]["n"] >= 40]
    print("-- groups, fewest losses, 40+ trades"); [print(line("+".join(g), s["all"])) for g, s in sorted(big, key=lambda w: w[1]["all"]["rate"])[:10]]
    good = [w for w in big if w[1]["all"]["fresh"] >= pair["all"]["fresh"]]
    print("-- groups making at least the pair's money:", len(good)); [print(line("+".join(g), s["all"])) for g, s in sorted(good, key=lambda w: w[1]["all"]["rate"])[:8]]
    print("-- groups, most money"); [print(line("+".join(g), s["all"])) for g, s in sorted(big, key=lambda w: -w[1]["all"]["fresh"])[:6]]
    print("\n== picked on the first half only, then judged on the second")
    for nm, f in (("fewest losses", lambda s: s["rate"]), ("most money", lambda s: -s["fresh"])):
        t = sorted([w for w in W if w[1]["A"]["n"] >= 20], key=lambda w: f(w[1]["A"]))[:20]
        print(nm, "top 20: first half loss rate", round(np.mean([w[1]["A"]["rate"] for w in t]), 1), "-> second", round(np.mean([w[1]["B"]["rate"] for w in t]), 1), "| avg trade", round(np.mean([w[1]["A"]["avg"] for w in t]), 2), "->", round(np.mean([w[1]["B"]["avg"] for w in t]), 2), "| groups with a profit after:", sum(w[1]["B"]["fresh"] > 0 for w in t), "of 20")
        print("   the winner:", line("+".join(t[0][0]), t[0][1]["B"]))
    print("groups that beat the pair on losses AND money in BOTH halves:"); [print(line("+".join(g), s["all"])) for g, s in W if all(s[k]["rate"] < pair[k]["rate"] and s[k]["fresh"] > pair[k]["fresh"] for k in "AB")]
    rng = np.random.default_rng(1); w2 = walk(X, P2, al); v = [np.array(x) for x in w2.values()]; bs = []
    for _ in range(4000):
        q = np.concatenate([v[i] for i in rng.integers(0, len(v), len(v))]); bs.append((100 * (q <= 0).mean(), q.mean()))
    print("pair, 90 % range by days: loss rate", np.percentile([b[0] for b in bs], (5, 95)).round(1), "avg trade", np.percentile([b[1] for b in bs], (5, 95)).round(2))
    print("all groups, second half: middle loss rate", round(np.median([w[1]["B"]["rate"] for w in W]), 1), "| pair beaten on losses by", sum(w[1]["B"]["rate"] < pair["B"]["rate"] for w in W), "of", len(W), "and on both by", sum(w[1]["B"]["rate"] < pair["B"]["rate"] and w[1]["B"]["fresh"] > pair["B"]["fresh"] for w in W))
