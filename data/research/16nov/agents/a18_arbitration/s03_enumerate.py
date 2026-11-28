"""s03: every ordered one-, two- and three-book pool among the c20 books, the twins and the synthetic ts_c20_9y.
Then a leave-one-day-out check of 'pick the best pool on the other 12 days'."""
import itertools, pickle, time
from common import *

CAND = C20 + TW + [TS]
base = acct(LIVE)
bv = {d: base[d]["ret_day_pct"] for d in DAYS}
t0 = time.time()
R = {}
for k in (1, 2, 3):
    for pool in itertools.permutations(CAND, k):
        r = acct(list(pool))
        R[pool] = {d: r[d]["ret_day_pct"] for d in DAYS}
        R[pool]["_n"] = sum(r[d]["n"] for d in DAYS)
        R[pool]["_w"] = sum(r[d]["wins"] for d in DAYS)
print("pools:", len(R), "seconds:", round(time.time() - t0, 1))
pickle.dump(R, open(os.path.join(HERE, "s03_pools.pkl"), "wb"))


def stats(v):
    p = [v[d] for d in DAYS]
    return dict(sum=sum(p), nobest=sum(p) - max(p), up=sum(x > 0 for x in p), worst=min(p),
                exp=sum(v[d] for d in DAYS if d in EXP), norm=sum(v[d] for d in DAYS if d not in EXP),
                last5=sum(p[-5:]), better=sum(v[d] > bv[d] + 1e-9 for d in DAYS), worse=sum(v[d] < bv[d] - 1e-9 for d in DAYS),
                n=v["_n"], w=v["_w"])


def show(title, pools, top=12, key="sum"):
    print(title)
    rows = sorted(((stats(R[p]), p) for p in pools), key=lambda x: -x[0][key])
    for s, p in rows[:top]:
        print(f"  {' > '.join(p):44s} sum {s['sum']:+8.1f} noBest {s['nobest']:+7.1f} up {s['up']:2d} worst {s['worst']:+6.1f} n {s['n']:3d} W {s['w']:2d} "
              f"exp {s['exp']:+7.1f} norm {s['norm']:+7.1f} last5 {s['last5']:+6.1f} | vs live better {s['better']} worse {s['worse']}")
    return rows


print(f"  {'LIVE POOL (9y > 9s > 9v > 9x > 9t)':44s} sum {sum(bv.values()):+8.1f}")
one = [p for p in R if len(p) == 1]; two = [p for p in R if len(p) == 2]; three = [p for p in R if len(p) == 3]
show("single-book pools (all 15):", one, top=15)
show("best two-book pools by sum:", two, top=15)
show("best two-book pools by sum without the best day:", two, top=10, key="nobest")
show("best three-book pools by sum:", three, top=15)
show("best three-book pools by sum without the best day:", three, top=10, key="nobest")
show("best three-book pools on normal days:", three, top=10, key="norm")
show("best two-book pools on normal days:", two, top=10, key="norm")
show("best single on normal days:", one, top=6, key="norm")
show("best single on expiry days:", one, top=6, key="exp")
show("best two-book pools on expiry days:", two, top=6, key="exp")

# how much of the ranking is the leader?  group pairs / triples by their first member
import statistics as st
print("\nmean sum of all pools by FIRST member (the exit owner):")
for b in CAND:
    s1 = stats(R[(b,)])["sum"]
    s2 = [stats(R[p])["sum"] for p in two if p[0] == b]
    s3 = [stats(R[p])["sum"] for p in three if p[0] == b]
    print(f"  {b:12s} alone {s1:+8.1f}   pairs: mean {st.mean(s2):+8.1f} min {min(s2):+8.1f} max {max(s2):+8.1f}   triples: mean {st.mean(s3):+8.1f} min {min(s3):+8.1f} max {max(s3):+8.1f}")
print("\nshare of pairs / triples that beat their own leader alone:")
for b in CAND:
    s1 = stats(R[(b,)])["sum"]
    print(f"  {b:12s} pairs {sum(stats(R[p])['sum'] > s1 + 1e-9 for p in two if p[0] == b):2d}/{sum(p[0] == b for p in two)}   "
          f"triples {sum(stats(R[p])['sum'] > s1 + 1e-9 for p in three if p[0] == b):3d}/{sum(p[0] == b for p in three)}")

# leave-one-day-out: choose the best pool of each size on the other 12 days, score it on the day left out
print("\nleave-one-day-out, 'take the pool with the highest sum on the other 12 days':")
for name, pools in (("single", one), ("pair", two), ("triple", three), ("any size", list(R))):
    tot_, picks = 0.0, []
    for d in DAYS:
        best = max(pools, key=lambda p: sum(R[p][x] for x in DAYS if x != d))
        tot_ += R[best][d]; picks.append((d[5:], ">".join(best), round(R[best][d], 1)))
    print(f"  {name:8s}: held-out sum {tot_:+8.1f}  (live pool {sum(bv.values()):+.1f}, c20_9y alone {stats(R[('c20_9y',)])['sum']:+.1f})")
    print("     picks:", sorted(set(x[1] for x in picks)))
    print("     by day:", "  ".join(f"{a} {c:+.0f}" for a, b, c in picks))
print("\nleave-one-day-out restricted to pools WITHOUT the exit twins that were fitted on these days (c20 books only):")
c20only = [p for p in R if all(b in C20 for b in p)]
for k in (1, 2, 3):
    pools = [p for p in c20only if len(p) == k]
    tot_ = 0.0; picks = []
    for d in DAYS:
        best = max(pools, key=lambda p: sum(R[p][x] for x in DAYS if x != d))
        tot_ += R[best][d]; picks.append(">".join(best))
    print(f"  size {k}: held-out sum {tot_:+8.1f}   picks {sorted(set(picks))}")
