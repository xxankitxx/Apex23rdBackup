"""s01: the four ideas at their FIRST settings (written before any result was seen), normal days, 10:00-14:30.
Prints every trade, the per-idea table and the account with the book pooled behind the live pool.
usage: py -3.13 -B s01_base.py [day ...]"""
import pickle
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
import rev_ideas as I  # noqa: E402

BASE = {
    "A_fbrk": I.FailedBreak,
    "B_vstl": I.VwapStall,
    "C_pdrj": I.variant(I.PrevDayReject, LEVELS=R.prior_levels),
    "D_exhs": I.Exhaustion,
}

if __name__ == "__main__":
    ds = sys.argv[1:] or R.days(normal_only=True)
    t0 = time.time()
    res = R.run(BASE, ds)
    print(f"{len(ds)} days x {len(BASE)} classes in {time.time() - t0:.0f} s")
    for n, r in res.items():
        print(R.line(n, r))
        for d in sorted(r):
            for t in r[d]:
                print(f"    {d} {t['t_in']}-{t['t_out']} {t['side']} {int(t['K'])} in {t['e']:.1f} out {t['x']:.1f} "
                      f"{t['ret']:+6.1f}% peak {t['peak']:+5.1f}% {t['why']:6s} | {t['tag']}")
    if not sys.argv[1:]:
        pickle.dump(res, open(os.path.join(R.HERE, "out_s01.pkl"), "wb"))
        for n, r in res.items():
            print(R.pline(n, R.pooled(r, n)))
