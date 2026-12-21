"""a07 (15 Dec 2026): clock schedules for the live conductor. Shared helpers.
A schedule = window edges (clock times) + for each window an ORDERED list of books. The account trades all day, one
trade at a time, all the money; a signal is taken only if its book is on the list of the window its TRIGGER falls in
(asked only while the account holds no trade, so the list never changes under an open trade), then the live account's
own yes/no (K.live_rule). In a window the Leader's place (same-side rule, no level-rejection) goes to ts_c20_9y when
listed, else to the window's first Leader-family book; other outside books are 'extra' books as the engine adds them.
A same-second tie goes to the book earlier in THAT window's list."""
import copy, sys
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec")
import kit as K
C, SR = K.C, K.SR
FOUR = K.FOUR
V4 = set(FOUR)
IST = 19800


def hm(s):
    h, m = s.split(":"); return int(h) * 3600 + int(m) * 60


def tod(ts):
    return (float(ts) + IST) % 86400


HALF = [hm("09:15")] + [hm(f"{h:02d}:{m:02d}") for h in range(9, 16) for m in (0, 30) if (h, m) >= (9, 30) and (h, m) <= (15, 0)] + [hm("15:30")]
WINSETS = {
    "2w@10:00": ["09:15", "10:00", "15:30"], "2w@11:00": ["09:15", "11:00", "15:30"], "2w@12:00": ["09:15", "12:00", "15:30"],
    "2w@13:30": ["09:15", "13:30", "15:30"], "3w": ["09:15", "10:00", "13:30", "15:30"],
    "4w": ["09:15", "10:00", "12:00", "13:30", "15:30"],
    "6w": ["09:15", "10:00", "11:00", "12:00", "13:30", "14:30", "15:30"],
}
WINSETS = {k: [hm(x) for x in v] for k, v in WINSETS.items()}
WINSETS["13w"] = HALF


def lab(e):
    return f"{e // 3600:02d}:{e % 3600 // 60:02d}"


def wlabels(edges):
    return [f"{lab(a)}-{lab(b)}" for a, b in zip(edges, edges[1:])]


def widx(edges, s):
    for i in range(len(edges) - 2, -1, -1):
        if s >= edges[i]:
            return i
    return 0


def fam(b):
    if "c20_9" in b: return "Leader family"
    if b.startswith(("apex_edge", "edge_")): return "Pullback family"
    if b.startswith("spot_orb"): return "Opening-range family"
    if b == "noise_brk": return "Breakout book"
    if b.startswith("fade") or b == "orbfade": return "Fade family"
    if b.startswith(("p02_", "p05_")): return "Forecast family"
    if b.startswith("t28_"): return "t28 family"
    return "other shadow book"


_TIES = {}


def ties(day):
    if day not in _TIES:
        g = {}
        for t in K.trades(day):
            g.setdefault(t["_tr"], []).append(t)
        _TIES[day] = g
    return _TIES[day]


def roles(lst):
    lead = "ts_c20_9y" if "ts_c20_9y" in lst else next((b for b in lst if "c20_9" in b), None)
    extra = tuple(b for b in lst if b not in V4 and b != lead)
    return lead, extra


def run_day(day, edges, lists, plain=False, log=None):
    D = C.load()[day]["books"]
    allb = []
    for b in FOUR + [x for l in lists for x in l]:
        if b not in allb and b in D:
            allb.append(b)
    bk = {n: {"trades": copy.deepcopy(D[n])} for n in allb}
    R = [roles(l) for l in lists]
    tg_map = ties(day)

    def rule(b, t, closed, tg, w):
        if plain:
            return None
        lead, extra = R[w]
        return K.live_rule(day, {"book": b, "tier": 1}, t, closed, tg, lead=lead, extra=extra)

    def admit(tg, m, t, closed, books):
        b = m["book"]; w = widx(edges, tod(tg)); lst = lists[w]
        if b not in lst:
            if log is not None and b in V4:
                ok = K.live_rule(day, m, t, closed, tg) is None
                log.append((day, w, b, float(t["ret_pct"]), ok))
            return "clock: not on this window's list"
        msg = rule(b, t, closed, tg, w)
        if msg is None:
            i = lst.index(b)
            for u in tg_map.get(float(tg), ()):
                if u["book"] != b and u["book"] in lst[:i] and rule(u["book"], u, closed, tg, w) is None:
                    return "clock: lost this window's priority"
        return msg
    mem = [{"book": n, "tier": 1} for n in allb]
    return SR.AS.simulate_day(day, bk, mem, {n: i for i, n in enumerate(allb)}, reg=SR.REG, admit=admit)["trades"]


def run(edges, lists, days=None, plain=False, log=None):
    return {d: run_day(d, edges, lists, plain, log) for d in (days or K.DAYS)}


def money(by, days, big=True):
    dl = days if big else [d for d in days if d not in K.BIG]
    return K._walk(by, dl)[0]["end_rs"]


def key(t):
    return (t.get("src") or t.get("book"), round(float(t["t_in"]), 1))


def lostt(t):
    return float(t["exit"]) <= float(t["entry"])


def versus_four(by, days):
    """the four's account trades the schedule did not take (dropped) and the schedule's trades the four did not take (new)"""
    f = K.four_days(); o = {"dropped_won": 0, "dropped_lost": 0, "new_won": 0, "new_lost": 0, "dropped_sum_ret": 0.0, "new_sum_ret": 0.0}
    for d in days:
        a = {key(t): t for t in f[d]}; b = {key(t): t for t in by.get(d) or []}
        for k, t in a.items():
            if k not in b:
                o["dropped_lost" if lostt(t) else "dropped_won"] += 1; o["dropped_sum_ret"] += float(t["ret_pct"])
        for k, t in b.items():
            if k not in a:
                o["new_lost" if lostt(t) else "new_won"] += 1; o["new_sum_ret"] += float(t["ret_pct"])
    o["dropped_sum_ret"] = round(o["dropped_sum_ret"], 1); o["new_sum_ret"] = round(o["new_sum_ret"], 1)
    return o


def card(name, kind, wset, train, edges, lists, plain=False):
    log = []
    by = run(edges, lists, plain=plain, log=log)
    sc = K.evaluate(by)
    dd = sc["day_by_day"]
    def bw(dl):
        s = [x for x in dd if x["day"] in dl]
        return [sum(x["day_pct"] > x["four_day_pct"] + 1e-9 for x in s), sum(x["day_pct"] < x["four_day_pct"] - 1e-9 for x in s)]
    row = {"name": name, "kind": kind, "windows": wset, "built_on": train, "plain_no_live_rule": plain,
           "lists": dict(zip(wlabels(edges), lists))}
    for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10"):
        row[k] = sc[k]
    row["real_costs_last18"] = K._walk(by, K.H2, 0.005, 25e5)[0]
    row["real_costs_first18"] = K._walk(by, K.H1, 0.005, 25e5)[0]
    row["better_worse_all36"] = bw(K.DAYS); row["better_worse_last18"] = bw(K.H2); row["better_worse_first18"] = bw(K.H1); row["better_worse_live10"] = bw(K.LIVE)
    for nm, dl in (("all36", K.DAYS), ("last18", K.H2), ("first18", K.H1), ("live10", K.LIVE)):
        row["vs_four_" + nm] = versus_four(by, dl)
        ok = [x for x in log if x[0] in dl and x[4]]
        row["clock_refused_four_signals_" + nm] = {"won": sum(x[3] > 0 for x in ok), "lost": sum(x[3] <= 0 for x in ok)}
    return row, by, sc


def short(r):
    a, l, h, f = r["all36"], r["live10"], r["last18"], r["first18"]
    v = r["vs_four_all36"]
    return (f"{r['name'][:46]:46s} all {a['lost']:3d}/{a['trades']:3d} {C.inr(a['end_rs']):>18s} | live {l['lost']:2d}/{l['trades']:2d} {C.inr(l['end_rs']):>12s} | last18 {h['lost']:2d}/{h['trades']:3d} "
            f"{C.inr(h['end_rs']):>15s} | first18 {C.inr(f['end_rs']):>14s} | cost {C.inr(r['real_costs']['end_rs']):>14s} | b/w {r['better_worse_all36']} L18 {r['better_worse_last18']} | drop W{v['dropped_won']} L{v['dropped_lost']} new W{v['new_won']} L{v['new_lost']}")
