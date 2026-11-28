"""scan 3 (found split only, normal days): the carry finding of s10 (an option buyer's residual cost per hour is
lowest 10:00-13:30 and far from expiry) applied to the calculus entries: midday windows, a 45-minute hold cap."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\calculus")
import scan, calc, lab1s
FX = dict(sl=0.25, trail=60.0, hold=2700)
H = dict(hold=2700)
MID = dict(t0=2700, t1=15300)
def fmid(sig):
    return [s for s in sig if MID["t0"] <= s[0] <= MID["t1"]]
V = {
 "mid_ignite_v2_a1_def":   (lambda c, F: calc.ignite(F, v0=2.0, a0=1.0, **MID), None, None),
 "mid_ignite_v2_a1_h2700": (lambda c, F: calc.ignite(F, v0=2.0, a0=1.0, **MID), H, None),
 "mid_v40_2_alln_def":     (lambda c, F: calc.vel_follow(c, F, 2400, 2.0, False, tuple(range(1, 10)), **MID), None, None),
 "mid_ke15_fade_fx":       (lambda c, F: calc.energy(F, k0=15.0, follow=False, vmin=1.0, **MID), FX, None),
 "mid_spring0_x02_fx":     (lambda c, F: calc.spring0(c, F, 1800, 0.2, 1200, **MID), FX, None),
 "mid_fade20_z04_fx":      (lambda c, F: fmid(lab1s.sig_fade(c["D"], 20, 0.4)), FX, None),
}
res = scan.run(V, "found", day_types=("normal",), note="scan3: midday window + hold cap (carry finding s10), found only, normal days (s11_scan3.py)", tag="s11")
scan.summary(res, file=r"D:\ApexOptions\data\research\14nov\agents\calculus\scan_log.txt")
for k, (R, T) in res.items():
    if len(T): print(k, "CE/PE", T.groupby("side").ret.agg(["count", "mean"]).round(2).to_dict())
