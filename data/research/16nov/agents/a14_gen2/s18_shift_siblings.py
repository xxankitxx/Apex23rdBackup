"""s18: two more attacks on admission A (n02_ctl_mr while range mode is on).
1 A shuffle that respects how the flag behaves. Range mode is on for long unbroken stretches, so picking the same
  NUMBER of trades at random inside a day (s05's test, lab.veto_test's kind) is too easy to beat or to fail by
  accident. Here the day's on/off pattern is kept whole and ROTATED along the day's fade trades by a random offset
  (5,000 times): is the real alignment of 'range mode on' with the good fades better than a shifted one?
2 The sibling fades in the same scenario, in the account: if 'fade inside a range' were a property of the market and
  not of one book's numbers, n02_relax and n01_ctl_price (a 60-s move then a 3-point turn) should gain too."""
import random
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import numpy as np
import pandas as pd

lab = C.lab
pd.set_option("display.width", 250)
d = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a14_gen2\o_cells.pkl")
for book in ("n02_ctl_mr", "n02_relax", "n01_ctl_price"):
    g = d[d.book == book].sort_values(["day", "t_in"])
    days = []
    for day, gg in g.groupby("day"):
        m = gg.c_rm_on.fillna(False).astype(bool).to_numpy()
        days.append((m, gg.ret_ab.to_numpy(float), gg.ret_pct.to_numpy(float)))
    obs_ab = sum(float(r[m].sum()) for m, r, _ in days)
    obs_ltp = sum(float(r[m].sum()) for m, _, r in days)
    rnd = random.Random(5)
    hits = 0
    sims = []
    for _ in range(5000):
        s = 0.0
        for m, r, _ in days:
            if m.any() and not m.all():
                s += float(r[np.roll(m, rnd.randrange(len(m)))].sum())
            else:
                s += float(r[m].sum())
        sims.append(s)
        hits += s >= obs_ab - 1e-9
    movable = sum(1 for m, _, _ in days if m.any() and not m.all())
    print(f"{book}: range-mode trades sum {obs_ab:+.1f} % at ask-bid ({obs_ltp:+.1f} at LTP); rotated patterns give a mean of "
          f"{np.mean(sims):+.1f}, sd {np.std(sims):.1f}; share of rotations at least as good: {hits / 5000:.3f} "
          f"({movable} days where the flag changes during the day)")
print()
rm = lambda w, t: bool(C.f(w, "range_on")) is True       # noqa: E731
rows = []
for book in ("n02_ctl_mr", "n02_relax", "n01_ctl_price", "n01_absorb", "fade_switch"):
    try:
        r = C.row(C.acct(book, rm), book=book)
    except Exception as e:                               # a book outside the charter may be missing on a day
        print(book, "not run:", e)
        continue
    by = r.pop("by_day")
    rows.append(dict({"book (range mode on)": book}, **{k: r[k] for k in ("sum", "diff", "diff_wo_best", "better", "worse", "p", "book_trades", "book_days", "book_wins")}))
print(pd.DataFrame(rows).to_string(index=False))
