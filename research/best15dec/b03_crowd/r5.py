import os
import rules as RU
from rk import test
R = 5; p = os.environ["PART"]
if p == "a":
    test("r5 C fade avg60>=0 N", RU.C(0.0), R)
    test("r5 A+B", RU.both(RU.A(), RU.B()), R)
    test("r5 A+C", RU.both(RU.A(), RU.C()), R)
    test("r5 A+D", RU.both(RU.A(), RU.D()), R)
    test("r5 A+B+C", RU.both(RU.A(), RU.B(), RU.C()), R)
    test("r5 A+B+D", RU.both(RU.A(), RU.B(), RU.D()), R)
    test("r5 A+B+C+D", RU.both(RU.A(), RU.B(), RU.C(), RU.D()), R)
    test("r5 B+C", RU.both(RU.B(), RU.C()), R)
    test("r5 A(L only)+B+C", RU.both(RU.A(fams="L"), RU.B(), RU.C()), R)
    # neighbours of the three-rule set
    for a in (0.64, 0.70):
        test(f"r5 A{a}+B+C", RU.both(RU.A(a), RU.B(), RU.C()), R)
    for b in (20, 24):
        test(f"r5 A+B{b}+C", RU.both(RU.A(), RU.B(b), RU.C()), R)
    for c in (-0.5, 0.5):
        test(f"r5 A+B+C{c}", RU.both(RU.A(), RU.B(), RU.C(c)), R)
    for w in (45, 75):
        test(f"r5 A w{w}+B+C", RU.both(RU.A(w=w), RU.B(), RU.C()), R)
