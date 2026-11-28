"""s14: the engine's two 'loss memory' shadow accounts, re-run in the simulator, with neighbours and on top of P1+P2.
  whipsaw (conductor_wp60): after the account's last two closed trades both lost on OPPOSITE sides, no entry for N s.
  sidelock (conductor_sl):  refuse side s when today's last 12 closed c20-family trades on s (at least 3) lost more
                            often than they won.
Both read only trades already closed at the trigger second."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
from apex.engine import conductor as cond

pd.set_option("display.width", 260)
POOL = lab.LIVE_POOL
ALL = ["tp_c20_9y", "st15_c20_9y"] + POOL
base = lab.account()


def side(t):
    return str(t.get("key") or "").rsplit("|", 1)[-1]


def whipsaw(N):
    def admit(trig, m, t, taken, books):
        if len(taken) >= 2:
            a, b = taken[-2], taken[-1]
            if a["pnl_rs"] < 0 and b["pnl_rs"] < 0 and side(a) != side(b) and trig - float(b["t_out"]) < N:
                return "whipsaw pause"
        return None
    return admit


SL = cond.offline_admit("sidelock")


def sidelock_normal(trig, m, t, taken, books):
    if (t.get("weather_trig") or {}).get("dte") == 0:
        return None
    return SL(trig, m, t, taken, books)


def p12(extra=None):
    """P1 + P2 (stall twin leads on normal days; expiry days c20_9y's line only), plus an optional extra admission."""
    def admit(trig, m, t, taken, books):
        exp = (t.get("weather_trig") or {}).get("dte") == 0
        b = m["book"]
        if b == "tp_c20_9y":
            return "not used"
        if exp and b != "c20_9y":
            return "expiry day: the leader's line only"
        return extra(trig, m, t, taken, books) if extra else None
    return admit


rows = []
keep = {}


def run(name, members, admit, ref=None, ref_name="live"):
    r = lab.account(members=members, admit=admit)
    keep[name] = r
    s = lab.summary(r)
    c = lab.compare(r, ref or base, show=False)
    rows.append({"account": name, "sum": s["sum_pct"], "wo_best": s["sum_without_best_day"], "expiry": s["expiry_sum"], "normal": s["normal_sum"],
                 "trades": s["trades"], "win": s["winners"], "lose": s["losers"], "against": ref_name, "diff": c["sum_diff"], "better": c["better"],
                 "worse": c["worse"], "p": c["p_signflip"], "by_day": " ".join(f"{k[5:]}:{v:+.0f}" for k, v in c["by_day"].items() if abs(v) > 0.05)})
    print(rows[-1], flush=True)
    return r


for N in (1800, 2700, 3600, 5400, 7200):
    run(f"whipsaw pause {N // 60} min" + (" (= conductor_wp60)" if N == 3600 else ""), POOL, whipsaw(N))
run("sidelock (= conductor_sl)", POOL, SL)
run("sidelock on normal days only", POOL, sidelock_normal)
ref = run("P1+P2", ALL, p12())
run("P1+P2 + whipsaw 60 min", ALL, p12(whipsaw(3600)), ref, "P1+P2")
run("P1+P2 + sidelock on normal days", ALL, p12(sidelock_normal), ref, "P1+P2")
print()
print(pd.DataFrame(rows).to_string(index=False))
