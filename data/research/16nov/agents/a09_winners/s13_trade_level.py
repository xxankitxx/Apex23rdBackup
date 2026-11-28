"""s13: trade-level view of the two exit twins against c20_9y on the SAME trigger (book level), with an exact
sign-flip test over the changed trades, and which of the changed days were outside each twin's design window.
st15 was written on 14 Nov from normal sessions up to 11 Nov (its docstring calls 12 and 13 Nov 'untouched');
tp60 was written on 13 Nov, with 9 Nov as its test day. 16 Nov is after both."""
import itertools
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250)
df = lab.trades()


def exact(d):
    obs = abs(sum(d))
    hit = sum(1 for s in itertools.product((1, -1), repeat=len(d)) if abs(sum(a * b for a, b in zip(s, d))) >= obs - 1e-9)
    return hit / 2 ** len(d)


for twin, forward in (("st15_c20_9y", ["2026-11-12", "2026-11-13", "2026-11-16"]), ("tp_c20_9y", ["2026-11-09"])):
    a = df[df.book == "c20_9y"].assign(trig_s=lambda x: x.trigger_t.round(0))
    b = df[df.book == twin].assign(trig_s=lambda x: x.trigger_t.round(0))
    m = a.merge(b, on=["day", "trig_s", "key"], suffixes=("_y", "_tw"))
    ch = m[(m.t_out_y - m.t_out_tw).abs() > 1].copy()
    ch["d"] = ch.ret_pct_tw - ch.ret_pct_y
    d = ch.d.tolist()
    print(f"== {twin}: {len(a)} c20_9y trades, {len(b)} twin trades, {len(m)} on the same trigger, {len(ch)} with a different exit on {ch.day.nunique()} days")
    print(f"   on those trades: c20_9y {ch.ret_pct_y.sum():+.1f} %, twin {ch.ret_pct_tw.sum():+.1f} %, change {sum(d):+.1f} %; "
          f"twin better on {sum(v > 0 for v in d)}, worse on {sum(v < 0 for v in d)}; exact sign-flip p over the trades {exact(d):.3f}")
    byday = ch.groupby("day").d.agg(["size", "sum"]).round(1)
    byday["after_design"] = [x in forward for x in byday.index]
    print(byday.to_string())
    f = ch[ch.day.isin(forward)]
    print(f"   days after the twin was designed ({', '.join(x[5:] for x in forward)}): {len(f)} changed trades, change {f.d.sum():+.1f} %, "
          f"better {int((f.d > 0).sum())}, worse {int((f.d < 0).sum())}")
    print("   c20_9y losers among the changed trades: %d; of them the twin turned %d into winners and made %d smaller losses"
          % ((ch.ret_pct_y <= 0).sum(), ((ch.ret_pct_y <= 0) & (ch.ret_pct_tw > 0)).sum(), ((ch.ret_pct_y <= 0) & (ch.ret_pct_tw <= 0) & (ch.d > 0)).sum()))
    print()
