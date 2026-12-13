"""12 Dec: the few pools worth weighing against today's four (owner: "who should become the winner conductor now?")."""
import copy, os, pickle, sys
ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as AN
import system_report as SR
from apex.engine import conductor as cond
cond.REGIME_V2_FROM = cond.REGIME_V3_FROM = cond.REGIME_V4_FROM = "2026-10-01"
D = pickle.load(open(os.path.join(AN.OUT, "trades.pkl"), "rb"))
days = sorted(D); live = [d for d in days if D[d]["src"] == "live"]; h2 = days[18:]
EV = {d: {b: [(AN.trig(t), float(t["t_out"]), float(t["ret_pct"]) / 100.0) for t in tr] for b, tr in D[d]["books"].items()} for d in days}
def plain(pool):
    return {d: AN.mirror(EV[d], pool)[:3] for d in days}
def eng(pool):
    p = {}
    for d in days:
        bk = {n: {"trades": copy.deepcopy(D[d]["books"][n])} for n in pool if n in D[d]["books"]}
        tk = SR.account(d, bk, [n for n in pool if n in bk])["trades"]
        c = 1.0
        for t in tk: c *= 1.0 + float(t["ret_pct"]) / 100.0
        p[d] = (100.0 * (c - 1.0), len(tk), sum(1 for t in tk if float(t["ret_pct"]) <= 0))
    return p
def line(lab, p):
    a, l, h = AN.summ(p, days), AN.summ(p, live), AN.summ(p, h2)
    print(f"{lab:58s} n {a['n']:4d} lost {a['lose']:4d} x{a['mult']:9.1f} x2 {a['mult_x2']:6.1f} sum {a['sum']:7.1f} med {a['median']:5.1f} worst {a['worst']:6.1f} down {a['down']:2d} | last18 x{h['mult']:6.2f} | live x{l['mult']:5.2f} n {l['n']} lost {l['lose']} down {l['down']}")
P = [("now4", ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")), ("drop breakout", ("ts_c20_9y", "spot_orb45", "apex_edge")),
     ("c20_9y lead, 4", ("c20_9y", "spot_orb45", "apex_edge", "noise_brk")), ("c20_9y lead, 3", ("c20_9y", "spot_orb45", "apex_edge")),
     ("pgb lead, 3", ("pgb_c20_9y", "spot_orb45", "apex_edge")), ("leader alone", ("ts_c20_9y",)), ("c20_9y alone", ("c20_9y",)),
     ("winner", ("ts_c20_9y", "apex_edge", "fade3x", "p05_adaptive")), ("3 + p02_top1", ("ts_c20_9y", "apex_edge", "spot_orb45", "p02_top1"))]
for lab, pool in P:
    line("plain " + lab, plain(pool))
for lab, pool in P[:2]:
    line("RULES " + lab, eng(pool))
for b in ("noise_brk", "p02_top1", "p05_adaptive", "fade3x"):
    line("alone " + b, {d: AN.book_day(D[d]["books"].get(b, [])) for d in days})
