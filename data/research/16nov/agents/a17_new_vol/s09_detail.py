"""s09: trade-by-trade view of the CH-break book (rent900 >= 1 at a new 10-minute high / low) beside the live account:
which of its trades the account takes when it is pooled behind the c20 books, and which c20 trades that costs.

    py -3.13 -B s09_detail.py
"""
import time

import numpy as np

import common as C
import rules as R
import s05_run as S5
import twin as TW
from common import lab


def hm(ts):
    return time.strftime("%H:%M:%S", time.gmtime(ts + 19800))


out, nsig = S5.run({"ch": lambda c: R.ch_brk(c, 900, 1.0)})
by_day = out["ch"]
TW.save("ch_base", by_day)
base = TW.base()
extra = {d: {"a17": TW.to_sim(tr)} for d, tr in by_day.items() if tr}
res = lab.account(members=lab.LIVE_POOL + ["a17"], extra=extra)
idle_n = idle_sum = busy_n = busy_sum = 0
for day in sorted(by_day):
    tr = by_day[day]
    live = base[day]["trades"]
    new = res[day]["trades"]
    print(f"\n{day}  live {base[day]['ret_day_pct']:+.1f} %  with the book {res[day]['ret_day_pct']:+.1f} %   (book alone {lab.day_pct(tr):+.1f} %)")
    took = {(t["src"], int(t["t_in"])) for t in new}
    for t in tr:
        ts = t["t_open"] + t["i_in"]
        flat = not any(x["trigger_t"] <= ts < x["t_out"] for x in live)
        if flat:
            idle_n += 1; idle_sum += t["ret"]
        else:
            busy_n += 1; busy_sum += t["ret"]
        tk = ("a17", int(ts)) in took
        print(f"   book {t['t_in']}-{t['t_out']} {t['side']} {int(t['K'])} {t['ret']:+6.1f} % {t['why']:<10s} "
              f"{'live account FLAT' if flat else 'live account in a trade'}{'  -> TAKEN by the pooled account' if tk else ''}")
    lost = [x for x in live if (x["src"], int(x["t_in"])) not in {(y["src"], int(y["t_in"])) for y in new}]
    for x in lost:
        print(f"   c20 trade LOST to the book: {hm(x['t_in'])}-{hm(x['t_out'])} {x.get('rr')} {x['ret_pct']:+.1f} % ({x['src']})")
print(f"\nbook trades entered while the live account was flat: {idle_n}, sum {idle_sum:+.1f} %, mean {idle_sum / max(idle_n, 1):+.2f}")
print(f"book trades entered while the live account held a trade: {busy_n}, sum {busy_sum:+.1f} %, mean {busy_sum / max(busy_n, 1):+.2f}")
