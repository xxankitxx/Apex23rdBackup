"""3 Dec (owner: "ok go ahead"): the "which side now" readings as a BOOK.

2 Dec's count (research/conductor/side_now.py) bought every 5 minutes, overlapping. Here it is one position at a
time: buy when the readings first give a side with at least K more readings one way (K = 2, 3, 4); no second buy on
that side until the agreement has dropped under K or turned. The leader's exit ladder. Written before any result.
  band   close outside the noise-area band of that minute       range  close outside the first 45 minutes' high/low
  move   20 points or more over the last 20 minutes             avg    10 points or more from the day's average so far
Three records: four years of 1-minute bars with a model option (found before 2025, judged after), the 372 sessions
with REAL option minute bars, and the recorded sessions per second (fastlab). Non-expiry days.

    py -3.13 research/published/pub7.py            -> research/published/out/pub7.txt"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pub1 as P1                                                         # noqa: E402
import pub2 as P2                                                         # noqa: E402
import lab1, h4                                                           # noqa: E402

KS = (2, 3, 4)


def scores(D, x):
    o, c = D["o"][0], D["c"]
    n = len(c)
    up = max(o, x["pc"]) * (1 + x["prof"]); dn = min(o, x["pc"]) * (1 - x["prof"])
    hi, lo = D["h"][:45].max(), D["l"][:45].min()
    avg = np.cumsum(c) / (np.arange(n) + 1)
    s = np.zeros(n, int)
    for b in range(5, min(n, 345)):
        k = (1 if c[b] > up[b] else -1 if c[b] < dn[b] else 0)
        if b >= 45:
            k += 1 if c[b] > hi else -1 if c[b] < lo else 0
        if b >= 20:
            mv = c[b] - c[b - 20]
            k += 1 if mv >= 20 else -1 if mv <= -20 else 0
        df = c[b] - avg[b]
        k += 1 if df >= 10 else -1 if df <= -10 else 0
        s[b] = k
    return s


def signals(s, K, first=5, last=344):
    out, state = [], 0
    for b in range(first, last + 1):
        v = 1 if s[b] >= K else -1 if s[b] <= -K else 0
        if v != 0 and v != state:
            out.append((b, "CE" if v > 0 else "PE", f"side{K}"))
        state = v
    return out


def tape(P):
    sys.path.insert(0, P1.ROOT)
    from apex import fastlab as FL
    from apex.engine import sidenow as SN
    from apex.engine.council import noise_brk as NB
    R = {K: {} for K in KS}
    for d in FL.days():
        D = FL.load_day(d)
        if D is None or D["dte0"]:
            continue
        band, _ = NB.band_for(d)
        memo, sc = {}, {}
        for b in range(5, 345):
            r = SN.read(60 * (b + 1) - 1, D["fwd"], band, memo)
            sc[b] = r["score"] if r else 0
        s = np.array([sc.get(b, 0) for b in range(345)])
        for K in KS:
            R[K][d] = FL.run(D, [(60 * (b + 1) - 1, side, tag) for b, side, tag in signals(s, K)])
    P(""); P(f"RECORDED SESSIONS per second (fastlab), {len(R[KS[0]])} non-expiry days")
    for K in KS:
        P2.line(P, f"at least {K} more readings one way", R[K])
        P2.line(P, f"at least {K}, same-side rule", {d: P2.same_side(t, "i_in") for d, t in R[K].items()})


def main():
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    if "--tape" in sys.argv:
        tape(P); return
    ALL = [D for D in h4.load() if D["day"] < P1.WINDOW]
    _V, ctx = P1.variants(ALL)
    O = pd.read_parquet(os.path.join(P1.W, "h1", "opt.parquet"), columns=["day"])
    optdays = set(O.day); del O
    ot = lab1._tab("opt"); groups = {d: g for d, g in ot.groupby("day")}
    M = {K: {} for K in KS}; R = {K: {} for K in KS}
    for D in ALL:
        d = D["day"]
        if D["dte0"]:
            continue
        x = ctx(D)
        if x is None:
            continue
        s = scores(D, x)
        Dr = None
        if d in optdays:
            lab1._C["opt"] = groups[d]
            Dr = lab1.load_day(d, exp=D["expiry"], dte=D["dte"], vix=D["vix"], with_opt=True)
            if Dr["opt"] is None:
                Dr = None
        for K in KS:
            sg = signals(s, K)
            M[K][d] = lab1.run(D, sg, model=True)
            if Dr is not None:
                R[K][d] = lab1.run(Dr, sg, model=False)
    lab1._C["opt"] = ot
    days = sorted(M[KS[0]])
    for lab, sel in ((f"FOUR YEARS, model option, FOUND before {P1.SPLIT}", lambda d: d < P1.SPLIT),
                     (f"FOUR YEARS, model option, JUDGED from {P1.SPLIT}", lambda d: d >= P1.SPLIT)):
        P(""); P(f"{lab}: {sum(sel(d) for d in days)} non-expiry sessions")
        for K in KS:
            P2.line(P, f"at least {K} more readings one way", {d: t for d, t in M[K].items() if sel(d)})
            P2.line(P, f"at least {K}, same-side rule", {d: P2.same_side(t) for d, t in M[K].items() if sel(d)})
    rd = sorted(R[KS[0]])
    P(""); P(f"REAL option minute bars: {len(rd)} non-expiry sessions, {rd[0]} to {rd[-1]} (halves split at {rd[len(rd) // 2]})")
    for K in KS:
        P2.line(P, f"at least {K} more readings one way", R[K])
        P2.line(P, f"at least {K}, same-side rule", {d: P2.same_side(t) for d, t in R[K].items()})
    P("  by quarter, real bars, day sums (2 | 3 | 4, no same-side rule)")
    q = lambda d: f"{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}"
    for qq in sorted({q(d) for d in rd}):
        dd = [d for d in rd if q(d) == qq]
        P(f"    {qq}  {len(dd):3d} days   " + " | ".join(f"{sum(P2.dpct(R[K][d]) for d in dd):+8.1f}" for K in KS))
    tape(P)
    import pickle
    pickle.dump(dict(model=M, real=R), open(os.path.join(P1.OUT, "pub7.pkl"), "wb"))
    open(os.path.join(P1.OUT, "pub7.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
