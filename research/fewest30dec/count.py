"""30 Dec 2026: every book, group and account ranked by FEWEST LOSSES. Reads saved paper and corrected ORB rows.
A trade is lost when its result at rule prices, less COST (spread and charges, docs/193), is not above zero."""
import json, sys, itertools, pickle, numpy as np
from datetime import datetime
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.fewest30dec.opening import correct_opening
COST = 0.52
PAPER = ROOT / "data/paper"
days = sorted(p.stem for p in PAPER.glob("20??-??-??.json") if "2026-10-28" <= p.stem <= "2026-12-30")
ACC = ("conductor", "trial_"); SKIP = {"RAW", "random_entry"}
STUDY = tuple("2026-" + d for d in (
    "11-17 11-18 11-19 11-20 11-23 11-25 11-26 11-27 11-30 12-01 12-02 12-03 12-04 12-07 12-08 "
    "12-09 12-10 12-11 12-14 12-15 12-16 12-17 12-18 12-21 12-22 12-23 12-24 12-28 12-29 12-30"
).split())

def load(sessions=days):
    X = {}
    with (ROOT / "research/loss30/orb_right.pkl").open("rb") as f:
        corrected = pickle.load(f)
    for i, d in enumerate(sessions):
        midnight = datetime.fromisoformat(d + "T00:00:00+05:30").timestamp()
        j = json.loads((PAPER / f"{d}.json").read_bytes())
        recorded = {b: v.get("trades") or [] for b, v in (j.get("books") or j).items() if isinstance(v, dict)}
        for b, trades in correct_opening(d, recorded, corrected, COST).items():
            # A partial ledger is missing coverage, never a zero-trade session.
            if any(not t.get("t_in") or not t.get("t_out") or t.get("ret_pct") is None or
                   not np.isfinite(t["ret_pct"]) or
                   not midnight <= t["t_in"] <= t["t_out"] < midnight + 86400 for t in trades):
                continue
            X.setdefault(b, {})[i] = sorted(
                ((t["t_in"], t["t_out"], t["ret_pct"] - COST, t["strike"], t["rr"]) for t in trades),
                key=lambda t: t[0])
    return X

def stat(per):                      # per: {day index: [results]}
    a = np.array([x for v in per.values() for x in v]); D = np.array([np.prod([1 + x / 100 for x in v]) - 1 for v in per.values() if v])
    if not len(a): return None
    return dict(n=len(a), lost=int((a <= 0).sum()), rate=100 * (a <= 0).mean(), avg=a.mean(), days=len(per), traded=len(D), dlost=int((D < 0).sum()), wd=100 * D.min(), fresh=D.sum(), no3=np.sort(D)[:-3].sum(), big=a.min())

def walk(X, g, dd):                 # one position at a time; the first book of the group wins a tie
    out = {}
    for d in dd:
        q = sorted(((t[0], k, t[1], t[2]) for k, b in enumerate(g) for t in X[b].get(d, ())),
                   key=lambda row: row[:2])  # never break a tie with the later exit or P&L
        free = 0; r = []
        for a, _, z, x in q:
            if a > free: r.append(x); free = z
        out[d] = r
    return out

def line(name, s): return f"{name:52} lost {s['lost']:4}/{s['n']:4} {s['rate']:5.1f} %  avg {s['avg']:+6.2f}  days lost {s['dlost']:2}/{s['days']:2} worst day {s['wd']:+6.1f}  Rs lakh made {s['fresh']:+6.2f}  w/o best 3 days {s['no3']:+6.2f}"

G = None
def init(x): global G; G = x
def job(a): g, dd = a; return g, {n: stat(walk(G, g, v)) for n, v in dd.items()}


def halves(sessions):
    """Fixed Doc 244 dates. Addition or loss of a session must not move the split."""
    A = [i for i, d in enumerate(sessions) if "2026-11-17" <= d <= "2026-12-08"]
    B = [i for i, d in enumerate(sessions) if "2026-12-09" <= d <= "2026-12-30"]
    if tuple(sessions[i] for i in A + B) != STUDY or list(sessions) != sorted(set(sessions)):
        raise ValueError("Doc 244 needs both complete chronological 15-session halves")
    return A, B


def candidates(X, sample, min_trades):
    """All choices, including overlap suppression and tie priority, use sample only."""
    scores = {}
    for b in sorted(X):
        if b.startswith(ACC) or b in SKIP or any(d not in X[b] for d in sample):
            continue
        s = stat({d: [t[2] for t in X[b][d]] for d in sample})
        if s and s["n"] >= min_trades:
            scores[b] = s
    keys = {b: {(d, t[3], t[4], round(t[0] / 5)) for d in sample for t in X[b][d]} for b in scores}
    rep = []
    for b in sorted(scores, key=lambda b: (-scores[b]["fresh"], b)):
        if b in ("apex_edge", "spot_orb45", "ts_c20_9y") or all(
                len(keys[b] & keys[r]) < .8 * min(len(keys[b]), len(keys[r])) for r in rep):
            rep.append(b)
    low = sorted(rep, key=lambda b: (scores[b]["rate"], b))[:22]
    top = list(dict.fromkeys(low + rep[:22]))[:26]
    lead = {"apex_edge": 0, "spot_orb45": 1}
    groups = [tuple(sorted(g, key=lambda b: (lead.get(b, 9), scores[b]["rate"], b)))
              for n in (2, 3, 4) for g in itertools.combinations(rep if n == 2 else top, n)]
    return rep, groups


def freeze(X, train):
    _, groups = candidates(X, train, 10)
    rows = []
    for g in groups:
        s = stat(walk(X, g, train))
        if s and s["n"] >= 20:
            rows.append((g, s))
    return {
        "20 picked for fewest losses": sorted(rows, key=lambda r: (r[1]["rate"], r[0]))[:20],
        "20 picked for most money": sorted(rows, key=lambda r: (-r[1]["fresh"], r[0]))[:20],
        "every group": rows,
    }


def measure(X, g, sample):
    """None = missing, {} = observed but inactive, otherwise a measured group."""
    if any(d not in X.get(b, {}) for b in g for d in sample):
        return None
    return stat(walk(X, g, sample)) or {}


def report_split(X, sessions):
    A, B = halves(sessions)
    new = [i for i, d in enumerate(sessions) if d > "2026-12-30"]
    print("Fixed first half 17 Nov to 8 Dec | second 9 to 30 Dec | additional", [sessions[i] for i in new])
    frozen = freeze(X, A)
    for label, selected in frozen.items():
        print(label, "selected", len(selected))
        if not selected:
            continue
        if label != "every group":
            print("  frozen order:", ["+".join(g) for g, _ in selected])
        for period, sample in (("first half", A), ("second half", B), ("additional", new)):
            if not sample:
                continue
            results = [s if sample is A else measure(X, g, sample) for g, s in selected]
            active = [s for s in results if s]
            print(" ", period, "missing", results.count(None), "inactive", results.count({}),
                  "in profit", sum(s["fresh"] > 0 for s in active), "among", len(active), "active")
            if active:
                print("   active group means: loss rate %.1f%%, average trade %+.2f%%" %
                      (np.mean([s["rate"] for s in active]), np.mean([s["avg"] for s in active])))
    pair = measure(X, ("apex_edge", "spot_orb45"), B)
    print(line("pair, second half", pair) if pair else "pair, second half missing or inactive")


if __name__ == "__main__":
    X = load(); A, B = halves(days); al = A + B; s17 = A[0]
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
    print("\nbooks with the whole period:", len(bk), "| partial coverage:", len(late))
    S = {b: stat({d: [t[2] for t in X[b][d]] for d in al}) for b in bk}; S = {b: s for b, s in S.items() if s}
    ok = [b for b in S if S[b]["n"] >= 20]
    print("-- fewest losses, 20+ trades"); [print(line(b, S[b])) for b in sorted(ok, key=lambda b: S[b]["rate"])[:16]]
    print("-- most money"); [print(line(b, S[b])) for b in sorted(ok, key=lambda b: -S[b]["fresh"])[:12]]
    print("books over 50 % won:", sum(S[b]["rate"] < 50 for b in ok), "of", len(ok), "| with a profit:", sum(S[b]["fresh"] > 0 for b in ok))
    print("-- incomplete books, observed days only"); [print(line(f"{b} (from {days[min(X[b])]})", s)) for b in late for s in [stat({d: [t[2] for t in v] for d, v in X[b].items() if d in al})] if s and s["n"] >= 8]
    print("\n-- accounts, whole period"); ac = {b: stat({d: [t[2] for t in X[b].get(d, [])] for d in al if d in X[b]}) for b in X if b.startswith(ACC)}
    for b in sorted((b for b in ac if ac[b]), key=lambda b: ac[b]["rate"]): print(line(f"{b} (from {days[min(X[b])][5:]})", ac[b]))
    print("Exploratory only. Groups below selected on all 30 sessions.")
    rep, gs = candidates(X, al, 20)
    print("\ndistinct books", len(rep), "groups tried", len(gs), flush=True)
    dd = {"all": al, "A": A, "B": B}
    with Pool(8, init, ({b: X[b] for b in rep},)) as p:
        W = [w for w in p.imap(job, [(g, dd) for g in gs], chunksize=100) if w[1]["all"]]
    pair = {n: measure(X, P2, v) for n, v in dd.items()}
    if not all(pair.values()):
        raise ValueError("Missing or inactive pair in the Doc 244 comparison")
    for n in dd: print(line("LIVE PAIR " + n, pair[n]))
    big = [w for w in W if w[1]["all"]["n"] >= 40]
    print("-- groups, fewest losses, 40+ trades"); [print(line("+".join(g), s["all"])) for g, s in sorted(big, key=lambda w: w[1]["all"]["rate"])[:10]]
    good = [w for w in big if w[1]["all"]["fresh"] >= pair["all"]["fresh"]]
    print("-- groups making at least the pair's money:", len(good)); [print(line("+".join(g), s["all"])) for g, s in sorted(good, key=lambda w: w[1]["all"]["rate"])[:8]]
    print("-- groups, most money"); [print(line("+".join(g), s["all"])) for g, s in sorted(big, key=lambda w: -w[1]["all"]["fresh"])[:6]]
    print("groups that beat the pair on losses AND money in BOTH halves:"); [print(line("+".join(g), s["all"])) for g, s in W if all(s[k] and s[k]["rate"] < pair[k]["rate"] and s[k]["fresh"] > pair[k]["fresh"] for k in "AB")]
    rng = np.random.default_rng(1); w2 = walk(X, P2, al); v = [np.array(x) for x in w2.values()]; bs = []
    for _ in range(4000):
        q = np.concatenate([v[i] for i in rng.integers(0, len(v), len(v))]); bs.append((100 * (q <= 0).mean(), q.mean()))
    print("pair, 90 % range by days: loss rate", np.percentile([b[0] for b in bs], (5, 95)).round(1), "avg trade", np.percentile([b[1] for b in bs], (5, 95)).round(2))
    active = [s["B"] for _, s in W if s["B"]]
    if active:
        better = [s for s in active if s["rate"] < pair["B"]["rate"]]
        print("Exploratory second half, active groups", len(active), "of", len(W),
              "| median loss rate", round(np.median([s["rate"] for s in active]), 1),
              "| pair beaten on losses by", len(better), "and on both by",
              sum(s["fresh"] > pair["B"]["fresh"] for s in better))
    print("\n== Independent selection on the first half only")
    report_split(X, days)
