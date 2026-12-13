"""12 Dec: the account's own decisions. (1) the same-side rule on and off. (2) a flip: while a trade is held and an account
book signals the OTHER side, sell the held option at the bid and take the new trade. Walker = the account twin's rules
(conductor.regime_admit, one position, priority order); checked against the twin before any rule is added."""
import collections, copy, os, pickle, sys
import numpy as np
ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners"))
import system_report as SR
from apex.engine import conductor as cond
from apex import fastlab as FL
cond.REGIME_V2_FROM = cond.REGIME_V3_FROM = cond.REGIME_V4_FROM = cond.REGIME_NOISE_FROM = cond.SAME_SIDE_FROM = "2026-10-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
A = pickle.load(open(os.path.join(OUT, "acct.pkl"), "rb"))
NOW4 = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")
days = sorted(A["books"]); H1 = set(days[:18])
_D = {}
def bid_at(day, key, t):
    if day not in _D:
        _D.clear(); _D[day] = FL.load_day(day)
    D = _D[day]; k = float(key.split("|")[3]); j = int(np.argmin(np.abs(D["K"].astype(float) - k)))
    r = int(round(t - D["t_open"])) + 1
    c = 0 if key.endswith("CE") else 1
    for rr in range(r, min(r + 30, FL.N)):
        b = float(D["opt"][rr, j, c, 0])
        if np.isfinite(b) and b > 0: return b
    return None

def walk(day, flip=None):
    """flip(held, new_trade, new_book, gain_now) -> True to sell the held trade and take the new one."""
    ev = sorted(((float(t.get("trigger_t") or t["t_in"]), NOW4.index(b), b, t) for b in NOW4 for t in A["books"][day].get(b, [])), key=lambda e: (e[0], e[1]))
    taken, held, acts = [], None, []
    for trig, _, b, t in ev:
        if held is not None and trig >= held["t_out"]:
            taken.append(held); held = None
        if held is not None:
            if flip is None or t["rr"] == held["rr"]: continue
            px = bid_at(day, held["key"], trig)
            if px is None: continue
            g = 100.0 * (px / float(held["entry"]) - 1.0)
            if not flip(held, t, b, g): continue
            closed = taken + [dict(held, ret_pct=g, pnl_rs=g, t_out=trig, exit=px)]
            if cond.regime_admit(day, {"book": b}, t, closed=closed, now_s=trig) is not None: continue
            acts.append(dict(day=day, held_book=held["src"], held_final=float(held["_orig"]), sold_at=g, new_book=b, new_ret=float(t["ret_pct"])))
            taken = closed; held = dict(t, src=b, _orig=t["ret_pct"]); continue
        if cond.regime_admit(day, {"book": b}, t, closed=taken, now_s=trig) is None:
            held = dict(t, src=b, _orig=t["ret_pct"])
    if held is not None: taken.append(held)
    return taken, acts

def summ(res, sel=lambda d: True):
    tr = [t for d in res if sel(d) for t in res[d]]
    c = 1.0; ds = 0.0; worst = 0.0
    for d in sorted(res):
        if not sel(d): continue
        m = 1.0
        for t in res[d]: m *= 1 + float(t["ret_pct"]) / 100
        c *= m; ds += 100 * (m - 1); worst = min(worst, 100 * (m - 1))
    return dict(n=len(tr), lost=sum(float(t["ret_pct"]) <= 0 for t in tr), sum=sum(float(t["ret_pct"]) for t in tr), daysum=ds, mult=c, worst=worst)
def line(lab, res):
    a = summ(res); h1 = summ(res, lambda d: d in H1); h2 = summ(res, lambda d: d not in H1); lv = summ(res, lambda d: A["kind"][d] == "live"); rp = summ(res, lambda d: A["kind"][d] != "live")
    print(f"{lab:46s} trades {a['n']:3d} lost {a['lost']:3d} sum of trades {a['sum']:+8.1f} day sum {a['daysum']:+8.1f} x{a['mult']:8.0f} worst day {a['worst']:+6.1f} | halves {h1['daysum']:+7.1f} {h2['daysum']:+7.1f} | replay {rp['daysum']:+7.1f} ({rp['lost']} lost) live {lv['daysum']:+7.1f} ({lv['lost']} lost of {lv['n']})")
    return a
base = {d: walk(d)[0] for d in days}
tw = sum(1 for t in A["trades"]); print("walker", sum(len(v) for v in base.values()), "trades against the twin's", tw, "| lost", sum(float(t['ret_pct']) <= 0 for v in base.values() for t in v))
line("today's account (same-side rule on)", base)
cond.SAME_SIDE_FROM = "9999-12-31"
line("same-side rule OFF", {d: walk(d)[0] for d in days})
cond.SAME_SIDE_FROM = "2026-10-01"
print()
RULES = [("flip: any book, any time", lambda h, t, b, g: True), ("flip: held under its entry", lambda h, t, b, g: g < 0),
         ("flip: held under -3 %", lambda h, t, b, g: g < -3), ("flip: held under -5 %", lambda h, t, b, g: g < -5),
         ("flip: Leader's signal only, held under entry", lambda h, t, b, g: g < 0 and b == "ts_c20_9y"),
         ("flip: Leader's signal only, any time", lambda h, t, b, g: b == "ts_c20_9y"),
         ("flip: not the Leader's signal, held under entry", lambda h, t, b, g: g < 0 and b != "ts_c20_9y"),
         ("flip: held is not the Leader's, under entry", lambda h, t, b, g: g < 0 and h["src"] != "ts_c20_9y"),
         ("flip: held over its entry only", lambda h, t, b, g: g >= 0)]
ALL = {}
for lab, f in RULES:
    res, acts = {}, []
    for d in days:
        res[d], a = walk(d, f); acts += a
    line(lab, res); ALL[lab] = acts
    hw = [a for a in acts if a["held_final"] > 0]; hl = [a for a in acts if a["held_final"] <= 0]
    print(f"     acts {len(acts)}: held trade would have WON on {len(hw)} (sold at {sum(a['sold_at'] for a in hw):+.1f} against {sum(a['held_final'] for a in hw):+.1f} had it been kept), would have LOST on {len(hl)} (sold at {sum(a['sold_at'] for a in hl):+.1f} against {sum(a['held_final'] for a in hl):+.1f}); the new trades: {sum(a['new_ret'] > 0 for a in acts)} won, {sum(a['new_ret'] <= 0 for a in acts)} lost, sum {sum(a['new_ret'] for a in acts):+.1f}; days with an act {len({a['day'] for a in acts})}")
pickle.dump(ALL, open(os.path.join(OUT, "flip.pkl"), "wb"))
for a in ALL["flip: held under its entry"]: print("   ", a)
