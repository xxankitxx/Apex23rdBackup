"""a05: rule 3 by side and market direction. Shared rule factory. Read-only study."""
import os, sys, json
os.environ["APEX_PORT"] = "8985"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import r3kit as R
K = R.K
DAYS = list(K.DAYS)
import numpy as np
_FWD, _PREV = {}, {}
for i, d in enumerate(DAYS):
    a = np.array(R.fl(d)["fwd"], dtype=float); ok = np.isfinite(a)
    j = np.where(ok, np.arange(len(a)), -1); j = np.maximum.accumulate(j)          # last finite reading at or before each second
    first = int(np.argmax(ok)); j[j < 0] = first
    _FWD[d] = a[j]
    _PREV[d] = float(_FWD[DAYS[i - 1]][-1]) if i else None   # previous TAPED day's last index reading (approx. prev close)
NAN_SECONDS = {d: int((~np.isfinite(np.array(R.fl(d)["fwd"], dtype=float))).sum()) for d in DAYS}


def idx(day, t):
    a = _FWD[day]; i = int(float(t) - R.fl(day)["t_open"])
    return float(a[max(0, min(len(a) - 1, i))])


def direction(day, t, how):
    """+1 index up, -1 down, 0 unknown, read at time t only (the past)."""
    now = idx(day, t)
    if how == "open":
        ref = float(_FWD[day][0])
    elif how == "prev":
        ref = _PREV[day]
        if ref is None: return 0
    elif how == "t30":
        ref = idx(day, float(t) - 1800.0)
    else:
        raise ValueError(how)
    return 1 if now > ref else (-1 if now < ref else 0)


def sgn(rr): return 1 if rr == "CE" else -1


def make(minutes=60, lost_side=None, scope="family", block="same", loser_dir=None, loser_when="in", cand_dir=None,
         level=None, buf=0.0, sig=None, after="loss"):
    """minutes None = rest of the day. lost_side 'CE'/'PE' = rule fires only after a loss on that side.
    scope family|account|book. block same|either|opposite (which side of candidate is refused, relative to the loser's side).
    loser_dir (how, 'with'|'against'): fire only if the losing trade was with/against the index direction at its entry (or exit).
    cand_dir (how, 'with'|'against'): refuse only candidates that are with/against the direction now.
    level 'wrong': refuse only while the index is on the wrong side of the loser's entry index level (+buf points of slack).
    sig ('t30','with'|'against') uses the engine's own signal_trig.trend30 of the losing trade; ('regime', NAME) its regime.
    after 'win' = placebo (rest after a WIN)."""
    def rule(day, trig, m, t, closed, ctx):
        f = R.fam(m["book"])
        for x in reversed(closed):
            if minutes is not None and trig >= float(x["t_out"]) + 60.0 * minutes:
                break
            p = (x.get("pnl_rs") or 0)
            if (after == "loss") != (p <= 0): continue
            if lost_side and x["rr"] != lost_side: continue
            if scope == "family" and R.fam(x["src"]) != f: continue
            if scope == "book" and x["src"] != m["book"]: continue
            same = x["rr"] == t["rr"]
            if block == "same" and not same: continue
            if block == "opposite" and same: continue
            if loser_dir:
                dd = direction(day, x["t_in"] if loser_when == "in" else x["t_out"], loser_dir[0])
                if dd == 0: continue
                if (dd == sgn(x["rr"])) != (loser_dir[1] == "with"): continue
            if sig:
                st = (ctx["info"].get((x["src"], x["t_in"])) or {}).get("signal_trig") or {}
                if sig[0] == "t30":
                    v = st.get("trend30")
                    if v is None or v == 0: continue
                    if ((1 if v > 0 else -1) == sgn(x["rr"])) != (sig[1] == "with"): continue
                elif sig[0] == "regime":
                    if st.get("regime") != sig[1]: continue
            if cand_dir:
                dd = direction(day, trig, cand_dir[0])
                if dd == 0: continue
                if (dd == sgn(t["rr"])) != (cand_dir[1] == "with"): continue
            if level:
                lv = idx(day, x["t_in"]); now = idx(day, trig)
                wrong = (now < lv + buf) if x["rr"] == "CE" else (now > lv - buf)   # index has not got back above/below the loser's entry
                if not wrong: continue
            return "rest after a loss"
        return None
    return rule


def score(rule, policy=None):
    by, ref = R.run(rule, policy=policy)
    sc = K.evaluate(by)
    return by, ref, sc


def row(name, sc, ref):
    a = sc["all36"]
    return {"name": name, "lost": a["lost"], "trades": a["trades"], "all36": a["end_rs"], "live10": sc["live10"]["end_rs"],
            "first18": sc["first18"]["end_rs"], "last18": sc["last18"]["end_rs"], "no_big_days": sc["no_big_days"]["end_rs"],
            "real_costs": sc["real_costs"]["end_rs"], "fall": a["deepest_fall_pct"], "better": sc["days_better_than_four"],
            "worse": sc["days_worse_than_four"], "ref_losers": sum(r["ret_pct"] <= 0 for r in ref), "ref_winners": sum(r["ret_pct"] > 0 for r in ref),
            "ref_best_winner_pct": max([r["ret_pct"] for r in ref] or [0])}


def cr(x): return f"{x/1e7:9.2f}cr" if abs(x) >= 1e7 else f"{x/1e5:9.2f}L "


def show(r):
    return (f"{r['name'][:58]:58s} L {r['lost']:3d}/{r['trades']:3d} all {cr(r['all36'])} live {cr(r['live10'])} f18 {cr(r['first18'])} "
            f"l18 {cr(r['last18'])} nobig {cr(r['no_big_days'])} cost {cr(r['real_costs'])} fall {r['fall']:6.1f} d +{r['better']} -{r['worse']} "
            f"ref L{r['ref_losers']} W{r['ref_winners']} maxW {r['ref_best_winner_pct']:.0f}%")
