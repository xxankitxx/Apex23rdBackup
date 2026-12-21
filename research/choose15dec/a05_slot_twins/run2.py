"""run 2: (3) the slot goes to the twin ahead on paper so far today, (5) one twin before a clock time, another after."""
import time, itertools
from lib import *
t0 = time.time()
base = record("FOUR today", "baseline", K.four_days(), "today's four")
print(row("FOUR today"), flush=True)

# ---------- (3) chosen during the day
_FIN = {d: {s: sorted((float(t["t_out"]), b, float(t["ret_pct"])) for b in SL[s] for t in K.book_day(d, b)) for s in "LOP"} for d in DAYS}
_SF = {}
def so_far(d, s, now):
    """each twin's own paper profit so far today from the trades it had FINISHED strictly before now (as K.board)"""
    k = (d, s, now)
    if k not in _SF:
        g = {}
        for o, b, r in _FIN[d][s]:
            if o >= now:
                break
            g[b] = g.get(b, 1.0) * (1.0 + r / 100.0)
        _SF[k] = {b: 100.0 * (v - 1.0) for b, v in g.items()}
    return _SF[k]
# check against the kit's board on two days
for _d in (DAYS[3], DAYS[30]):
    _bd = K.board(_d)
    for _o in _bd.outs[::40]:
        ref = {b: p for p, b, n in _bd.standings(_o + 1e-6) if SLOT.get(b) == "L"}; mine = so_far(_d, "L", _o + 1e-6)
        assert set(ref) == set(mine) and all(abs(ref[b] - mine[b]) < 1e-6 for b in ref), (_d, _o)
print("so_far agrees with K.board", flush=True)
def intraday(slots, sticky, margin, contrarian=False, need_pos=False):
    by = {}; switches = 0; used = {}
    for d in DAYS:
        state = {s: DEF[s] for s in "LOPN"}; memo = {}
        def holder(s, trig, closed):
            if s not in slots:
                return DEF[s]
            k = (s, trig)
            if k in memo:
                return memo[k]
            sc = so_far(d, s, trig)                                                # finished strictly before now
            cur = state[s] if sticky else DEF[s]; pick = cur
            if sc:
                sgn = -1.0 if contrarian else 1.0
                top = max(sgn * v for v in sc.values()); tops = [b for b in SL[s] if b in sc and sgn * sc[b] >= top - 1e-9]
                ref = sgn * sc.get(cur, 0.0)
                if len(tops) == 1 and tops[0] != cur and top > ref + margin and (not need_pos or top > 0):
                    pick = tops[0]
            state[s] = pick; memo[k] = pick
            return pick
        by[d] = dyn_day(d, {s: (SL[s] if s in slots else [DEF[s]]) for s in "LOPN"}, holder)
        for t in by[d]:
            used[t["src"]] = used.get(t["src"], 0) + 1
    return by, used
for slots in ("LOP", "L", "O", "P"):
    for sticky in (False, True):
        for margin in (0.0, 5.0):
            nm = f"intraday ahead slots={slots} {'sticky' if sticky else 'back-to-today'} margin{int(margin)}"
            by, used = intraday(slots, sticky, margin)
            print(nm, round(time.time() - t0), "s", flush=True)
            record(nm, "intraday", by, f"slot(s) {slots}: whenever the account is flat the slot goes to the twin with the highest paper profit so far today from finished trades, if it is alone at the top and ahead of the "
                   f"{'current' if sticky else 'usual'} book by more than {margin} points; otherwise {'the current book stays' if sticky else 'the usual book'}", used)
    by, used = intraday(slots, False, 0.0, need_pos=True)
    record(f"intraday ahead slots={slots} back-to-today margin0 in-profit-only", "intraday", by, "as margin0, and the twin must be in profit", used)
    by, used = intraday(slots, False, 0.0, contrarian=True)
    record(f"intraday BEHIND slots={slots} (control)", "intraday", by, "control: the slot goes to the twin that is furthest BEHIND so far today", used)
print("intraday done", round(time.time() - t0), "s", flush=True)
dump("run2")

# ---------- (5) by time of day
def split(s, a, b, cut):
    by = {}
    for d in DAYS:
        if a == b:
            c = [DEF["L"], DEF["O"], DEF["P"]]; c["LOP".index(s)] = a; by[d] = static_day(d, *c); continue
        by[d] = dyn_day(d, {x: ([a, b] if x == s else [DEF[x]]) for x in "LOPN"},
                        lambda sl, trig, closed: (a if tod(trig) < cut else b) if sl == s else DEF[sl])
    return by
# the Leader twins for the clock test: today's book and the seven best single swaps on the FIRST 18 days (run 1)
CL = {"L": ["ts_c20_9y", "c20_9s", "tp_c20_9y", "st15_c20_9y", "pgb_c20_9y", "c20_9v", "fx_c20_9y", "c20_9x_r004"], "P": SL["P"]}
for s, cuts in (("L", (660,)), ("P", (660,)), ("L", (720, 600, 780))):
    for cut in cuts:
        for a, b in itertools.product(CL[s], CL[s]):
            if a == b:
                continue
            record(f"clock {s} {a} before {cut//60}:{cut%60:02d} then {b}", "clock", split(s, a, b, cut), f"slot {s}: {a} for entries before {cut//60}:{cut%60:02d}, {b} after; other slots today's books")
        print("clock", s, cut, round(time.time() - t0), "s", flush=True)
        dump("run2")
        if time.time() - t0 > 420:
            break
    if time.time() - t0 > 420:
        print("STOPPED EARLY for time"); break
dump("run2")

def show(fam, key, n=12, title=""):
    print(f"\n== {fam}: top {n} by {title}")
    for nm in sorted([k for k, v in SUM.items() if v["family"] == fam], key=key, reverse=True)[:n]:
        print(row(nm))
print(row("FOUR today"))
print("\n== intraday: all")
for nm in [k for k in SUM if SUM[k]["family"] == "intraday"]:
    print(row(nm))
show("clock", lambda k: SUM[k]["first18"]["end_rs"], 15, "first 18 (the honest choice)")
show("clock", lambda k: SUM[k]["all36"]["end_rs"], 15, "all 36 (hindsight)")
show("clock", lambda k: SUM[k]["live10"]["end_rs"], 8, "live")
for fam in ("intraday", "clock"):
    vv = [SUM[k] for k in SUM if SUM[k]["family"] == fam]
    print(fam, len(vv), "beat four all36:", sum(v["all36"]["end_rs"] > base["all36"]["end_rs"] for v in vv), "live:", sum(v["live10"]["end_rs"] > base["live10"]["end_rs"] for v in vv),
          "last18:", sum(v["last18"]["end_rs"] > base["last18"]["end_rs"] for v in vv), "first18:", sum(v["first18"]["end_rs"] > base["first18"]["end_rs"] for v in vv))
print("total", round(time.time() - t0), "s")
