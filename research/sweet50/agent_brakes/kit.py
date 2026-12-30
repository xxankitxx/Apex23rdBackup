"""Shared pieces: A = the account's state now, G = build a policy from who may trade, with which exit, and whether the account allows it."""
PAIR = ("apex_edge", "spot_orb45"); LEAD = "c20_9y"
class A:
    def __init__(a, s):
        a.s = s; m = a.m = s.mine; a.n = len(m); a.pnl = s.pnl; a.min = s.min; a.w = sum(x.r > 0 for x in m); a.l = a.n - a.w
        c = p = 1.0; a.lost = 0.0
        for x in m: c *= 1 + x.r / 100; p = max(p, c); a.lost += min(x.r, 0)
        a.peak = 100 * (p - 1); a.dd = 100 * (1 - c / p); a.last = m[-1] if m else None
        a.since = (s.t - m[-1].o) / 60 if m else 999; a.ls = a.ws = 0
        for x in reversed(m):
            if x.r > 0: break
            a.ls += 1
        for x in reversed(m):
            if x.r <= 0: break
            a.ws += 1
        a.red = a.last is not None and a.last.r <= 0; a.green = a.last is not None and a.last.r > 0
        a.ll = next((x for x in reversed(m) if x.r <= 0), None)              # last losing trade
    def spot(a, sec):                                                       # index at a past second, complete minutes only
        k = min(sec // 60, len(a.s.spot)) - 1; return float(a.s.spot[k]) if k >= 0 else float("nan")
    def back(a, mins): return a.spot(a.s.t) - a.spot(max(a.s.t - 60 * mins, 60))
    def friends(a, rr, own=()): return len({x.book for x in a.s.recent if x.rr == rr} - set(own))
    def foes(a, rr): return len({x.book for x in a.s.recent if x.rr != rr})
    def paper(a, books, since=-1): return [x for x in a.s.done if x.book in books and x.i > since]
def sgn(rr): return 1 if rr == "CE" else -1
def G(ok=lambda a, x: True, panel=PAIR, ex="own"):
    def make():
        def p(s):
            a = A(s); P = panel(a) if callable(panel) else panel
            for b in P:
                for k, x in enumerate(s.sigs):
                    if x.book == b and ok(a, x): return k, (ex(a, x) if callable(ex) else ex)
        return p
    return make
