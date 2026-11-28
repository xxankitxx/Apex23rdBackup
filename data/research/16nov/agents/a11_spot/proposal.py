"""proposal.py: the two proposals of agent a11_spot, standalone (only lab is needed).
    py -3.13 -B proposal.py
P2 (recommended): the retest-breakout book spot_dc12_t12 joins the live pool and is copied ONLY when
      w["rv_ratio"] < 1.0 and (w["dte"] == 0 or w["day_before_expiry"])
   (a quiet retest, in the last two sessions of the weekly contract). The c20 books are untouched.
P1 (the same without the day condition):  w["rv_ratio"] < 1.0
Pool order does not matter (no same-second ties with the c20 books in 13 sessions); the book is listed last."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab

BOOK = "spot_dc12_t12"


def cond_p1(w):
    return w["rv_ratio"] < 1.0


def cond_p2(w):
    return w["rv_ratio"] < 1.0 and (w["dte"] == 0 or bool(w["day_before_expiry"]))


def make_admit(cond):
    def admit(trig, m, t, taken, books):
        if m["book"] != BOOK:
            return None                      # the live family is admitted as today
        w = t.get("weather_trig") or {}
        try:
            ok = cond(w)
        except (KeyError, TypeError):
            return "photograph item missing"
        return None if ok else "not this book's scenario"
    return admit


if __name__ == "__main__":
    base = lab.account()
    print("live account today:"); lab.summary(base, show=True)
    for name, cond in (("P2 quiet retest, last two sessions of the contract", cond_p2), ("P1 quiet retest, every day", cond_p1)):
        res = lab.account(members=lab.LIVE_POOL + [BOOK], admit=make_admit(cond))
        print("\n" + name); lab.summary(res, show=True); lab.compare(res, base)
    print("\nown trades of the book, veto of the hot retests (rv_ratio >= 1):")
    lab.veto_test(lambda r: r["w_rv_ratio"] >= 1.0, books=[BOOK])
