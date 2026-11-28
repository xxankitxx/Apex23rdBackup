"""s21: the two admissions' numbers from the bench's own tools, exactly as another reader would re-run them.
A  members = LIVE_POOL + ["n02_ctl_mr"], n02_ctl_mr admitted only when w["range_on"] is True
B  members = LIVE_POOL + ["p02_top1"], no condition
lab.summary, lab.compare (20,000 sign flips) and, for A, lab.veto_test read the other way round: blocking the fade's
trades taken while range mode is OFF (the trades the scenario refuses) against blocking the same number at random."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

base = lab.account()
print("BASELINE"); lab.summary(base, show=True)


def admit_a(trig, m, t, taken, books):
    if m["book"] != "n02_ctl_mr":
        return None                                    # the c20 books are never filtered
    w = t.get("weather_trig") or {}
    return None if w.get("range_on") is True else "range mode is off"


a = lab.account(members=lab.LIVE_POOL + ["n02_ctl_mr"], admit=admit_a)
print("\nA: n02_ctl_mr behind the c20 books, only while range mode is on"); lab.summary(a, show=True); ca = lab.compare(a, base)
b = lab.account(members=lab.LIVE_POOL + ["p02_top1"])
print("\nB: p02_top1 behind the c20 books"); lab.summary(b, show=True); cb = lab.compare(b, base)
print("\nA, the shuffle test on the fade's own trades (block = range mode off or unknown):")
v = lab.veto_test(lambda r: not (r["w_range_on"] is True or r["w_range_on"] == True), books=["n02_ctl_mr"])  # noqa: E712
print("  blocked by day:", v["blocked_by_day"])
last5 = ["2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16"]
print("\nlast five sessions: baseline", round(sum(base[d]["ret_day_pct"] for d in last5), 1), " A", round(sum(a[d]["ret_day_pct"] for d in last5), 1),
      " B", round(sum(b[d]["ret_day_pct"] for d in last5), 1))
for name, res, bk in (("A", a, "n02_ctl_mr"), ("B", b, "p02_top1")):
    tr = [t for d in res for t in res[d]["trades"] if t["src"] == bk]
    w = sum(1 for t in tr if t["pnl_rs"] > 0); l = sum(1 for t in tr if t["pnl_rs"] < 0)
    print(f"{name}: {bk} trades taken {len(tr)} on {len({d for d in res for t in res[d]['trades'] if t['src'] == bk})} days, winners {w}, losers {l}, "
          f"mean {sum(100 * (t['exit'] / t['entry'] - 1) for t in tr) / len(tr):+.2f} % a trade; account losers {sum(1 for d in res for t in res[d]['trades'] if t['pnl_rs'] < 0)} "
          f"of {sum(len(res[d]['trades']) for d in res)} trades (baseline 49 of 103)")
