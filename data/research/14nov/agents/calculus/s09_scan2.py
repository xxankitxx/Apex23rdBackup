"""scan 2 (found split only): persistence near expiry, the s08 lead, priced in the arena."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\calculus")
import scan, calc
H = dict(hold=2700)
V = {
 "d1_v40_2_acc_def":    (lambda c, F: calc.vel_follow(c, F, 2400, 2.0, True, (1,)), None, None),
 "d1_v40_2_def":        (lambda c, F: calc.vel_follow(c, F, 2400, 2.0, False, (1,)), None, None),
 "d1_v40_1_def":        (lambda c, F: calc.vel_follow(c, F, 2400, 1.0, False, (1,)), None, None),
 "d1_v40_3_def":        (lambda c, F: calc.vel_follow(c, F, 2400, 3.0, False, (1,)), None, None),
 "d1_v20_2_def":        (lambda c, F: calc.vel_follow(c, F, 1200, 2.0, False, (1,)), None, None),
 "d1_v40_2_h2700":      (lambda c, F: calc.vel_follow(c, F, 2400, 2.0, False, (1,)), H, None),
 "d1_dopen05_def":      (lambda c, F: calc.open_follow(c, F, 0.5, (1,)), None, None),
 "d0_dopen05_exp":      (lambda c, F: calc.open_follow(c, F, 0.5, (0,)), None, None),
 "d0_dopen08_exp":      (lambda c, F: calc.open_follow(c, F, 0.8, (0,)), None, None),
 "d0_dopen05_v40_exp":  (lambda c, F: calc.open_follow(c, F, 0.5, (0,), vW=2400), None, None),
 "d0_v40_2_exp":        (lambda c, F: calc.vel_follow(c, F, 2400, 2.0, False, (0,)), None, None),
 "d0_dopen05_normlad":  (lambda c, F: calc.open_follow(c, F, 0.5, (0,)), None, dict(sl=0.15, trail=40.0, hold=2700, floor="ramp", ptrail=False, dt=0.52)),
 "ctl_d2plus_v40_2_def": (lambda c, F: calc.vel_follow(c, F, 2400, 2.0, False, tuple(range(2, 10))), None, None),
}
res = scan.run(V, "found", note="scan2: persistence near expiry (s08 lead), found only (s09_scan2.py)", tag="s09")
scan.summary(res, file=r"D:\ApexOptions\data\research\14nov\agents\calculus\scan_log.txt")
