"""s18: two day-shaped level items that the within-day shuffle cannot judge well (they hardly change inside a day):
trading OUTSIDE yesterday's range (inside_pd False) and the dealers' gamma regime (gex_regime DAMPEN).
Discovery: own trades of c20_9y, by day, and the account.  History (per-second year, four-year minute pattern):
inside / outside yesterday's range only (there is no gamma data in the history)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import common as C
import hist as Hh
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
df = C.table(["c20_9y"])
R = C.perm_returns(df, 5000, 7)
base = lab.account()
tests = {"outside yesterday's range (inside_pd False)": (lambda w, rr: w["inside_pd"] is False or w["inside_pd"] == 0, (df.f_inside_pd == 0).to_numpy()),
         "outside yesterday's range, normal days": (lambda w, rr: (w["inside_pd"] is False or w["inside_pd"] == 0) and w["dte"] > 0,
                                                    ((df.f_inside_pd == 0) & ~df.day.isin(lab.EXPIRY)).to_numpy()),
         "gex_regime DAMPEN": (lambda w, rr: w["gex_regime"] == "DAMPEN", (df.w_gex_regime == "DAMPEN").to_numpy()),
         "gex_balance > 0.10": (lambda w, rr: w["gex_balance"] > 0.10, (df.w_gex_balance.astype(float) > 0.10).to_numpy())}
for name, (fn, m) in tests.items():
    s = C.veto_stats(df, m, R)
    byd = df[m].groupby("day").ret_pct.agg(["size", "sum"])
    rest = df[~m].groupby("day").ret_pct.agg(["size", "sum"])

    def admit(trig, mm, t, taken, books, fn=fn):
        w = t.get("weather_trig") or {}
        try:
            return "veto" if fn(w, t["rr"]) else None
        except (KeyError, TypeError):
            return None
    c = lab.compare(lab.account(admit=admit), base, show=False)
    print(f"\n{name}: c20_9y blocks {s['n']} of {len(df)} ({s['lose']} L, {s['win']} W) on {s['days']} days, sum {s['sum']:+.1f}, mean {s['mean']:+.2f}, "
          f"shuffle p {s.get('p', float('nan')):.3f} | account {c['sum_diff']:+.1f}, better {c['better']}, worse {c['worse']}, same {c['same']}")
    print("   blocked by day: " + "  ".join(f"{d[5:]} {int(r['size'])}/{r['sum']:+.0f}" for d, r in byd.iterrows()))
    print("   account by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 0.05))

print("\nHISTORY: inside / outside yesterday's range at the entry (the future against yesterday's spot high / low moved by the opening basis)")
for nm, X in (("normal days, real class per second (Nov 2025 - Oct 2026)", Hh.normal()),
              ("expiry days, real class per second", Hh.expiry())):
    X = X.copy()
    s_ = X.px - X.basis
    out = (s_ > X.ph) | (s_ < X.pl)
    beyond_with = ((s_ > X.ph) & (X.d > 0)) | ((s_ < X.pl) & (X.d < 0))
    Rm = Hh.perm_matrix(X, 3000)
    print(nm, len(X), "trades")
    Hh.show(X, "outside yesterday's range", out, Rm)
    Hh.show(X, "beyond yesterday's range, trading further out", beyond_with, Rm)
    dd = X.assign(out=out).groupby("day").agg(o=("out", "mean"), r=("ret", "sum"))
    print(f"   sessions wholly outside: {int((dd.o == 1).sum())}, mean day sum {dd.r[dd.o == 1].mean():+.2f}; wholly inside: {int((dd.o == 0).sum())}, mean day sum {dd.r[dd.o == 0].mean():+.2f}")
M = Hh.minute()
M = M[(M.variant == "hl") & (M.model) & (M.dte > 0)].reset_index(drop=True)
s_ = M.px - M.basis
out = (s_ > M.ph) | (s_ < M.pl)
print("normal days, 1-minute pattern, four years", len(M), "trades")
Hh.show(M, "outside yesterday's range", out, Hh.perm_matrix(M, 2000))
print(f"   outside: n {int(out.sum())}, mean {M.ret[out].mean():+.2f}, win {100 * (M.ret[out] > 0).mean():.0f} % | inside: n {int((~out).sum())}, mean {M.ret[~out].mean():+.2f}, win {100 * (M.ret[~out] > 0).mean():.0f} %")
