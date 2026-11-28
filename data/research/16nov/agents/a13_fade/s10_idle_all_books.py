"""s10: is "the account has been flat for N minutes" a general device, or luck with the thrust books?
Every non-account, non-pool book of the dataset pooled behind the live pool under the SAME idle gate (N = 0, 30, 60, 90).
Reported as a distribution (how many books make the account better), not as a ranking to pick from."""
import statistics

import common as C
from common import lab

bt = lab.books_table()
books = [r.book for r in bt.itertuples() if r.family != "account" and r.book not in lab.LIVE_POOL]
fam = dict(zip(bt.book, bt.family))
NS = [0, 30, 60, 90]


def gate(n):
    return lambda w, t, trig, taken: C.idle_min(w, trig, taken) >= n


rows = []
for b in books:
    r = {"book": b, "family": fam[b]}
    for n in NS:
        o = C.acct("", [b], gate(n), quiet=True)
        r[n] = o
    rows.append(r)

print(f"{len(books)} books, each pooled alone behind the live pool under the idle gate")
for n in NS:
    d = [r[n]["diff"] for r in rows]
    ex = [r[n]["extra_n"] for r in rows]
    c20 = [r[n]["c20"] for r in rows]
    own = [r[n]["extra_sum_ret"] for r in rows]
    bw = [(r[n]["better"], r[n]["worse"]) for r in rows]
    print(f"idle>={n:3d}: account diff median {statistics.median(d):+7.1f}, mean {statistics.mean(d):+7.1f}; books with diff > 0: {sum(v > 0 for v in d):3d} of {len(d)}; "
          f"books better on more days than worse: {sum(b_ > w_ for b_, w_ in bw):3d}; median extra trades {statistics.median(ex):5.1f}; "
          f"median c20 trades kept {statistics.median(c20):5.1f} of 103; median own sum of the extra trades {statistics.median(own):+6.1f}")

print("\nby family, idle >= 60: books, books with diff > 0, median diff, median extra trades, median own sum of extra trades")
fams = sorted(set(fam[b] for b in books))
for f in fams:
    rr = [r for r in rows if r["family"] == f]
    d = [r[60]["diff"] for r in rr]
    print(f"  {f:10s} {len(rr):3d} books  {sum(v > 0 for v in d):3d} up  median diff {statistics.median(d):+7.1f}  "
          f"median extra {statistics.median([r[60]['extra_n'] for r in rr]):5.1f}  median own {statistics.median([r[60]['extra_sum_ret'] for r in rr]):+6.1f}")

print("\nthe charter books and the thrust books in this list, idle >= 60 (diff / extra trades / better-worse):")
for r in rows:
    if r["family"] in ("fade", "fade_old", "thrust", "straddle") or r["book"] == "premium_momentum":
        print(f"  {r['book']:18s}" + "  ".join(f"N={n}: {r[n]['diff']:+7.1f}/{r[n]['extra_n']:3d}/{r[n]['better']}-{r[n]['worse']}" for n in NS))

print("\nall books at idle >= 60, sorted by account diff (context only: picking from this list is multiple testing over", len(books), "books)")
for r in sorted(rows, key=lambda r: -r[60]["diff"]):
    o = r[60]
    print(f"  {r['book']:22s} {r['family']:9s} diff {o['diff']:+7.1f} (w/o best {o['diff_wo_best']:+7.1f}) better {o['better']} worse {o['worse']} extra {o['extra_n']:3d} "
          f"(W {o['extra_w']:2d}, {o['extra_days']:2d} days, own {o['extra_sum_ret']:+6.0f}) c20 {o['c20']}")
