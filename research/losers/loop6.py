"""1 Dec (late night), loop 8: rules read off loop 5's year tables (expiry days leak after the day turns), each ON TOP of
the live same-side rule, each on expiry days only (X) or every day (A). Read off the year, so the year columns are
in-sample for these; the WINDOW tables are the test. T3 is a loss-based halt: against the owner's standing rule,
measured only so the cost of that rule is known.

    py -3.13 research/losers/loop6.py            -> out/loop6.txt"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop3 as L3                                                        # noqa: E402

R1 = L3.r_live


def on(rule, exp_only):
    def f(t, taken, seen):
        if R1(t, taken, seen):
            return True
        if exp_only and not t.get("exp"):
            return False
        return rule(t, taken, seen)
    return f


def small_loss(t, taken, seen):
    p = taken[-1] if taken else None
    return bool(p and -8 < p["ret"] <= 0)


def gap_5_15(t, taken, seen):
    p = taken[-1] if taken else None
    return bool(p and 300 <= t["i_in"] - p["i_out"] < 900)


def down20(t, taken, seen):
    c = 1.0
    for p in taken:
        c *= 1 + p["ret"] / 100.0
    return c <= 0.80


def two_running(t, taken, seen):
    return len(taken) >= 2 and all(p["ret"] <= 0 for p in taken[-2:]) and (len(seen) == 0 or seen[-1] is taken[-1])


def after_loser_wait(mins):
    def f(t, taken, seen):
        p = taken[-1] if taken else None
        return bool(p and p["ret"] <= 0 and t["i_in"] - p["i_out"] < mins * 60)
    return f


L3.RULES = {"the book as it is": None, "R1 the live rule (same side after a loss)": R1}
for nm, rl in (("T1 skip the trade after a loss under 8 %", small_loss), ("T2 no entry 5 to 15 minutes after an exit", gap_5_15),
               ("T3 (a halt) stop once the day is down 20 %", down20), ("T4 after two losers running, skip one", two_running),
               ("T5 after a loser, wait 15 minutes", after_loser_wait(15)), ("T5 after a loser, wait 30 minutes", after_loser_wait(30))):
    L3.RULES[nm + ", expiry"] = on(rl, True)
    L3.RULES[nm + ", every day"] = on(rl, False)
L3.OUTFILE = "loop6.txt"
if __name__ == "__main__":
    L3.main()
