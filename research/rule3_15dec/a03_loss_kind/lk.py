"""a03: what counts as a loss that starts the rest. Shared helpers. Read-only."""
import os, sys, json
os.environ["APEX_PORT"] = "8983"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import r3kit as R
_pk = {}
_PKF = os.path.join(HERE, "peak_cache.json")
if os.path.exists(_PKF):
    _pk = {tuple(json.loads(k)): v for k, v in json.load(open(_PKF)).items()}
_pk_n = len(_pk)


def save_peaks():
    if len(_pk) != _pk_n:
        json.dump({json.dumps(list(k)): v for k, v in _pk.items()}, open(_PKF, "w"))


def ret(x):
    return 100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0)


def kind(x):
    """how the trade ended, from its exit reason field."""
    r = str(x.get("reason") or "").upper()
    if "STALL_LOCK" in r: return "stall_lock"
    if "RAMP_LOCK" in r: return "ramp_lock"
    if "BE_LOCK" in r: return "be_lock"
    if "FWD_TRAIL" in r: return "trail"
    if "STALL" in r: return "stall"
    if "STOP" in r or r.endswith(" SL") or r == "SL": return "stop"
    if "TIME" in r: return "time"
    if "TARGET" in r or " TP" in r or r == "TP" or "BOOK" in r or r.startswith("LOCK"): return "target"
    return "other"


def peak(day, x, info=None):
    """best gain % of the option's bid over the entry while the trade was held (None if the tape has no path)."""
    k = (day, x.get("src") or x.get("book"), float(x["t_in"]), float(x["t_out"]))
    if k not in _pk:
        src = dict((info or {}).get((x.get("src"), x["t_in"])) or {}); src.update(strike=x["strike"], rr=x["rr"], t_in=x["t_in"], entry=x["entry"])
        b = R.bidpath(day, src); v = None
        if b is not None:
            n = int(round(float(x["t_out"]) - float(x["t_in"])))
            seg = b[1:max(2, n)]
            if len(seg):
                v = 100.0 * (float(seg.max()) / float(x["entry"]) - 1.0)
        _pk[k] = v
    return _pk[k]


def feats(day, x, info=None):
    return {"ret": ret(x), "rs": float(x.get("pnl_rs") or 0), "kind": kind(x), "mins": (float(x["t_out"]) - float(x["t_in"])) / 60.0, "peak": peak(day, x, info)}


def loss_rule(pred, minutes=60, same_side=True, family=True, win_under=None, name="rest"):
    """rest after a losing trade of the family (same side) when pred(f) is true. minutes: number or function f -> minutes.
    win_under: a trade with return under this % also counts as a 'loss' (e.g. 2.0)."""
    def rule(day, trig, m, t, closed, ctx):
        f = R.fam(m["book"])
        for x in reversed(closed):
            gap = (trig - float(x["t_out"])) / 60.0
            if gap >= 240:
                break
            if family and R.fam(x["src"]) != f: continue
            if same_side and x["rr"] != t["rr"]: continue
            lost = (x.get("pnl_rs") or 0) <= 0 or (win_under is not None and ret(x) < win_under)
            if not lost: continue
            ft = feats(day, x, ctx["info"])
            if not pred(ft): continue
            mm = minutes(ft) if callable(minutes) else minutes
            if gap < mm:
                return name
        return None
    return rule


def score(name, rule, policy=None):
    by, ref = R.run(rule, policy=policy); sc = R.K.evaluate(by)
    row = {"name": name, "lost": sc["all36"]["lost"], "trades": sc["all36"]["trades"], "all36": sc["all36"]["end_rs"], "live10": sc["live10"]["end_rs"],
           "live_lost": sc["live10"]["lost"], "live_trades": sc["live10"]["trades"],
           "first18": sc["first18"]["end_rs"], "last18": sc["last18"]["end_rs"], "no_big": sc["no_big_days"]["end_rs"], "costs": sc["real_costs"]["end_rs"] if isinstance(sc["real_costs"], dict) else sc["real_costs"],
           "fall": sc["all36"]["deepest_fall_pct"], "better": sc["days_better_than_four"], "worse": sc["days_worse_than_four"],
           "ref_losers": sum(r["ret_pct"] <= 0 for r in ref), "ref_winners": sum(r["ret_pct"] > 0 for r in ref),
           "ref_big_winners": sum(r["ret_pct"] >= 20 for r in ref)}
    return row, by, ref, sc


def show(r):
    cr = lambda v: f"{v/1e7:9.2f}cr"
    return (f"{r['name'][:44]:44s} L {r['lost']:3d}/{r['trades']:3d} all {cr(r['all36'])} live {r['live10']/1e5:5.2f}L ({r['live_lost']}/{r['live_trades']}) f18 {r['first18']/1e5:8.1f}L l18 {r['last18']/1e5:7.1f}L "
            f"nobig {r['no_big']/1e5:7.1f}L cost {r['costs']/1e5:7.1f}L fall {r['fall']:6.1f} d +{r['better']} -{r['worse']} ref L{r['ref_losers']} W{r['ref_winners']} big{r['ref_big_winners']}")
