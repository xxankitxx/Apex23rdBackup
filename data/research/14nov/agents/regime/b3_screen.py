"""B3: lab screen of regime-switch rules on the found split (every variant recorded with arena.record, note 'lab')."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, rlab

L = rlab.Lab("found")


def stretch(c, em, W, z, m0=None, m1=344):
    out = []; last = {1: -999, -1: -999}
    for m in range(max(W, 20) if m0 is None else max(W, m0), m1 + 1):
        mv = c[m] - c[m - W]
        if abs(mv) < z * em:
            continue
        s = int(np.sign(mv))
        if m - last[s] < W:
            continue
        last[s] = m
        out.append((m, s))
    return out


def side(s):
    return "CE" if s > 0 else "PE"


def make(trigs, mode="hmm", lo=0.3, hi=0.7, fam_lo="fade", fam_hi="follow", types=("normal", "expiry"), lad="a", m0=None, m1=344,
         feat="hmm"):
    """trigs = [(W, z)]; regime feature `feat` < lo -> fam_lo, >= hi -> fam_hi, between -> nothing (fam_mid None)."""
    def rule(d, typ, c, em, F):
        if typ not in types:
            return []
        ev = []
        for W, z in trigs:
            for m, s in stretch(c, em, W, z, m0, m1):
                v = F[feat][m]
                if v != v:
                    continue
                fam = fam_lo if v < lo else (fam_hi if v >= hi else None)
                if fam is None:
                    continue
                sg = s if fam == "follow" else -s
                ev.append((m, side(sg), f"{fam}{W}", lad))
        return sorted(ev)
    return rule


def go(name, rule, note=""):
    T = L.run(rule)
    R = L.score(T, name, show=True)
    a, b = rlab.halves(T[T.typ == "normal"] if len(T) else T, [d for d, t in L.days.items() if t == "normal"])
    ae, be = rlab.halves(T[T.typ == "expiry"] if len(T) else T, [d for d, t in L.days.items() if t == "expiry"])
    print(f"      halves normal {a:+.1f} / {b:+.1f}   expiry {ae:+.1f} / {be:+.1f}")
    arena.record("regime", name, R.assign(split="found"), "lab screen (rlab, exact cache replay): " + note)
    return T, R


if __name__ == "__main__":
    S10, S20, S60 = (10, 0.2), (20, 0.3), (60, 0.5)
    print("idea days sessions trades per_day winners per_trade day_sum t days_up worst champ pooled pooled_gain")
    go("ctl_fade_S20_06_S60_07", make([(20, 0.6), (60, 0.7)], lo=9, hi=9, fam_lo="fade"), "control: the known fade family, all regimes")
    go("ctl_follow_S10", make([S10], lo=9, hi=9, fam_lo="follow"), "control: follow S10 all regimes")
    go("ctl_fade_S10", make([S10], lo=9, hi=9, fam_lo="fade"), "control: fade S10 all regimes")
    for trig, nm in (([S10], "S10"), ([S20], "S20"), ([S60], "S60"), ([S10, S60], "S10+S60")):
        go(f"hmm_{nm}_03_07", make(trig), "calm<0.3 fade, busy>=0.7 follow")
    go("hmm_S10_fadecalm_only", make([S10], lo=0.3, hi=9), "fade in calm only")
    go("hmm_S10_followbusy_only", make([S10], lo=-1, hi=0.7), "follow in busy only")
    go("hmm_S10_05", make([S10], lo=0.5, hi=0.5), "calm<0.5 fade, else follow")
    go("hmm_S10_02_08", make([S10], lo=0.2, hi=0.8), "calm<0.2 fade, busy>=0.8 follow")
    go("hmm_S10_03_07_ladb", make([S10], lad="b"), "ladder b (hold 1800 normal / 600 expiry)")
    go("hmm_S10_z015", make([(10, 0.15)]), "S10 z0.15")
    go("hmm_S10_z025", make([(10, 0.25)]), "S10 z0.25")
    go("hmm_S5_z015", make([(5, 0.15)]), "S5 z0.15")
    go("hmm_S15_z025", make([(15, 0.25)]), "S15 z0.25")
