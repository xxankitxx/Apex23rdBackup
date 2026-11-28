"""sweep 2, FOUND split, EXPIRY days only: the delta target chosen by the theta regime. On expiry day theta per
minute is a large share of an at-the-money premium (about 1/(2 x minutes left)); a deeper in-the-money strike pays a
far smaller share of its premium in theta for the same direction. Same entries, different delta targets:
the champion's own expiry breakout (dt 0.65 is the champion), the 60-minute fade, and the theta-hurdle rules."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\greeks_select")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import sweep, lab1s
from gk import make


def champ_exp(dt=None, late=None, late_from=180):
    def f(ctx):
        D, X = ctx["D"], ctx["X"]
        if not D["dte0"]:
            return []
        out = []
        for (i, side, tag) in lab1s.sig_exp(D, X):
            d = dt if (late is None or i // 60 < late_from) else late
            out.append((i, side, "cexp", dict(dt=d)) if d is not None else (i, side, "cexp"))
        return out
    return f


def fade_exp(W, z, dt):
    def f(ctx):
        D = ctx["D"]
        if not D["dte0"]:
            return []
        return [(i, s, t, dict(dt=dt)) for (i, s, t) in lab1s.sig_fade(D, W, z)]
    return f


V = {"cexp_dt65_champ": champ_exp(None), "cexp_dt52": champ_exp(0.52), "cexp_dt75": champ_exp(0.75),
     "cexp_dt85": champ_exp(0.85), "cexp_dt65_late80": champ_exp(0.65, late=0.80),
     "fade60e_dt65": fade_exp(60, 0.7, 0.65), "fade60e_dt80": fade_exp(60, 0.7, 0.80),
     "mom_W20_g0.20_e_dt80": make(mode="mom", W=20, g=0.20, dt=0.80, days="expiry"),
     "mom_W20_g0.30_e_dt80": make(mode="mom", W=20, g=0.30, dt=0.80, days="expiry"),
     "fade_W20_g0.05_e_dt80": make(mode="fade", W=20, g=0.05, dt=0.80, days="expiry"),
     "fade_W20_g0.15_e_dt80": make(mode="fade", W=20, g=0.15, dt=0.80, days="expiry")}

if __name__ == "__main__":
    out = sweep.evaluate_many(V, split="found", day_types=("expiry",), note="sweep2 found expiry, delta by theta regime",
                              save_trades=r"D:\ApexOptions\data\research\14nov\agents\greeks_select\sweep2_found_trades.parquet")
    R = sweep.show(out)
    R.to_csv(r"D:\ApexOptions\data\research\14nov\agents\greeks_select\sweep2_found.csv", index=False)
