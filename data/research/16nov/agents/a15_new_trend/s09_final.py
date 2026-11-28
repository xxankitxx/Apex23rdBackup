"""s09: the last checks on SQ2.
 1. the one-file class sq_expand.Strategy (what would go into apex/engine/council) run by lab.play_class equals the
    research class ideas2.SQ2 trade for trade;
 2. its numbers for the report, with the account pooled behind the live pool (the brief's bar) and as a tier-2 filler;
 3. how short can the box be (W 300 / 450 against 600 / 900 / 1200): is "contraction" the story or just short momentum?
 4. take-over arbitration for a trend filler: the engine's rule against "no take-over when the live pool fires on the
    side the account already holds" (default and the 10-minute box);
 5. the bar on the first half and the second half of the sessions."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import runlib as R
import slim
import vec
import ctl
import sq_expand
from runlib import lab


class Book(sq_expand.Strategy):
    NAME = "sq_expand"


res = R.run([Book])["sq_expand"]
ref = R.load("out_s04_v2.pkl")["sq2"]
same = all([(t["i_in"], t["i_out"], round(t["ret"], 6)) for t in res[d]] == [(t["i_in"], t["i_out"], round(t["ret"], 6)) for t in ref[d]] for d in ref)
print("1. sq_expand.Strategy equals ideas2.SQ2 on all 12 sessions:", same, sum(len(v) for v in res.values()), "trades")
R.save(res, "out_s09_sq_expand.pkl")

print("\n2. sq_expand, the numbers")
s = R.stats(res)
print(R.line("sq_expand", s))
print("    by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in sorted(s["by_day"].items())))
a, c, _ = R.pooled(res, "sq_expand")
b, c2, _ = R.pooled_tier2(res, "sq_expand")
print(f"    account without its best day: behind {a['sum_without_best_day']:+.1f}, tier-2 {b['sum_without_best_day']:+.1f} (live alone +403.5)")
last5 = ["2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16"]
print("    the last five sessions (live alone +10.5): behind " + f"{sum(c['by_day'][d] for d in last5):+.1f}, tier-2 {sum(c2['by_day'][d] for d in last5):+.1f} (difference to the live account)")

PS = {d: vec.prep(d) for d in slim.days()}


def run(**kw):
    return {d: vec.seq(P, vec.sq2_events(P, **kw)[0]) for d, P in PS.items()}


def brief(name, tr):
    s = R.stats(tr)
    a, c, _ = R.pooled(tr, "x", show=False)
    b, c2, _ = R.pooled_tier2(tr, "x", show=False)
    k, c3, _ = R.pooled_tier2(tr, "x", show=False, same_side_keep=True)
    print(f"{name:<14} trades {s['n']:3d} days {s['days']:2d} up {s['days_up']:2d} win {100 * s['wins'] / max(s['n'], 1):3.0f} % mean {s['mean']:+5.2f} "
          f"day-sum {s['dsum']:+7.1f} w/o best {s['dsum_xbest']:+7.1f} normal {s['norm']:+7.1f} expiry {s['exp']:+7.1f} | behind {c['sum_diff']:+7.1f} "
          f"({c['better']}/{c['worse']}) | tier-2 {c2['sum_diff']:+7.1f} ({c2['better']}/{c2['worse']}, {b['takeovers']} t/o) | tier-2, same side kept "
          f"{c3['sum_diff']:+7.1f} ({c3['better']}/{c3['worse']}, {k['takeovers']} t/o)", flush=True)
    return tr


print("\n3. and 4. box length, with the three ways of pooling (difference to the live account, days better/worse)")
out = {}
for W in (300, 450, 600, 900, 1200):
    out[W] = brief(f"W={W}", run(W=W))
c = ctl.show("W=600", out[600], 45 * 60, 315 * 60, 300 * 60, modes=("dir", "blind"))
c = ctl.show("W=300", out[300], 45 * 60, 315 * 60, 300 * 60, modes=("dir", "blind"))

print("\n5. the default on each half of the 12 sessions (own day-sum; a rule found on one half should hold on the other)")
days = sorted(res)
for name, ds in (("19 Oct - 3 Nov (6 sessions)", days[:6]), ("4 Nov - 13 Nov (6 sessions)", days[6:])):
    for W in (900, 600):
        sub = {d: out[W][d] for d in ds}
        s = R.stats(sub)
        print(f"   {name} W={W}: trades {s['n']:2d}, winners {s['wins']:2d}, day-sum {s['dsum']:+7.1f}, w/o best {s['dsum_xbest']:+7.1f}, days up {s['days_up']}/{s['days']}")
