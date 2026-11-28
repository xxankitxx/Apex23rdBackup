"""r2_four_year_proof: run the arena's price-only generators UNCHANGED on the four-year 1-minute bars (h4), before the
holdout year only, with the arena's own pricing and exit ladder (arena.run_day, model option).

How a 1-minute session becomes an arena session (no re-tuning of any generator):
  * per-second forward = a path through each bar's open -> the extreme nearer the open -> the other extreme -> close,
    linear in time, minus the day's futures-spot basis (lab1s.session then builds fs = EMA 5 s, T, iv exactly as the
    arena does for its own sessions; iv = h4's 20-session realised volatility x the fitted factor, the same number the
    arena's model days use);
  * ctx["X"] = lab1s.feats_full(D), ctx["meta"] from h4 (the arena reads the same pickle), ctx["M"] = None (no captured
    data before 2025);
  * every signal is SNAPPED to the last second of its minute (60*m+59): the decision is taken when the whole bar is
    known, so the within-bar path (a fiction) can never hand a generator information before it would have it. The
    minute-end readers (fades, opening range, tod, HMM) are unchanged by the snap; xfade, CUSUM and the champion's
    pullback are delayed to their minute's close;
  * entry at the next second (the next bar's open, + half spread), exits walked on the path by FL.exit_ladder.

Sessions used: before 2024-11-14 (the holdout year 2024-11-14 .. 2025-11-13 is the run owner's and is never touched),
plus the arena's "found" split (2026-05-07 .. 2026-10-16) for the calibration of bars + model against the arena."""
import os, sys, zlib, importlib.util
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
AG = r"D:\ApexOptions\data\research\14nov\agents"
WK = r"D:\ApexOptions\data\research\14nov\work"
THEME = "r2_four_year_proof"
HOLD0 = "2024-11-14"                     # first day of the owner's holdout year: nothing on or after it (until found)
FOUND = arena.SPLITS["found"]
N = FL.N


def allowed(day):
    return day < HOLD0 or FOUND[0] <= day <= FOUND[1]


def pre_days():
    m = lab1s.meta()
    return [d for d in sorted(m) if d < HOLD0 and m[d]["vix"] is not None and m[d].get("em")]


def found_days():
    m = lab1s.meta()
    return [d for d in sorted(m) if FOUND[0] <= d <= FOUND[1] and m[d]["vix"] is not None]


def synth_path(o, h, l, c):
    """per-second path through each 1-minute bar: open -> nearer extreme -> other extreme -> close."""
    out = np.empty(N)
    s = np.arange(60, dtype=float)
    for k in range(len(c)):
        a, hh, ll, z = float(o[k]), float(h[k]), float(l[k]), float(c[k])
        hh = max(hh, a, z); ll = min(ll, a, z)
        e1, e2 = (hh, ll) if (hh - a) <= (a - ll) else (ll, hh)
        L1, L2, L3 = abs(e1 - a), abs(e2 - e1), abs(z - e2)
        L = L1 + L2 + L3
        if L <= 0:
            out[60 * k:60 * k + 60] = a
            continue
        t1 = 59.0 * L1 / L; t2 = 59.0 * (L1 + L2) / L
        out[60 * k:60 * k + 60] = np.interp(s, [0.0, t1, t2 + 1e-9, 59.0 + 2e-9], [a, e1, e2, z])
    out[N - 1] = float(c[-1])
    return out


def ctx_1m(day):
    if not allowed(day):
        raise RuntimeError(f"{day} is not allowed (holdout or unused)")
    m = lab1s.meta().get(day)
    if m is None or m["vix"] is None:
        return None
    fwd = synth_path(m["o"], m["h"], m["l"], m["c"]) - float(m["basis"])
    D = lab1s.session(day, fwd=fwd)
    if D is None:
        return None
    return dict(day=day, D=D, X=lab1s.feats_full(D), M=None,
                meta=dict(pc=m.get("pc"), ph=m.get("ph"), pl=m.get("pl"), em=m.get("em"), rv20=m.get("rv20"),
                          gap=(m["o"][0] - m["pc"]) if m.get("pc") else None, open=float(m["o"][0] - m["basis"])))


def snap(sigs):
    out = []
    for s in sigs or []:
        i = int(s[0])
        out.append((60 * (i // 60) + 59,) + tuple(s[1:]))
    return out


def _load(path, fn="signals"):
    spec = importlib.util.spec_from_file_location("r2fy_" + os.path.basename(path).replace(".py", ""), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, fn)


def gens():
    """the price-only survivors (and the champion as the pooling reference), each exactly as its author left it."""
    sys.path.insert(0, os.path.join(AG, "tod_regimes"))
    import tod
    G = {}
    G["champion"] = (_load(os.path.join(WK, "gen_champion.py")), os.path.join(WK, "gen_champion.py"))
    G["orb_late"] = (_load(os.path.join(AG, "opening", "gen_orb_late.py")), os.path.join(AG, "opening", "gen_orb_late.py"))
    G["xfade"] = (_load(os.path.join(AG, "squeeze", "gen_xfade.py")), os.path.join(AG, "squeeze", "gen_xfade.py"))
    G["tod_minimal"] = (_load(os.path.join(AG, "tod_regimes", "gen_tod_minimal.py")), os.path.join(AG, "tod_regimes", "gen_tod_minimal.py"))
    G["tod_S10fade"] = (tod.make(regimes=[(tod.T0945, tod.T1300, "fade", ["S10"])], z=dict(S10=0.2)),
                        os.path.join(HERE, "gen_tod_s10fade.py"))
    G["tod_S60follow"] = (tod.make(regimes=[(tod.T1300, tod.T1430, "follow", ["S60"])], z=dict(S60=0.5)),
                          os.path.join(HERE, "gen_tod_s60follow.py"))
    G["hmm_fadecalm"] = (_load(os.path.join(AG, "regime", "gen_hmm_fadecalm.py")), os.path.join(AG, "regime", "gen_hmm_fadecalm.py"))
    G["cusum_flip"] = (_load(os.path.join(AG, "kalman_cp", "gen_cusum_flip.py")), os.path.join(AG, "kalman_cp", "gen_cusum_flip.py"))
    gp = os.path.join(AG, "auditor", "gens.py")
    for nm in ("fade60", "orbfade", "fade20"):
        G[nm] = (_load(gp, nm), os.path.join(HERE, f"gen_{nm}.py"))
    return G


# ── the time-of-day test: price-only triggers, each followed and faded, one bucket at a time ─────────────────────────
BUCKETS = ((0, 1800, "a_0915"), (1800, 6300, "b_0945"), (6300, 13500, "c_1100"), (13500, 18900, "d_1300"), (18900, N, "e_1430"))


def bucket_sigs(ctx):
    """{(trigger, mode, bucket): signals}; triggers from the tod agent's families (same z), plus a random control."""
    sys.path.insert(0, os.path.join(AG, "tod_regimes"))
    import families as F
    D, X = ctx["D"], ctx["X"]
    fs = D["fs"]; em = ctx["meta"]["em"]
    out = {}
    if not em or em != em:
        return out
    trig = {"S10": F.stretch(fs, em, 10, 0.2, 600), "S20": F.stretch(fs, em, 20, 0.3, 1200), "S60": F.stretch(fs, em, 60, 0.5, 1800),
            "ORB15": F.orb(fs, 900), "DAYX": F.dayx(D, X)}
    r = np.random.default_rng(zlib.crc32(("r2fy" + ctx["day"]).encode()))
    for a, b, bn in BUCKETS:
        for nm, ev in trig.items():
            for mode in ("fade", "follow"):
                out[(nm, mode, bn)] = [(i, F.side_of(s, mode), f"{mode[:2]}_{nm}") for i, s in ev if a <= i < b]
        ii = np.sort(r.integers(max(a, 60), min(b, 20700), 3))
        out[("RAND", "rand", bn)] = [(int(i), "CE" if r.random() < 0.5 else "PE", "rand") for i in ii]
    return out
