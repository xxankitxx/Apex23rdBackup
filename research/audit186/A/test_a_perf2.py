import statistics, time
from apex.engine import paper
from tests.test_ideas184_accounts import _round_trip
from test_a_perf import recon_184
def med(fn, reps=1000, batches=15):
    out = []
    for _ in range(batches):
        t0 = time.perf_counter()
        for _ in range(reps): fn()
        out.append((time.perf_counter() - t0) / reps * 1e6)
    return "median %.2f min %.2f" % (statistics.median(out), min(out))
def test_p():
    cb, _, _, t = _round_trip()
    for n in (1, 25):
        tr = [paper.ClosedTrade(dict(t)) for _ in range(n)]
        for _ in range(2):
            print(f"\n  {n} closes: updated", med(lambda: paper._account_totals(tr)), "| recon184", med(lambda: recon_184(tr)))
