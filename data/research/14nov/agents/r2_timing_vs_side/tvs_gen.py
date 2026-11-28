"""r2_timing_vs_side generator factory: WHEN to buy (a timing score) and WHICH side (an independent side rule) as two
separate parts. Every input is tvs_feat (rows <= i); signals at minute decision seconds i = 60 m + 59.

    make(timing, thr, side, days, m0, m1, state, exits)
      timing  name of a tvs_feat column (after derive), or a callable(Ft) -> score
      thr     buy when score >= thr
      side    "fade20" | "fade60" | "follow20" | "ivgap_rel" | ... | callable(Ft) -> +1 CE / -1 PE / 0 none
      state   True: a signal every minute the state holds (the harness keeps one position at a time, so the idea
              re-enters after each exit and its cooldown); False: the first minute of each spell only
    champ_side(side, ...)  the champion's own entry seconds with the side replaced by the rule (0 -> champion's side)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import numpy as np, pandas as pd
import tvs_feat

SIDES = {"fade20": lambda d: d.fade20, "follow20": lambda d: -d.fade20, "fade60": lambda d: d.fade60, "follow60": lambda d: -d.fade60,
         "ivgap_rel": lambda d: np.sign(d.ivgap_rel), "ivgap_rel_neg": lambda d: -np.sign(d.ivgap_rel),
         "ivgap_atm_rel": lambda d: np.sign(d.ivgap_atm_rel), "ivgap_atm_rel_neg": lambda d: -np.sign(d.ivgap_atm_rel),
         "skew_rel": lambda d: np.sign(d.skew_rel), "oi_flow": lambda d: np.sign(d.oi_flow), "daypos": lambda d: np.sign(d.daypos),
         "vwap_fade": lambda d: -np.sign(d.vwap_d)}
_T = {}


def day_table(ctx):
    d = ctx["day"]
    if d not in _T:
        _T.clear()
        rows = np.arange(5, 345) * 60 + 59
        _T[d] = tvs_feat.derive(tvs_feat.table(ctx, rows))
    return _T[d]


def make(timing="gtb", thr=8.0, side="fade20", days="normal", m0=5, m1=345, state=True, exits=None, tag="tvs"):
    sidef = SIDES[side] if isinstance(side, str) else side

    def signals(ctx):
        D = ctx["D"]
        if (days == "normal" and D["dte0"]) or (days == "expiry" and not D["dte0"]):
            return []
        Ft = day_table(ctx)
        sc = (timing(Ft) if callable(timing) else Ft[timing]).to_numpy(dtype=float)
        sd = np.nan_to_num(np.asarray(sidef(Ft), dtype=float))
        mins = Ft.minute.to_numpy(); ii = Ft.i.to_numpy()
        on = (sc >= thr) & (mins >= m0) & (mins < m1) & (sd != 0)
        if not state:
            on = on & ~np.r_[False, on[:-1]]
        out = []
        for k in np.flatnonzero(on):
            s = "CE" if sd[k] > 0 else "PE"
            out.append((int(ii[k]), s, tag, dict(exits)) if exits else (int(ii[k]), s, tag))
        return out

    return signals


def champ_side(side="ivgap_rel", days="both", tag="chs"):
    """the champion's entry seconds (gen_champion), the side chosen by the rule at that second; 0 -> champion's side."""
    import arena
    champ = arena.load_gen(r"D:\ApexOptions\data\research\14nov\work\gen_champion.py")
    sidef = SIDES[side] if isinstance(side, str) else side

    def signals(ctx):
        D = ctx["D"]
        sig = champ(ctx)
        if (days == "normal" and D["dte0"]) or (days == "expiry" and not D["dte0"]):
            return sig
        Ft = day_table(ctx)
        out = []
        for s in sig:
            i = int(s[0])
            r = tvs_feat.feats(ctx, i)
            g = Ft[Ft.i <= i]
            for c in ("ivgap", "ivgap_atm", "skew"):
                v = g[c].dropna()
                r[c + "_rel"] = r[c] - v.median() if len(v) >= 5 else np.nan
            v = float(np.nan_to_num(sidef(pd.Series(r))))
            sd = s[1] if v == 0 else ("CE" if v > 0 else "PE")
            out.append((i, sd, tag) + tuple(s[3:]))
        return out

    return signals
