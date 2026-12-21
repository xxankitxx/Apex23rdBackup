"""a04 (15 Dec 2026): choosing the conductor by RESTING members during the day, replacing a rested member, and the
opposite (a winning member goes to the top). Offline, the engine's own account simulator through the shared kit.
    set APEX_PORT=8984 ; py -3.13 rest.py [quick]
Everything decided at a moment uses only trades FINISHED before that moment (the account's own closed trades, each
book's own paper trades, the board of all 120 books). The pool is looked at only when the account holds no trade
(the simulator asks only then).

REST TRIGGERS (for a member of today's four)
  streak N   the member's last N trades FOR THE ACCOUNT that day all lost (N = 1, 2, 3); the count starts again after a rest
  paper X    the member's own paper result that day (its finished trades, alone) is below -X % (10, 20, 30)
  rank q     at least 60 (half) / 90 (quarter) of the 120 books have a better paper result today (a book with no
             finished trade counts as 0 %)
HOW LONG     day (from the first time the trigger is hit to the close), 30 / 60 / 120 minutes from each hit, and for
             paper/rank also "while" (rested exactly while the condition is true)
REPLACEMENT  none; a fixed exit twin; fam = the best book so far today of the member's own family (a09's families,
             profit > 0); any2 = the best book so far today of any family with at least 2 finished trades (profit > 0)
OPPOSITE     a member that is winning (paper up X %, or won its last 2 paper trades, or its last 2 account trades) is
             put first in the priority order (decides same-second ties only: the simulator gives the money to the first
             signal); "only" = while some member is winning, only winning members may trade."""
import json, os, sys, time
from bisect import bisect_left
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import kit as K                                   # noqa: E402
C, SR = K.C, K.SR
FOUR = K.FOUR; LEAD = "ts_c20_9y"
FAMJ = json.load(open(os.path.join(K.ROOT, "conductors13dec", "a09_families", "result.json")))
FAM = {b: v["family"] for b, v in FAMJ["books"].items()}
TWINS = {"ts_c20_9y": ["c20_9y", "c20_9s", "pgb_c20_9y", "rx_c20_9y", "st15_c20_9y"],
         "spot_orb45": ["spot_orb45_r005", "spot_orb45_r003"],
         "apex_edge": ["edge_bracket_only", "edge_gate_trail", "edge_gate_only"]}
INF = float("inf")


class Pre:
    """what is known about one day, indexed by time"""
    def __init__(self, d):
        self.d = d; self.D = C.load()[d]["books"]; self.bd = K.board(d)
        self.paper = {}                              # member -> (outs, cum % after each, ret of each)
        for m in FOUR:
            ts = sorted(K.book_day(d, m), key=lambda t: float(t["t_out"])); g = 1.0; o, c, r = [], [], []
            for t in ts:
                g *= 1.0 + float(t["ret_pct"]) / 100.0; o.append(float(t["t_out"])); c.append(100.0 * (g - 1.0)); r.append(float(t["ret_pct"]))
            self.paper[m] = (o, c, r)
        outs = self.bd.outs; g = {}; nb = len(K.BOOKS)
        self.rank = {(m, q): [False] for m in FOUR for q in (60, 90)}
        for u in self.bd.closed:
            g[u["book"]] = g.get(u["book"], 1.0) * (1.0 + float(u["ret_pct"]) / 100.0)
            for m in FOUR:
                gm = g.get(m, 1.0); better = sum(v > gm + 1e-12 for v in g.values()) + ((nb - len(g)) if gm < 1.0 - 1e-12 else 0)
                self.rank[(m, 60)].append(better >= 60); self.rank[(m, 90)].append(better >= 90)
        self.rank_trips = {k: [outs[n - 1] for n in range(1, len(v)) if v[n] and not v[n - 1]] for k, v in self.rank.items()}
        self.same = {}                               # trigger second -> [(book, trade)]
        for u in K.trades(d):
            self.same.setdefault(u["_tr"], []).append((u["book"], u))

    def paper_now(self, m, now):
        o, c, r = self.paper[m]; n = bisect_left(o, now)
        return (c[n - 1] if n else 0.0), r[:n]

    def paper_trips(self, m, x):
        o, c, _ = self.paper[m]; out = []; prev = False
        for t, v in zip(o, c):
            cur = v < -x
            if cur and not prev:
                out.append(t)
            prev = cur
        return out


PRE = {}


def streak_trips(closed, m, n):
    run, out = 0, []
    for x in closed:
        if x.get("src") != m:
            continue
        if (x.get("pnl_rs") or 0) <= 0:
            run += 1
            if run >= n:
                out.append(float(x["t_out"])); run = 0
        else:
            run = 0
    return out


def rested(P, cfg, m, now, closed):
    kind, val = cfg["trig"]; dur = cfg["dur"]
    if kind == "streak":
        trips = streak_trips(closed, m, val)
    elif kind == "paper":
        if dur == "while":
            return P.paper_now(m, now)[0] < -val
        trips = [t for t in P.paper_trips(m, val) if t < now]
    else:
        if dur == "while":
            return P.rank[(m, val)][bisect_left(P.bd.outs, now)]
        trips = [t for t in P.rank_trips[(m, val)] if t < now]
    if not trips:
        return False
    if dur == "day":
        return True
    return any(now < t + 60.0 * dur for t in trips)


def hot(P, cfg, m, now, closed):
    kind, val = cfg["promote"]
    if kind == "paper":
        return P.paper_now(m, now)[0] >= val
    if kind == "won2p":
        r = P.paper_now(m, now)[1]
        return len(r) >= 2 and r[-1] > 0 and r[-2] > 0
    mine = [x for x in closed if x.get("src") == m]
    return len(mine) >= 2 and (mine[-1].get("pnl_rs") or 0) > 0 and (mine[-2].get("pnl_rs") or 0) > 0


def pool_state(P, cfg, now, closed, cache):
    key = (now, len(closed))
    if key in cache:
        return cache[key]
    R, repl = [], {}
    if cfg.get("trig"):
        R = [m for m in cfg["subject"] if rested(P, cfg, m, now, closed)]
        mode = cfg["repl"]
        if mode != "none" and R:
            st = P.bd.standings(now) if mode in ("fam", "any2") else None
            for m in R:
                b = None
                if mode == "twin":
                    b = cfg["twin"].get(m)
                    if b not in P.D:
                        b = None
                elif mode == "fam":
                    b = next((r[1] for r in st if r[0] > 0 and r[1] not in FOUR and FAM.get(r[1]) == FAM.get(m) and r[1] not in repl.values()), None)
                elif mode == "any2":
                    b = next((r[1] for r in st if r[0] > 0 and r[2] >= 2 and r[1] not in FOUR and r[1] not in repl.values()), None)
                if b:
                    repl[m] = b
    H = [m for m in FOUR if hot(P, cfg, m, now, closed)] if cfg.get("promote") else []
    if len(H) > 1:
        H.sort(key=lambda m: (-P.paper_now(m, now)[0], FOUR.index(m)))
    cache[key] = (set(R), repl, H)
    return cache[key]


def run_day(d, cfg, stats):
    P = PRE[d]; D = P.D; cache = {}
    names = []
    for m in FOUR:
        names.append(m)
        if cfg.get("repl") == "twin" and cfg["twin"].get(m) in D:
            names.append(cfg["twin"][m])
    if cfg.get("repl") == "fam":
        names += [b for b in K.BOOKS if b in D and b not in names and FAM.get(b) in {FAM.get(m) for m in cfg["subject"]}]
    elif cfg.get("repl") == "any2":
        names += [b for b in K.BOOKS if b in D and b not in names]
    names = [n for n in names if n in D]
    pos = {n: i for i, n in enumerate(names)}

    def base(trig, b, t, closed):
        R, repl, H = pool_state(P, cfg, trig, closed, cache)
        lead = repl.get(LEAD); extra = tuple(v for k, v in repl.items() if k != LEAD)
        if b in FOUR:
            if b in R:
                return "rested"
            if cfg.get("only") and H and b not in H:
                return "not a winning member now"
        elif b not in repl.values():
            return "not in the pool now"
        return K.live_rule(d, {"book": b, "tier": 1}, t, closed, trig, lead=lead, extra=extra)

    def admit(trig, m, t, closed, books):
        b = m["book"]; msg = base(trig, b, t, closed)
        if msg or not cfg.get("promote") or cfg.get("only"):
            return msg
        H = pool_state(P, cfg, trig, closed, cache)[2]
        if not H:
            return None
        dyn = lambda x: (H.index(x) if x in H else len(H) + pos.get(x, 999))
        for ob, ot in P.same.get(trig, ()):
            if ob != b and ob in pos and dyn(ob) < dyn(b) and pos[ob] > pos[b] and base(trig, ob, ot, closed) is None:
                stats["tie_flips"] = stats.get("tie_flips", 0) + 1
                return "priority to a winning member"
        return None
    bk = {n: {"trades": D[n]} for n in names}
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(d, bk, mem, pos, reg=SR.REG, admit=admit)["trades"]


def key(t):
    return (t.get("src"), float(t["t_in"]))


def diff(by, f):
    """trades of today's four that the rule did not take, and trades it took that the four did not"""
    o = {"removed": 0, "removed_lost": 0, "removed_won": 0, "added": 0, "added_lost": 0, "added_won": 0,
         "added_by_four_books": 0, "added_by_other_books": 0}
    for d in K.DAYS:
        a = {key(t): t for t in f[d]}; b = {key(t): t for t in by[d]}
        for k, t in a.items():
            if k not in b:
                o["removed"] += 1; o["removed_lost" if float(t["exit"]) <= float(t["entry"]) else "removed_won"] += 1
        for k, t in b.items():
            if k not in a:
                o["added"] += 1; o["added_lost" if float(t["exit"]) <= float(t["entry"]) else "added_won"] += 1
                o["added_by_four_books" if t["src"] in FOUR else "added_by_other_books"] += 1
    return o


def short(sc):
    return {k: sc[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10",
                               "days_better_than_four", "days_worse_than_four")}


def variants():
    V = []
    trigs = [("streak", n) for n in (1, 2, 3)] + [("paper", x) for x in (10, 20, 30)] + [("rank", q) for q in (60, 90)]
    def durs(tg):
        return ["day", 30, 60, 120] + ([] if tg[0] == "streak" else ["while"])
    def nm(tg, du):
        return f"{tg[0]}{tg[1]}_{du}"
    for tg in trigs:
        for du in durs(tg):
            base = {"trig": tg, "dur": du}
            V.append((f"rest_all_none_{nm(tg, du)}", "rest_all_none", dict(base, subject=tuple(FOUR), repl="none")))
            for m in FOUR:
                V.append((f"rest_{m}_none_{nm(tg, du)}", "rest_one_none", dict(base, subject=(m,), repl="none")))
            for m, tw in TWINS.items():
                for b in tw:
                    V.append((f"twin_{m}>{b}_{nm(tg, du)}", "twin_one", dict(base, subject=(m,), repl="twin", twin={m: b})))
            for i in range(5):
                tw = {"ts_c20_9y": TWINS["ts_c20_9y"][i], "spot_orb45": TWINS["spot_orb45"][i % 2], "apex_edge": TWINS["apex_edge"][i % 3]}
                V.append((f"twin_all_{tw['ts_c20_9y']}+{tw['spot_orb45']}+{tw['apex_edge']}_{nm(tg, du)}", "twin_all",
                          dict(base, subject=tuple(FOUR), repl="twin", twin=tw)))
            for mode in ("fam", "any2"):
                V.append((f"{mode}_all_{nm(tg, du)}", mode + "_all", dict(base, subject=tuple(FOUR), repl=mode)))
                V.append((f"{mode}_leader_{nm(tg, du)}", mode + "_leader", dict(base, subject=(LEAD,), repl=mode)))
    pro = [("paper", x) for x in (5, 10, 20, 30, 50)] + [("won2p", 0), ("won2a", 0)]
    for p in pro:
        V.append((f"promote_{p[0]}{p[1]}", "promote", {"promote": p}))
        V.append((f"only_{p[0]}{p[1]}", "only_winners", {"promote": p, "only": True}))
    return V


def main():
    quick = len(sys.argv) > 1 and sys.argv[1] == "quick"
    t0 = time.time()
    f = K.four_days(); sc0 = K.evaluate(f)
    print(K.line("TODAY'S FOUR", sc0), flush=True)
    assert sc0["all36"]["end_rs"] == 339132844 and sc0["all36"]["trades"] == 257 and sc0["all36"]["lost"] == 115
    assert sc0["live10"]["end_rs"] == 283326 and sc0["live10"]["trades"] == 65 and sc0["live10"]["lost"] == 31
    for d in K.DAYS:
        PRE[d] = Pre(d)
    chk = {d: run_day(d, {}, {}) for d in K.DAYS}                 # my runner with no rule = today's four, to the trade
    assert all([key(t) for t in chk[d]] == [key(t) for t in f[d]] for d in K.DAYS), "runner differs from the kit"
    ties = sum(1 for d in K.DAYS for s, l in PRE[d].same.items() if len({b for b, _ in l if b in FOUR}) > 1)
    print("pre done", round(time.time() - t0), "s | seconds on which two of the four signal together:", ties, flush=True)
    V = variants()
    if quick:
        V = V[::40]
    out = {"note": __doc__, "four": dict(short(sc0), diff=diff(f, f)), "same_second_ties_of_the_four": ties, "variants": {}}
    BY = {}
    for i, (name, grp, cfg) in enumerate(V):
        st = {}
        by = {d: run_day(d, cfg, st) for d in K.DAYS}
        sc = K.evaluate(by)
        out["variants"][name] = dict(short(sc), group=grp, cfg={k: (list(v) if isinstance(v, tuple) else v) for k, v in cfg.items()}, diff=diff(by, f), **st)
        BY[name] = by
        if i % 50 == 0:
            print(i, len(V), round(time.time() - t0), "s", K.line(name, sc), flush=True)
    out["run_seconds"] = round(time.time() - t0)
    json.dump(out, open(os.path.join(HERE, "summary_quick.json" if quick else "summary.json"), "w"), indent=1, default=str)
    import pickle
    pickle.dump(BY, open(os.path.join(HERE, "by_quick.pkl" if quick else "by.pkl"), "wb"))
    print("done", len(V), "variants", out["run_seconds"], "s")


if __name__ == "__main__":
    main()
