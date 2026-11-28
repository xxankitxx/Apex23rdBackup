"""micro_1s ev1 analysis 2 (found only): all crossing events (z just above 1.2) by horizon L, fade vs follow."""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
E = pd.read_parquet(os.path.join(HERE, "ev1_found.parquet"))
days = sorted(E.day.unique()); h = set(days[: len(days) // 2]); E["half"] = np.where(E.day.isin(h), 1, 2)


def cs(y, d):
    ok = np.isfinite(y)
    s = pd.Series(y[ok]).groupby(np.asarray(d)[ok]).mean(); t = s.mean() / (s.std() / np.sqrt(len(s)))
    return f"{np.mean(y[ok]):+5.2f} t{t:+4.1f} w{100 * np.mean(y[ok] > 0):3.0f}"


for ex in (0, 1):
    print("EXPIRY" if ex else "NORMAL")
    for L in (30, 60, 120, 300):
        S = E[(E.exp == ex) & (E.L == L)]
        print(L, len(S), round(len(S) / S.day.nunique(), 1))
        print("   fade  " + " | ".join(f"{l}: " + cs(S[f"y_fd_{l}"].to_numpy(), S.day) for l in ("def", "h120", "h300", "h600", "t15")))
        print("   follow def " + cs(S.y_fl_def.to_numpy(), S.day) + "  h300 " + cs(S.y_fl_h300.to_numpy(), S.day))
        print("   fwd pts (fade dir) " + " ".join(f"F{x} {S[f'F{x}'].mean():+.2f}" for x in (30, 60, 120, 300, 900, 1800)))
        print("   fade h300 H1 / H2 " + cs(S[S.half == 1].y_fd_h300.to_numpy(), S[S.half == 1].day) + " / " + cs(S[S.half == 2].y_fd_h300.to_numpy(), S[S.half == 2].day))
