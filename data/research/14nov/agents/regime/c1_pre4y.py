"""C1: out-of-sample check on the PRE period (2022-11 .. 2024-11-13: two years no arena split uses) with the four-year
1-minute set (h4) and its model option + the champion's ladder on 1-minute bars (lab1.ladder, model=True). Also run
on the found split, to calibrate this cruder simulator against the arena lab on the same days."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import lab1, h4, rlab


def sp(d):
    if d < "2024-11-14": return "pre"
    if "2026-05-07" <= d <= "2026-10-16": return "found"
    return None


def stretch(c, em, W, z, m1=344):
    out = []; last = {1: -999, -1: -999}
    for m in range(max(W, 20), m1 + 1):
        mv = c[m] - c[m - W]
        if abs(mv) < z * em:
            continue
        s = int(np.sign(mv))
        if m - last[s] < W:
            continue
        last[s] = m
        out.append((m, s))
    return out


def rule_sigs(c, em, hm, trigs, lo, hi, types_ok=True):
    ev = []
    for W, z in trigs:
        for m, s in stretch(c, em, W, z):
            v = hm[m]
            if v != v:
                continue
            fam = "fade" if v < lo else ("follow" if v >= hi else None)
            if fam is None:
                continue
            sg = s if fam == "follow" else -s
            ev.append((m, "CE" if sg > 0 else "PE", fam))
    return sorted(ev)


RULES = {
    "ctl_fade_S10": ([(10, 0.2)], 9, 9),
    "ctl_follow_S10": ([(10, 0.2)], -1, -1),
    "hmm_S10_03_07": ([(10, 0.2)], 0.3, 0.7),
    "hmm_S10_fadecalm_only": ([(10, 0.2)], 0.3, 9),
    "hmm_S10_followbusy_only": ([(10, 0.2)], -1, 0.7),
    "hmm_S10_02_08": ([(10, 0.2)], 0.2, 0.8),
    "hmm_S60_03_07": ([(60, 0.5)], 0.3, 0.7),
    "hmm_S10+S60_03_07": ([(10, 0.2), (60, 0.5)], 0.3, 0.7),
}


def stats(T, days):
    if not len(T):
        return dict(n=0)
    dd = T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days).fillna(0.0)
    return dict(sessions=len(days), trades=len(T), per_day=round(len(T) / len(days), 2), winners=round(100 * (T.ret > 0).mean(), 1),
                per_trade=round(T.ret.mean(), 2), day_sum=round(dd.sum(), 1), t=round(dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))), 2))


def main():
    ALL = [D for D in h4.load() if sp(D["day"])]
    res = {k: [] for k in RULES}
    days = {}
    for D in ALL:
        em = D.get("em")
        if not em or not np.isfinite(em):
            continue
        c = np.asarray(D["c"], float)
        hm = np.r_[np.nan, rlab.hmm_filter(np.diff(c), em)]
        days[D["day"]] = (sp(D["day"]), bool(D["dte0"]))
        for k, (trigs, lo, hi) in RULES.items():
            for t in lab1.run(D, rule_sigs(c, em, hm, trigs, lo, hi), cool=1, model=True):
                res[k].append(t)
    rows = []
    for k, tr in res.items():
        T = pd.DataFrame(tr)
        for s_ in ("pre", "found"):
            for ex in (False, True):
                dl = [d for d, (a, b) in days.items() if a == s_ and b == ex]
                Tt = T[T.day.isin(dl)] if len(T) else T
                ds = sorted(dl); h = len(ds) // 2
                r = dict(rule=k, split=s_, days="expiry" if ex else "normal", **stats(Tt, dl))
                r["h1"] = stats(Tt[Tt.day.isin(ds[:h])], ds[:h]).get("day_sum"); r["h2"] = stats(Tt[Tt.day.isin(ds[h:])], ds[h:]).get("day_sum")
                rows.append(r)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(rlab.HERE, "c1_pre4y.csv"), index=False)
    with pd.option_context("display.width", 220):
        print(R.to_string(index=False))


if __name__ == "__main__":
    main()
