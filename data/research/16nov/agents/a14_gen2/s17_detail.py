"""s17: what admission A (n02_ctl_mr behind the c20 books, only while range mode is on) actually does, day by day:
when it trades, how many, winners, the fade trades' own compounded result, the worst run of losers, the largest fall
of the day's capital caused by fade trades, and which c20 trades it pushed out of the account (a trade the live
account took in the baseline and cannot take now because a fade is open)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import pandas as pd

lab = C.lab
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
rm = lambda w, t: bool(C.f(w, "range_on")) is True       # noqa: E731
base = C.base()
new = C.acct("n02_ctl_mr", rm)
rows = []
lost_all = []
for day in lab.DISCOVERY:
    tr = new[day]["trades"]
    fd = [t for t in tr if t["src"] == "n02_ctl_mr"]
    cap = 1.0; peak = 1.0; mdd = 0.0; run = worst_run = 0
    for t in fd:
        r = t["exit"] / t["entry"] - 1.0
        cap *= 1 + r
        peak = max(peak, cap); mdd = min(mdd, cap / peak - 1.0)
        run = run + 1 if r < 0 else 0
        worst_run = max(worst_run, run)
    kb = {(t["src"], round(t["t_in"])) for t in base[day]["trades"]}
    kn = {(t["src"], round(t["t_in"])) for t in tr}
    lost = [t for t in base[day]["trades"] if (t["src"], round(t["t_in"])) not in kn]
    gained = [t for t in tr if t["src"] != "n02_ctl_mr" and (t["src"], round(t["t_in"])) not in kb]
    lost_all += [(day, t["src"], t["time_in"], round(t["ret_pct"], 1)) for t in lost]
    rows.append({"day": day[5:], "base_day": base[day]["ret_day_pct"], "new_day": new[day]["ret_day_pct"], "fades": len(fd),
                 "fade_wins": sum(1 for t in fd if t["pnl_rs"] > 0), "first": fd[0]["time_in"] if fd else "", "last": fd[-1]["time_in"] if fd else "",
                 "fades_compounded_pct": 100 * (cap - 1), "fade_worst_fall_pct": 100 * mdd, "worst_loser_run": worst_run,
                 "c20_lost": len(lost), "c20_lost_ret": sum(t["ret_pct"] for t in lost), "c20_new": len(gained),
                 "c20_new_ret": sum(t["ret_pct"] for t in gained), "occupied_min": new[day]["occupied_min"], "base_occ_min": base[day]["occupied_min"]})
t = pd.DataFrame(rows)
print(t.round(1).to_string(index=False))
print("\nc20 trades of the baseline that the account no longer takes (day, book, time, its result %):")
for x in lost_all:
    print("  ", x)
print(f"\nfade trades taken {int(t.fades.sum())}, winners {int(t.fade_wins.sum())}; days with fades {int((t.fades > 0).sum())}; "
      f"fade days up {(t[t.fades > 0].fades_compounded_pct > 0).sum()}, down {(t[t.fades > 0].fades_compounded_pct < 0).sum()}")
# 16 Nov, the day the owner complained about
print("\n16 Nov in detail (the account's trades with A):")
for x in new["2026-11-16"]["trades"]:
    print(f"   {x['time_in']} -> {x['time_out']}  {x['src']:11s} {x['rr']} {int(x['strike'])}  {x['entry']:.2f} -> {x['exit']:.2f}  "
          f"{100 * (x['exit'] / x['entry'] - 1):+.1f} %  {str(x['reason'])[:12]}  capital {x['capital_after']:,.0f}")
