"""s13: the two admissions that cleared the brief's bar in s04/s07, put through the checks a sceptic would ask for.
  A  n02_ctl_mr (plain 30-s mean reversion) admitted behind the c20 books ONLY while range mode is on
  B  p02_top1 (forecast edge at the artefact's 99th percentile) admitted behind the c20 books, no scenario
1 the added book re-priced at the recorded quotes (buy at entry_ask, sell at exit_bid), then also minus 0.25 % of
  premium a round trip for charges; the c20 trades stay exactly as the engine recorded them
2 what the added trades did to each day as a RATIO (1 + new day) / (1 + old day) - 1: the account compounds, so the
  plain difference of day results is inflated on the days the c20 books made a lot (27 Oct: +532 %)
3 leave one day out; first seven sessions against last six
4 neighbours of 'range mode on' for A (other ways to say 'inside an established range')
5 A as the owner worded it: admit the scenario on a day only if its record on EARLIER days is positive"""
import copy
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import pandas as pd

lab = C.lab
pd.set_option("display.width", 280); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
B = lab.books_by_day()
base = C.base()
DAYS = lab.DISCOVERY


def repriced(book, charge_pct=0.0):
    """{day: {name: trades}} with the book's trades at ask-in / bid-out (and a charge taken off the exit)."""
    name = book + ("_ab" if not charge_pct else "_abc")
    out = {}
    for day in DAYS:
        trs = []
        for t in (B[day].get(book) or {}).get("trades") or []:
            a, b = t.get("entry_ask"), t.get("exit_bid")
            if not a or not b or a <= 0 or b <= 0:
                a, b = t["entry"], t["exit"]             # no quote recorded: keep the engine's prices
            x = copy.copy(t)
            x["entry"] = float(a); x["exit"] = float(b) - charge_pct / 100.0 * float(a)
            x["ret_pct"] = 100.0 * (x["exit"] / x["entry"] - 1.0)
            trs.append(x)
        out[day] = {name: trs}
    return name, out


def show(label, res, book):
    r = C.row(res, book=book)
    by = r.pop("by_day")
    ratio = {d: 100.0 * ((1 + res[d]["ret_day_pct"] / 100.0) / (1 + base[d]["ret_day_pct"] / 100.0) - 1.0) for d in DAYS}
    up = sum(v > 1e-9 for v in ratio.values()); dn = sum(v < -1e-9 for v in ratio.values())
    rs = sum(ratio.values())
    early = sum(by[d] for d in DAYS[:7]); late = sum(by[d] for d in DAYS[7:])
    print(f"\n{label}\n  account sum {r['sum']:+.1f} (baseline +935.5): diff {r['diff']:+.1f}, without its best day {r['diff_wo_best']:+.1f}, "
          f"better {r['better']} / worse {r['worse']}, sign-flip p {r['p']:.3f}; book trades taken {r['book_trades']} on {r['book_days']} days "
          f"({r['book_wins']} winners); account trades {r['trades']}, worst day {r['worst_day']:+.1f}")
    print("  diff by day:  " + "  ".join(f"{d[5:]} {by[d]:+.0f}" for d in DAYS))
    print(f"  as a RATIO of the day's capital: sum {rs:+.1f} %, up {up} / down {dn}, best {max(ratio.values()):+.1f}, worst {min(ratio.values()):+.1f}, "
          f"without the best {rs - max(ratio.values()):+.1f}")
    print("  ratio by day: " + "  ".join(f"{d[5:]} {ratio[d]:+.1f}" for d in DAYS))
    print(f"  first seven sessions diff {early:+.1f}, last six {late:+.1f}; ratio first seven {sum(ratio[d] for d in DAYS[:7]):+.1f}, "
          f"last six {sum(ratio[d] for d in DAYS[7:]):+.1f}")
    return r, ratio


rm = lambda w, t: bool(C.f(w, "range_on")) is True       # noqa: E731
print("=" * 30, "A: n02_ctl_mr while range mode is on", "=" * 30)
show("A at the engine's fills (LTP)", C.acct("n02_ctl_mr", rm), "n02_ctl_mr")
n1, x1 = repriced("n02_ctl_mr")
show("A re-priced at ask-in / bid-out", lab.account(members=C.LIVE + [n1], admit=C.admit_for({n1: rm}), extra=x1), n1)
n2, x2 = repriced("n02_ctl_mr", 0.25)
show("A at ask-in / bid-out minus 0.25 % charges a trade", lab.account(members=C.LIVE + [n2], admit=C.admit_for({n2: rm}), extra=x2), n2)

print("\n" + "=" * 30, "A: neighbours of 'range mode on' (engine fills)", "=" * 30)
NB = {
    "range mode on AND 30+ pts from both day extremes": lambda w, t: bool(C.f(w, "range_on")) and C.f(w, "dist_hi") >= 30 and C.f(w, "dist_lo") >= 30,
    "30+ pts from both day extremes (no range flag)": lambda w, t: C.f(w, "dist_hi") >= 30 and C.f(w, "dist_lo") >= 30,
    "position in the day's range 0.2 to 0.8": lambda w, t: 0.2 <= C.f(w, "pos_in_range") <= 0.8,
    "61.8 % of the day's leg given back (give >= 0.618)": lambda w, t: C.f(w, "give") >= 0.618,
    "half of the day's leg given back (give >= 0.5)": lambda w, t: C.f(w, "give") >= 0.5,
    "range mode on, after 10:30": lambda w, t: bool(C.f(w, "range_on")) and C.f(w, "mins_open") >= 75,
}
rows = []
for lab_, cnd in NB.items():
    r = C.row(C.acct("n02_ctl_mr", cnd), book="n02_ctl_mr")
    r.pop("by_day")
    rows.append(dict({"neighbour": lab_}, **{k: r[k] for k in ("sum", "diff", "diff_wo_best", "better", "worse", "p", "book_trades", "book_days", "book_wins", "worst_day")}))
print(pd.DataFrame(rows).to_string(index=False))

print("\n" + "=" * 30, "A walk-forward: range-mode fades admitted on a day only if the cell's EARLIER days sum > 0", "=" * 30)
df = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a14_gen2\o_cells.pkl")
g = df[(df.book == "n02_ctl_mr") & df.c_rm_on.fillna(False).astype(bool)]
cell_day = g.groupby("day").ret_ab.agg(["sum", "size"]).reindex(DAYS).fillna(0.0)
prior = {}
for i, d in enumerate(DAYS):
    p = cell_day.iloc[:i]
    prior[d] = (float(p["sum"].sum()), int(p["size"].sum()))
print("  record of the cell on earlier days (ask-bid sum %, trades):", {d[5:]: (round(v[0], 1), v[1]) for d, v in prior.items()})
ok_days = {d for d, (s, n) in prior.items() if n >= 20 and s > 0}
print("  days on which the rule is switched on:", sorted(x[5:] for x in ok_days))


def wf(trig, m, t, taken, books):
    if m["book"] != "n02_ctl_mr":
        return None
    day = pd.Timestamp(trig, unit="s", tz="Asia/Kolkata").strftime("%Y-%m-%d")
    if day not in ok_days:
        return "no positive record on earlier days yet"
    w = t.get("weather_trig") or {}
    return None if w.get("range_on") is True else "range mode is off"


show("A walk-forward (needs 20+ earlier range-mode trades with a positive ask-bid sum)", lab.account(members=C.LIVE + ["n02_ctl_mr"], admit=wf), "n02_ctl_mr")

print("\n" + "=" * 30, "B: p02_top1, no scenario", "=" * 30)
show("B at the engine's fills (LTP)", C.acct("p02_top1"), "p02_top1")
n3, x3 = repriced("p02_top1")
show("B re-priced at ask-in / bid-out", lab.account(members=C.LIVE + [n3], extra=x3), n3)
n4, x4 = repriced("p02_top1", 0.25)
show("B at ask-in / bid-out minus 0.25 % charges a trade", lab.account(members=C.LIVE + [n4], extra=x4), n4)
print("\n" + "=" * 30, "A and B together (engine fills)", "=" * 30)
show("A + B", lab.account(members=C.LIVE + ["p02_top1", "n02_ctl_mr"], admit=C.admit_for({"n02_ctl_mr": rm})), "n02_ctl_mr")
