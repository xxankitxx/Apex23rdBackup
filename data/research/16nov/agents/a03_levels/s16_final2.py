"""s16: the final forms, with the lab's own functions.
P2_06  normal days: the nearer of (the day's extreme ahead, the next floor pivot ahead) < 0.6 x the +10 % move
U      P1 (day's extreme ahead < 0.5 x, all days) or P2_06
Run: s16_final2.py P2_06 | U"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
from s13_final import room, pivroom, admit_of, mask_of


def p2_06(w, rr):
    return w["dte"] > 0 and min(room(w, rr), pivroom(w)) < 0.6


def u(w, rr):
    return room(w, rr) < 0.5 or p2_06(w, rr)


if __name__ == "__main__":
    which = sys.argv[1]
    if True:
        fn = {"P2_06": p2_06, "U": u}[which]
        base = lab.account()
        sb = lab.summary(base)
        new = lab.account(admit=admit_of(fn))
        print(which)
        sn = lab.summary(new, show=True)
        c = lab.compare(new, base)
        tot = c["sum_diff"]
        print("  account difference without each day in turn: " + "  ".join(f"{k[5:]} {tot - v:+.0f}" for k, v in c["by_day"].items() if abs(v) > 0.05))
        print(f"  last five sessions (9-16 Nov): {sum(sb['by_day'][k] for k in list(sb['by_day'])[-5:]):+.1f} -> {sum(sn['by_day'][k] for k in list(sn['by_day'])[-5:]):+.1f}")
        for b in (["c20_9y"], ["c20_9s"], ["c20_9v"], ["c20_9x"], ["c20_9t"], ["tp_c20_9y"], ["st15_c20_9y"]):
            lab.veto_test(mask_of(fn), books=b, n_perm=2000)
