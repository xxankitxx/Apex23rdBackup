"""s04: the ideas through lab.play_class with four plain exit sets (written down before running), normal days.

  X0  first settings: stop -13 %, target +20 %, 40 min, structure stop 3 points past the pattern's extreme
  X1  the same without the structure stop
  X2  stop -15 %, no target, give-back trail (armed at +10 %, keeps half the peak gain), 60 min, structure stop 10 pts
  X3  quick: stop -10 %, target +10 %, 15 min, no structure stop
  X4  docs/60's fade exits: stop -25 %, give-back trail (armed +15 %, keeps half), 45 min, no structure stop

Per idea and exit set: trades, days, winners, sum of all-in day %, the same without the best day, and the live account
with the book pooled BEHIND the five c20 books (lab.account + lab.compare).
usage: py -3.13 -B s04_exits.py A|B|C|D|A8
"""
import os
import pickle
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
import rev_ideas as I  # noqa: E402

V = I.variant
ENTRY = {
    "A": I.FailedBreak,
    "A8": V(I.FailedBreak, WIN=30 * 60, MATURE=10 * 60),
    "B": I.VwapStall,
    "C": V(I.PrevDayReject, LEVELS=R.prior_levels),
    "D": I.Exhaustion,
}
EXITS = {
    "X0": dict(),
    "X1": dict(XSTOP=None),
    "X2": dict(SL=0.15, TP=None, TR_ARM=0.10, TR_KEEP=0.5, HOLD=60 * 60, XSTOP=10.0),
    "X3": dict(SL=0.10, TP=0.10, HOLD=15 * 60, XSTOP=None),
    "X4": dict(SL=0.25, TP=None, TR_ARM=0.15, TR_KEEP=0.5, HOLD=45 * 60, XSTOP=None),
}


def build(which):
    out = {}
    for x, kw in EXITS.items():
        kw = dict(kw)
        if which == "C" and "XSTOP" in kw:          # C's structure stop is the level itself (BRK + 3): X1/X3/X4 switch it off
            xs = kw.pop("XSTOP")
            if xs is None:
                kw["_stop_hit"] = lambda self, i, D, pos, f: None
        if which == "B" and kw.get("XSTOP", 1) is None:
            pass                                    # B keeps its price target (the average); only the extreme stop goes
        out[f"{which}_{x}"] = V(ENTRY[which], **kw)
    return out


if __name__ == "__main__":
    which = sys.argv[1]
    cl = build(which)
    t0 = time.time()
    res = R.run(cl, R.days(normal_only=True))
    print(f"{which}: {len(cl)} exit sets in {time.time() - t0:.0f} s")
    pickle.dump(res, open(os.path.join(R.HERE, f"out_s04_{which}.pkl"), "wb"))
    for n, r in res.items():
        print(R.line(n, r))
    for n, r in res.items():
        print(R.pline(n, R.pooled(r, n)))
