"""Round 7: the Leader's same entry with a twin book's exit, in one named condition known at entry (not by clock alone / kind of day alone was done before;
here: against the day's move, with a stretched day, cheap option, own last paper trade lost, late + not expiry, IV low)."""
from lib import *
import time as _t
ALL = AK._D; TW = ["c20_9y", "tp_c20_9y", "fx_c20_9y", "fr_c20_9y", "rx_c20_9y", "pgb_c20_9y", "pm_c20_9y", "st15_c20_9y", "lw_c20_9y"]
IDX = {}
def twin_of(d, Z, t):
    k = (d, Z)
    if k not in IDX: IDX[k] = {(x["strike"], x["rr"], round(float(x["t_in"]))): x for x in ALL[d]["books"].get(Z, [])}
    for dt_ in (0, -1, 1, -2, 2):
        x = IDX[k].get((t["strike"], t["rr"], round(float(t["t_in"])) + dt_))
        if x is not None: return x
def twin_exit(cond, Z):
    def xf(day, book, t):
        if book != "ts_c20_9y" or not cond(day, book, t): return t
        x = twin_of(day, Z, t)
        if x is None or x.get("exit") is None: return t
        t2 = dict(t); e = float(t["entry"]); to = float(x["t_out"])
        t2.update(exit=float(x["exit"]), t_out=to, _out=to, ret_pct=round(100 * (float(x["exit"]) / e - 1), 3), reason="B04 TWIN " + Z)
        if t2.get("pnl_rs") is not None and t.get("qty"): t2["pnl_rs"] = round((float(x["exit"]) - e) * float(t["qty"]), 2)
        return t2
    return xf
def prev_lost(d, b, t):
    ti = float(t["t_in"]); pv = [x for x in ALL[d]["books"].get(b, []) if float(x["t_out"]) <= ti]
    return bool(pv) and float(pv[-1]["exit"]) <= float(pv[-1]["entry"])
C = {"against50": lambda d, b, t: with_day(d, t) <= -50, "with100": lambda d, b, t: with_day(d, t) >= 100, "cheap60": lambda d, b, t: float(t["entry"]) < 60,
     "prevlost": prev_lost, "late14": lambda d, b, t: hr(t) >= 14, "notexp": lambda d, b, t: dte(d) > 0}
if __name__ == "__main__":
    n = m = 0
    for d in AK.K.DAYS:
        for t in ALL[d]["books"]["ts_c20_9y"]:
            n += 1; m += all(twin_of(d, Z, t) is not None for Z in TW)
    print("leader paper trades", n, "with every twin matched", m, {Z: sum(twin_of(d, Z, t) is not None for d in AK.K.DAYS for t in ALL[d]["books"]["ts_c20_9y"]) for Z in TW})
    V = [(f"twin {Z} when {cn}", cn, Z) for cn in C for Z in TW]
    part = int(os.environ.get("PART", "0")); V = V[part * 54:(part + 1) * 54]; out = []; t0 = _t.time()
    for nm, cn, Z in V:
        by, ref, o, t2 = show(nm, xform=twin_exit(C[cn], Z), two=False); out.append(brief(nm, o))
    json.dump(out, open(os.path.join(HERE, f"r7_{part}.json"), "w"), indent=1); print("secs", round(_t.time() - t0), "of", len(V))
