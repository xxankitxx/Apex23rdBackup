"""micro_1s ev1 analysis (found only): fade / follow of per-second velocity bursts, by horizon L and size z."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np, pandas as pd
E = pd.read_parquet(os.path.join(HERE, "ev1_found.parquet"))
days = sorted(E.day.unique()); half = set(days[: len(days) // 2])
E["half"] = np.where(E.day.isin(half), 1, 2)
E["tod"] = E.i // 1800                                       # half-hour bucket


def cs(y, d):
    ok = np.isfinite(y)
    if ok.sum() < 20:
        return "n<20"
    s = pd.Series(y[ok]).groupby(np.asarray(d)[ok]).mean()
    t = s.mean() / (s.std() / np.sqrt(len(s))) if len(s) > 2 else np.nan
    return f"{np.mean(y[ok]):+5.2f} t{t:+4.1f} w{100 * np.mean(y[ok] > 0):3.0f}"


for typ, ex in (("NORMAL", 0), ("EXPIRY", 1)):
    print(f"\n===== {typ}")
    print(f"{'L':>4} {'z':>4} {'n':>5} {'/day':>5} | fade: " + "  ".join(f"{l:>17}" for l in ("def", "h120", "h300", "h600", "t15")) +
          " | follow: def / h300 | fwd pts fade-dir F60 F300 F900 F1800 | h300 H1 / H2")
    for L in (30, 60, 120, 300):
        for z in (1.5, 2.0, 2.5, 3.0):
            S = E[(E.exp == ex) & (E.L == L) & (E.z >= z)]
            if len(S) < 20:
                continue
            nd = E[E.exp == ex].day.nunique()
            line = f"{L:>4} {z:>4} {len(S):>5} {len(S) / nd:5.1f} | "
            line += "  ".join(f"{cs(S[f'y_fd_{l}'].to_numpy(), S.day):>17}" for l in ("def", "h120", "h300", "h600", "t15"))
            line += " | " + " ".join(f"{cs(S[f'y_fl_{l}'].to_numpy(), S.day):>17}" for l in ("def", "h300"))
            line += " | " + " ".join(f"{S[f'F{h}'].mean():+5.1f}" for h in (60, 300, 900, 1800))
            line += " | " + " / ".join(cs(S[S.half == hh]["y_fd_h300"].to_numpy(), S[S.half == hh].day) for hh in (1, 2))
            print(line)
