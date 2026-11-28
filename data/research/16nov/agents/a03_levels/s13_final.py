"""s13: the proposals, re-run with the lab's own functions (lab.account, lab.compare, lab.veto_test) on the 13
discovery sessions, with the siblings and a leave-one-day-out of the account difference.

P1  room to the day's extreme ahead < 0.5 x the +10 % move (all days)
P1b the same at 0.75 x (the cut the independent history supports best on normal days)
P2  normal days only: the nearer of (the day's extreme ahead, the next floor pivot ahead) < 0.75 x the +10 % move
P3  P1 or P2

'the +10 % move' = 0.10 * premium / |delta| underlying points (what the option needs, first order, for +10 %)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab


def room(w, rr):
    return (w["dist_hi"] if rr == "CE" else w["dist_lo"]) * abs(w["delta"]) / (0.10 * w["premium"])


def pivroom(w):
    p = w.get("piv_next_ahead")
    return 99.0 if p is None or p != p else p * abs(w["delta"]) / (0.10 * w["premium"])


def p1(w, rr):
    return room(w, rr) < 0.5


def p1b(w, rr):
    return room(w, rr) < 0.75


def p2(w, rr):
    return w["dte"] > 0 and min(room(w, rr), pivroom(w)) < 0.75


def p3(w, rr):
    return p1(w, rr) or p2(w, rr)


PROPS = {"P1 room to day extreme < 0.5 x (all days)": p1, "P1b room to day extreme < 0.75 x (all days)": p1b,
         "P2 normal days: nearer of day extreme / pivot < 0.75 x": p2, "P3 = P1 or P2": p3}
KEYS = ("dist_hi", "dist_lo", "premium", "delta", "piv_next_ahead", "dte")


def admit_of(fn):
    def admit(trig, m, t, taken, books):
        w = t.get("weather_trig") or {}
        try:
            return "level veto" if fn(w, t["rr"]) else None
        except (KeyError, TypeError, ZeroDivisionError):
            return None                                  # a missing item does not block
    return admit


def mask_of(fn):
    def g(r):
        w = {k: r["w_" + k] for k in KEYS}
        try:
            return bool(fn(w, r["rr"]))
        except (KeyError, TypeError, ZeroDivisionError):
            return False
    return g


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else None
    base = lab.account()
    print("BASELINE:"); sb = lab.summary(base, show=True)
    for name, fn in PROPS.items():
        if which and not name.startswith(which + " "):
            continue
        print("\n" + "=" * 100 + "\n" + name)
        new = lab.account(admit=admit_of(fn))
        sn = lab.summary(new, show=True)
        c = lab.compare(new, base)
        d = c["by_day"]
        tot = c["sum_diff"]
        print("  account difference without each day in turn: " + "  ".join(f"{k[5:]} {tot - v:+.0f}" for k, v in d.items() if abs(v) > 0.05))
        print(f"  last five sessions (9-16 Nov): {sum(sb['by_day'][k] for k in list(sb['by_day'])[-5:]):+.1f} -> {sum(sn['by_day'][k] for k in list(sn['by_day'])[-5:]):+.1f}")
        for b in (["c20_9y"], ["c20_9s"], ["c20_9v"], ["c20_9x"], ["c20_9t"], ["tp_c20_9y"], ["st15_c20_9y"]):
            lab.veto_test(mask_of(fn), books=b, n_perm=2000)
