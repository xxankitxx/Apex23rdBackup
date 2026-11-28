"""rp_gen: build a regime-switched account generator (theme r2_regime_pool, round 2).

ONE all-in position; the forward-filtered 2-state HMM (regime_lib.p_busy, hand-set parameters, minutes <= now only)
decides which family may open it at each decision second i (state from the last completed minute k = (i-59)//60):
  CALM  (P(busy) < lo):  the fade council  (normal: calm 10-min stretch fade f10, orb_late, xfade [, fade3];
                                            expiry: f10 [, fade3])
  BUSY  (P(busy) >= hi): the champion's own entries (gen_champion.py) [+ the 10-min stretch FOLLOW w10 on expiry days]
  between: `mid` = "none" | "both" | "busy" | "calm"
Signals are emitted champion first on a tie (run_day's stable sort), then follow, then the fades."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rp_lib as L

PRIO = {"champ": 0, "w10": 1, "w60": 2, "f10": 3, "orb": 4, "xf": 5, "f3": 6, "f60": 7}


def make(lo=0.3, hi=0.7, mid="none", calm=None, busy=None, delay=0):
    calm = calm or {"normal": {"f10", "orb", "xf"}, "expiry": {"f10"}}
    busy = busy or {"normal": {"champ"}, "expiry": {"champ", "w10"}}

    def signals(ctx, cand=None):
        typ = "expiry" if ctx["D"]["dte0"] else "normal"
        c, pb = L.state(ctx)
        if pb is None:
            return []
        out = []
        for (i, side, tag, ex, fam) in (cand if cand is not None else L.candidates(ctx)):
            v = L.pb_at(pb, i)
            if v != v:
                continue
            ca, bu = fam in calm[typ], fam in busy[typ]
            if v < lo:
                ok = ca
            elif v >= hi:
                ok = bu
            else:
                ok = {"none": False, "both": ca or bu, "busy": bu, "calm": ca}[mid]
            if ok:
                out.append((i + delay, side, fam, ex, PRIO[fam]))
        out.sort(key=lambda s: (s[0], s[4]))
        return [(i, side, fam, ex) if ex else (i, side, fam) for (i, side, fam, ex, _) in out]
    return signals
