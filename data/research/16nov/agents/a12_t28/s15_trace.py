"""s15: the account's trade list, day by day, with t28_dur20 as a yielding guest (the whole book): a trace to read.
Also the guest trades of 16 Nov for the candidates (the owner's idle day)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, sod
import ysim
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
base = lab.account()


def hm(ts):
    s = int(sod(ts)); return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


res, info = ysim.run(["t28_dur20"], base=base)
for d in ["2026-10-26", "2026-11-06", "2026-11-09", "2026-11-16"]:
    print(f"\n{d}: live account {base[d]['ret_day_pct']:+.1f} %, with the yielding guest {res[d]['ret_day_pct']:+.1f} %")
    for t in res[d]["trades"]:
        src = t["src"] if t["src"] != ysim.GUEST else "GUEST t28_dur20"
        print(f"   {hm(t['trigger_t'])} -> {hm(t['t_out'])}  {src:16s} {t['rr']} {int(t['strike'])}  {t['entry']:7.2f} -> {t['exit']:7.2f}  {t['ret_pct']:+6.1f} %  "
              f"capital {t['capital_after']:>10,.0f}  {str(t['reason'])[:44]}")
print("\n16 Nov guest trades by candidate:")
for book, cond, nm in (("lvl_trail_re", None, "whole book"), ("t28_tt8", None, "whole book"),
                       ("t28_fill", lambda trig, t, w, taken, g: t.get("ep_type") == "SPOT-RETEST-FILL", "filler only")):
    r2, i2 = ysim.run([book], cond=cond, base=base, days=["2026-11-16"])
    r = pd.DataFrame(i2["rows"])
    print(f" {book} ({nm}): account {r2['2026-11-16']['ret_day_pct']:+.1f} % (live {base['2026-11-16']['ret_day_pct']:+.1f})")
    if len(r):
        print(r[["trig", "rr", "strike", "ep_type", "ret", "cut", "out", "reason", "idle_min"]].to_string(index=False))
