"""Round 6: more exits tied to something known at entry: the book's own last paper trade lost; a cheap option; a stretched day; the first half hour; a wide day so far."""
from lib import *
import time as _t
ALL = AK._D
def prev_lost(mins):
    def c(d, b, t):
        ti = float(t["t_in"])
        pv = [x for x in ALL[d]["books"].get(b, []) if float(x["t_out"]) <= ti and ti - float(x["t_out"]) <= 60 * mins]
        return bool(pv) and float(pv[-1]["exit"]) <= float(pv[-1]["entry"])
    return c
C = {
 "prevlost30": prev_lost(30), "prevlost60": prev_lost(60), "prevlost999": prev_lost(999),
 "cheap60": lambda d, b, t: float(t["entry"]) < 60, "cheap100": lambda d, b, t: float(t["entry"]) < 100, "dear200": lambda d, b, t: float(t["entry"]) >= 200,
 "stretch100": lambda d, b, t: with_day(d, t) >= 100, "stretch200": lambda d, b, t: with_day(d, t) >= 200, "against50": lambda d, b, t: with_day(d, t) <= -50,
 "early945": lambda d, b, t: hr(t) < 9.75, "early10": lambda d, b, t: hr(t) < 10.0,
 "late14_exp": lambda d, b, t: hr(t) >= 14 and dte(d) == 0, "late14_notexp": lambda d, b, t: hr(t) >= 14 and dte(d) > 0,
}
V = []
for cn in C:
    for M, X in ((5, 3), (5, 5), (10, 3), (3, 3)): V.append((f"tpd{M}m{X}_{cn}", cn, "tpd", dict(X=X, M=M)))
    for X in (8, 12): V.append((f"tp{X}_{cn}", cn, "tp", dict(X=X)))
    for Y in (10, 20): V.append((f"futx{Y}_{cn}", cn, "futx", dict(X=None, Y=Y)))
part = int(os.environ.get("PART", "0")); n = 36; V = V[part * n:(part + 1) * n]; out = []; t0 = _t.time()
for nm, cn, kind, kw in V:
    by, ref, o, t2 = show(nm, xform=exit_x(C[cn], kind, **kw), two=False); out.append(brief(nm, o))
json.dump(out, open(os.path.join(HERE, f"r6_{part}.json"), "w"), indent=1); print("secs", round(_t.time() - t0), "of", len(V))
