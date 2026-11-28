"""scan 1 (found split only): the calculus families with default exits and a fade exit."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\calculus")
import scan, calc, lab1s
FX = dict(sl=0.25, trail=60.0, hold=2700)
V = {
 "ref_fade20_z06_def":   (lambda c, F: lab1s.sig_fade(c["D"], 20, 0.6), None, None),
 "ref_fade20_z06_fx":    (lambda c, F: lab1s.sig_fade(c["D"], 20, 0.6), FX, None),
 "ref_fade20_z04_fx":    (lambda c, F: lab1s.sig_fade(c["D"], 20, 0.4), FX, None),
 "brake_z045_w300_def":  (lambda c, F: calc.fade_brake(F, z=0.45), None, None),
 "brake_z045_w300_fx":   (lambda c, F: calc.fade_brake(F, z=0.45), FX, None),
 "brake_z03_w300_fx":    (lambda c, F: calc.fade_brake(F, z=0.3), FX, None),
 "turn_z045_w300_fx":    (lambda c, F: calc.fade_turn(F, z=0.45), FX, None),
 "turn_z03_w300_fx":     (lambda c, F: calc.fade_turn(F, z=0.3), FX, None),
 "inflect_z045_w300_fx": (lambda c, F: calc.fade_inflect(F, z=0.45), FX, None),
 "inflect_z03_w300_fx":  (lambda c, F: calc.fade_inflect(F, z=0.3), FX, None),
 "ignite_v2_a1_def":     (lambda c, F: calc.ignite(F, v0=2.0, a0=1.0), None, None),
 "agree_v15_def":        (lambda c, F: calc.agree(F, v0=1.5), None, None),
 "ke15_follow_def":      (lambda c, F: calc.energy(F, k0=15.0, follow=True, vmin=1.0), None, None),
 "ke15_fade_fx":         (lambda c, F: calc.energy(F, k0=15.0, follow=False, vmin=1.0), FX, None),
 "spring_x028_fx":       (lambda c, F: calc.spring(F, x0=0.28), FX, None),
 "spring_x02_fx":        (lambda c, F: calc.spring(F, x0=0.2), FX, None),
}
res = scan.run(V, "found", note="scan1: calculus families, found only (s01_scan.py)", tag="s01")
scan.summary(res, file=r"D:\ApexOptions\data\research\14nov\agents\calculus\scan_log.txt")
