"""Live-only ledger, 23 Dec 2026.  Read-only: reads data/paper/conductor*.jsonl, trial_*.jsonl and
data/learning/days.jsonl; writes only inside research/live23dec/.  No apex imports, no pickles.
Run:  py -3.13 -I research/live23dec/ledger.py
"""
import collections
import csv
import ctypes
import glob
import json
import os
import re
import statistics
import time

try:  # below-normal priority: the live engine is running
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAPER = os.path.join(ROOT, "data", "paper")
DAYS = os.path.join(ROOT, "data", "learning", "days.jsonl")
EXCLUDE = {("conductor", "2026-11-06")}      # test-rig artefact: books "A"/"B", written 8 Nov
TRUE_FILL_FROM = "2026-12-23"
START = 100000.0
OUT = []


def w(s=""):
    OUT.append(s)


def table(head, rows):
    w("| " + " | ".join(head) + " |")
    w("|" + "|".join("---" for _ in head) + "|")
    for r in rows:
        w("| " + " | ".join(str(x) for x in r) + " |")
    w()


def f1(x):
    return "" if x is None else f"{x:+.1f}"


def f2(x):
    return "" if x is None else f"{x:+.2f}"


def secs(hms):
    try:
        h, m, s = hms.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    except Exception:
        return None


def side_of(key):
    return (key or "").rsplit("|", 1)[-1]


def era(day):
    if day < "2026-12-16":
        return "old conductor"
    if day < "2026-12-21":
        return "summit"
    if day < "2026-12-23":
        return "plan/pressure"
    return "true fills"


# ---------------------------------------------------------------- journals
def read_journal(path):
    """-> (trades, blocks, occupied, notes)"""
    trades, blocks, occ, pend = [], [], [], {}
    bad = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                bad += 1
                continue
            e = d.get("event")
            if e == "entry":
                pend[d.get("key")] = d
            elif e == "exit":
                en = pend.pop(d.get("key"), None)
                net = d.get("net_rs")
                trades.append({
                    "book": d.get("book"), "key": d.get("key"), "side": side_of(d.get("key")),
                    "time_in": en.get("time") if en else None, "time_out": d.get("time"),
                    "hold_s": (d["t"] - en["t"]) if en else None,
                    "ret": float(d.get("ret_pct") or 0.0), "pnl_rs": d.get("pnl_rs"), "net_rs": net,
                    "fees": d.get("fees_rs"), "cap": d.get("capital"),
                    "cap0": (d["capital"] - (net if net is not None else d["pnl_rs"])),
                    "reason": d.get("reason") or "", "why": (en or {}).get("why"),
                    "entry": (en or {}).get("entry"), "exit": d.get("exit")})
            elif e == "rule_block":
                blocks.append({"book": d.get("book"), "key": d.get("key"), "time": d.get("time"),
                               "t": d.get("t"), "why": d.get("why") or ""})
            elif e in ("occupied", "lost_priority"):
                occ.append({"book": d.get("book"), "key": d.get("key"), "time": d.get("time"),
                            "t": d.get("t"), "kind": e, "by": d.get("by") or d.get("to")})
    return trades, blocks, occ, {"bad": bad, "open": len(pend)}


def day_stats(trs):
    n = len(trs)
    won = sum(1 for t in trs if t["ret"] > 0)
    lost = sum(1 for t in trs if t["ret"] < 0)
    s = sum(t["ret"] for t in trs)
    if trs:
        c0 = trs[0]["cap0"]
        pct = (trs[-1]["cap"] / c0 - 1.0) * 100.0 if c0 else 0.0
    else:
        pct = 0.0
    return n, won, lost, s, pct


accounts = collections.defaultdict(dict)   # name -> day -> dict
stale_files = []
for path in sorted(glob.glob(os.path.join(PAPER, "*.jsonl"))):
    base = os.path.basename(path)
    m = re.match(r"^(conductor(?:_[a-z0-9]+)?|trial_[a-z_]+)_(\d{4}-\d\d-\d\d)\.jsonl$", base)
    if not m:
        continue
    name, day = m.group(1), m.group(2)
    if (name, day) in EXCLUDE:
        continue
    mt = time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(path)))
    if mt != day:
        stale_files.append((base, mt))
    trs, blocks, occ, notes = read_journal(path)
    accounts[name][day] = {"trades": trs, "blocks": blocks, "occ": occ, "notes": notes, "mtime": mt}

LIVE = accounts["conductor"]
live_days = sorted(LIVE)

# ---------------------------------------------------------------- per-book live records
books = collections.defaultdict(dict)      # book -> day -> list of trades
book_flags = collections.Counter()
with open(DAYS, encoding="utf-8") as f:
    for line in f:
        try:
            d = json.loads(line)
        except Exception:
            continue
        trs = []
        for t in d["trades"]:
            if t.get("ret_pct") is None:
                continue
            trs.append({"ret": float(t["ret_pct"]), "net": t.get("net_pct"), "key": t.get("key"),
                        "time_in": t.get("time_in"), "time_out": t.get("time_out"),
                        "reason": t.get("reason") or "", "defect": bool(t.get("quote_defect")),
                        "gap": bool(t.get("gap")), "stale": bool(t.get("stale_exit"))})
        books[d["book"]][d["day"]] = trs
        if d.get("backfilled"):
            book_flags["backfilled rows"] += 1
        if d.get("unclosed"):
            book_flags["unclosed rows"] += 1
book_days_all = sorted({dy for b in books.values() for dy in b})


def prod_pct(rets):
    c = 1.0
    for r in rets:
        c *= (1.0 + r / 100.0)
    return (c - 1.0) * 100.0


# ================================================================ REPORT
w("# Live-only ledger — what actually happened live (built 23 Dec 2026)")
w()
fpath = os.path.join(HERE, "findings.md")
if os.path.exists(fpath):
    w(open(fpath, encoding="utf-8").read())
    w()

w("## 0. What this is built from, and the basis of every number")
w()
w("- Source 1: `data/paper/conductor_YYYY-MM-DD.jsonl` — the live account's own event log, written by the "
  "live engine during the session. Shadow accounts: `conductor_<name>_*.jsonl`, `trial_*`.")
w("- Source 2: `data/learning/days.jsonl` — every book's closed trades, appended by the live engine at "
  "the end of each session (one row per book per day). This is where the ~160 books' live records are.")
w("- No tape, replay or fastlab result is used anywhere in this report.")
w(f"- Live account days used: {len(live_days)} ({live_days[0]} to {live_days[-1]}). "
  "`conductor_2026-11-06.jsonl` is left out: it is a test artefact (books named A and B, round prices, "
  "file written on 8 Nov), not a live session.")
w("- **Basis.** Every day before 23 Dec is at RULE prices with no charges (the price the rule saw, "
  "not what the order book would have paid). 23 Dec is at order-book fills after charges and is "
  "**not comparable**; it is shown but kept out of every total. 23 Dec was still in progress when this ran.")
w("- `ret %` = the trade's premium return. `day %` = the account's own capital at the last exit of the day "
  "against the 1 lakh it starts each day with (all-in, compounding inside the day; whole lots, so it is a "
  "little less than compounding the ret % figures). `cumulative` = the day results compounded one after another.")
w("- `net %` (books table) = the engine's own record of the same trade bought at the ask and sold at the bid "
  "(no charges), kept since 15 Nov. It is the nearest thing to a true-fill figure for the past days.")
w("- Account eras: old conductor to 15 Dec; conductor_summit 16-18 Dec; entry/plan/pressure from 21 Dec; true fills from 23 Dec.")
if stale_files:
    w(f"- {len(stale_files)} journal file(s) were last written on a different date from their day "
      "(could be a later rewrite, not a live write): " + ", ".join(f"{a} (written {b})" for a, b in stale_files[:12])
      + (" …" if len(stale_files) > 12 else ""))
else:
    w("- Every journal file used was last written on its own day (none rewritten later).")
if book_flags:
    w("- days.jsonl flags: " + ", ".join(f"{k}: {v}" for k, v in book_flags.items())
      + ". 'Backfilled' rows (26 Oct-2 Nov and 9 Nov) were copied by the engine from that day's saved live book file "
        "because the session stopped before the close; they are live trades, but trades after the last save may be missing "
        "(9 Nov was saved at 14:43).")
# cross-check journal vs days.jsonl 'conductor' rows
mism = []
for dy in live_days:
    a = round(sum(t["ret"] for t in LIVE[dy]["trades"]), 2)
    if dy in books.get("conductor", {}):
        b = round(sum(t["ret"] for t in books["conductor"][dy]), 2)
        if abs(a - b) > 0.05:
            mism.append(f"{dy}: journal {a:+.2f} vs days.jsonl {b:+.2f}")
w("- Cross-check, account journal against the account's row in days.jsonl (sum of ret % per day): "
  + ("all days agree." if not mism else "DIFFER on " + "; ".join(mism)))
w()

# ---------------------------------------------------------------- 1
w("## 1. The live account, day by day")
w()
rows, cum, tot = [], 1.0, collections.Counter()
day_pcts, era_acc = {}, collections.defaultdict(list)
all_live_trades = []
for dy in live_days:
    trs = LIVE[dy]["trades"]
    n, won, lost, s, pct = day_stats(trs)
    partial = dy >= TRUE_FILL_FROM
    netp = None
    if dy in books.get("conductor", {}):
        nn = [t["net"] for t in books["conductor"][dy] if t["net"] is not None]
        netp = sum(nn) if nn and len(nn) == len(books["conductor"][dy]) else None
    if not partial:
        cum *= (1 + pct / 100.0)
        day_pcts[dy] = pct
        era_acc[era(dy)].append((n, won, lost, s, pct))
        tot.update(n=n, won=won, lost=lost)
        tot["s"] += s
        for i, t in enumerate(trs):
            t2 = dict(t, day=dy, idx=i, prev=(trs[i - 1] if i else None))
            all_live_trades.append(t2)
    rows.append([dy, era(dy), n, won, lost, f2(s), f2(pct), f"{START * (1 + pct / 100):,.0f}",
                 "" if partial else f"{START * cum:,.0f}", f2(netp),
                 "RULE" if not partial else "TRUE FILL, partial day, not in totals"])
losing = [d for d, p in day_pcts.items() if p < 0]
winning = [d for d, p in day_pcts.items() if p > 0]
flat = [d for d, p in day_pcts.items() if p == 0]
w(f"**Losing days: {len(losing)} of {len(day_pcts)}** (winning {len(winning)}, flat {len(flat)}). "
  f"Trades {tot['n']}: won {tot['won']}, lost {tot['lost']} "
  f"({100.0 * tot['won'] / max(1, tot['n']):.0f} % won). Sum of ret % {tot['s']:+.1f}. "
  f"1 lakh compounded day after day (rule prices, no charges) = {START * cum:,.0f}. "
  f"Average day {statistics.mean(day_pcts.values()):+.2f} %, median day {statistics.median(day_pcts.values()):+.2f} %.")
w()
table(["day", "era", "trades", "won", "lost", "sum ret %", "day %", "1 lakh ends the day at", "cumulative",
       "sum at ask/bid %", "basis"], rows)
_b = [(sum(t["ret"] for t in books["conductor"][d]), sum(t["net"] for t in books["conductor"][d]), len(books["conductor"][d]))
      for d in day_pcts if d in books.get("conductor", {}) and books["conductor"][d]
      and all(t["net"] is not None for t in books["conductor"][d])]
if _b:
    w(f"Cost of crossing the spread, from the engine's own at-ask/at-bid record: on the {len(_b)} days that have it "
      f"({sum(x[2] for x in _b)} trades) the rule-price sum is {sum(x[0] for x in _b):+.1f} % and the at-ask/at-bid sum is "
      f"{sum(x[1] for x in _b):+.1f} %, a gap of {(sum(x[0] for x in _b) - sum(x[1] for x in _b)) / sum(x[2] for x in _b):.2f} % a trade, before charges.")
    w()
w("By era (rule prices):")
w()
rows = []
for e, v in era_acc.items():
    c = 1.0
    for x in v:
        c *= 1 + x[4] / 100
    rows.append([e, len(v), sum(1 for x in v if x[4] < 0), sum(x[0] for x in v), sum(x[1] for x in v),
                 sum(x[2] for x in v), f1(sum(x[3] for x in v)), f2(statistics.mean(x[4] for x in v)),
                 f"{START * c:,.0f}"])
table(["era", "days", "losing days", "trades", "won", "lost", "sum ret %", "average day %", "1 lakh compounded"], rows)
big = sorted(day_pcts.items(), key=lambda kv: -kv[1])[:3]
cx = 1.0
for d, p in day_pcts.items():
    if d not in dict(big):
        cx *= 1 + p / 100
w(f"The three best days ({', '.join(f'{d} {p:+.0f} %' for d, p in big)}) carry the cumulative figure: "
  f"without them 1 lakh ends at {START * cx:,.0f}.")
w()

# ---------------------------------------------------------------- 2
w("## 2. Every parallel (shadow) account — same journals, same basis")
w()
w("`mean day %` is the plain average of day results (not compounded). `on shared days` compares each account "
  "with the live account on the days both have. 23 Dec is left out. Fewer than 10 days = THIN.")
w()
rows = []
for name, dd in accounts.items():
    ds = sorted(d for d in dd if d < TRUE_FILL_FROM)
    if not ds:
        continue
    st = {d: day_stats(dd[d]["trades"]) for d in ds}
    pcts = [st[d][4] for d in ds]
    c = 1.0
    for p in pcts:
        c *= 1 + p / 100
    shared = [d for d in ds if d in day_pcts]
    a_m = statistics.mean(st[d][4] for d in shared) if shared else None
    l_m = statistics.mean(day_pcts[d] for d in shared) if shared else None
    beat = sum(1 for d in shared if st[d][4] > day_pcts[d] + 1e-9)
    worse = sum(1 for d in shared if st[d][4] < day_pcts[d] - 1e-9)
    rows.append((name, len(ds), ds[0][5:], sum(1 for p in pcts if p < 0), sum(st[d][0] for d in ds),
                 sum(st[d][1] for d in ds), sum(st[d][2] for d in ds), sum(st[d][3] for d in ds),
                 statistics.mean(pcts), statistics.median(pcts), START * c, len(shared), a_m, l_m, beat, worse,
                 sum(1 for d in shared if st[d][4] < 0), sum(1 for d in shared if day_pcts[d] < 0)))
rows.sort(key=lambda r: -((r[12] - r[13]) if r[12] is not None else -999))
table(["account", "days", "from", "losing days", "trades", "won", "lost", "sum ret %", "mean day %", "median day %",
       "1 lakh compounded", "shared days", "losing days there: it / live", "its mean day % there", "live's mean day % there", "edge per day",
       "days better / worse than live", "note"],
      [[r[0] + (" (LIVE)" if r[0] == "conductor" else ""), r[1], r[2], r[3], r[4], r[5], r[6], f1(r[7]), f2(r[8]),
        f2(r[9]), f"{r[10]:,.0f}", r[11], f"{r[16]} / {r[17]}", f2(r[12]), f2(r[13]),
        f2(r[12] - r[13]) if r[12] is not None else "", f"{r[14]} / {r[15]}",
        "THIN" if r[1] < 10 else ""] for r in rows])

# ---------------------------------------------------------------- 3
w("## 3. Inside the live account: which source book earned and which bled")
w()
w("One row per `book` named on the account's exits (rule prices, 23 Dec left out).")
w()


def grp(trs, keyf):
    g = collections.defaultdict(list)
    for t in trs:
        g[keyf(t)].append(t)
    return g


def stat_row(label, ts):
    r = [t["ret"] for t in ts]
    n = len(r)
    won = sum(1 for x in r if x > 0)
    ds = collections.defaultdict(float)
    for t in ts:
        ds[t["day"]] += t["ret"]
    ud = f"{sum(1 for v in ds.values() if v > 0)} / {sum(1 for v in ds.values() if v < 0)}"
    return [label, n, won, sum(1 for x in r if x < 0), f"{100.0 * won / n:.0f} %" if n else "", f1(sum(r)),
            f2(sum(r) / n) if n else "", f1(min(r)) if r else "", f1(max(r)) if r else "",
            len(ds), ud, "under 20 trades" if n < 20 else ("under 10 days" if len(ds) < 10 else "")]


HEAD = ["", "trades", "won", "lost", "won %", "sum ret %", "average %", "worst", "best", "days", "days up / down", "note"]
g = grp(all_live_trades, lambda t: t["book"])
table(["book"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items(), key=lambda kv: sum(t["ret"] for t in kv[1]))])
w("The same, by era and book:")
w()
g = grp(all_live_trades, lambda t: (era(t["day"]), t["book"]))
table(["era / book"] + HEAD[1:], [stat_row(f"{k[0]} / {k[1]}", v) for k, v in sorted(g.items())])

# ---------------------------------------------------------------- 4
w("## 4. Every book's own live record (days.jsonl)")
w()
w(f"days.jsonl holds {len(books)} names over {len(book_days_all)} sessions ({book_days_all[0]} to {book_days_all[-1]}); "
  "23 Dec is not in it yet (written at the close). Rule prices, no charges. `day` for a book = its trades that day "
  "compounded (all-in). `sum net %` is the at-ask/at-bid record where the engine kept it (from 15 Nov) with the count of trades it covers. "
  "Books came on line at different dates, so `days` differs; compare like with like using the second table.")
w()


def book_row(name, dd, days=None):
    ds = [d for d in sorted(dd) if (days is None or d in days)]
    trs = [t for d in ds for t in dd[d]]
    if not ds:
        return None
    r = [t["ret"] for t in trs]
    dayp = {d: prod_pct([t["ret"] for t in dd[d]]) for d in ds}
    nets = [t["net"] for t in trs if t["net"] is not None]
    won = sum(1 for x in r if x > 0)
    return {"name": name, "days": len(ds), "tdays": sum(1 for d in ds if dd[d]), "n": len(r), "won": won,
            "lost": sum(1 for x in r if x < 0), "sum": sum(r), "avg": (sum(r) / len(r)) if r else 0.0,
            "worst": min(r) if r else 0.0, "lose_days": sum(1 for p in dayp.values() if p < 0),
            "win_days": sum(1 for p in dayp.values() if p > 0),
            "mean_day": statistics.mean(dayp.values()), "worst_day": min(dayp.values()),
            "net": sum(nets) if nets else None, "netn": len(nets), "defects": sum(1 for t in trs if t["defect"])}


def book_table(rs):
    table(["book", "sessions on file", "sessions traded", "losing days", "winning days", "trades", "won", "lost", "won %",
           "sum ret %", "average %", "worst trade", "mean day %", "worst day %", "sum net % (trades)", "quote-defect trades"],
          [[r["name"], r["days"], r["tdays"], r["lose_days"], r["win_days"], r["n"], r["won"], r["lost"],
            f"{100.0 * r['won'] / r['n']:.0f} %" if r["n"] else "", f1(r["sum"]), f2(r["avg"]), f1(r["worst"]),
            f2(r["mean_day"]), f1(r["worst_day"]),
            (f1(r["net"]) + f" ({r['netn']})") if r["net"] is not None else "", r["defects"] or ""] for r in rs])


is_acct = lambda n: n.startswith("conductor") or n.startswith("trial_")
allb = [book_row(n, dd) for n, dd in books.items() if not is_acct(n)]
allb = [r for r in allb if r and r["n"] > 0]
allb.sort(key=lambda r: -r["sum"])
w(f"### 4a. All sessions on file — ranked by sum of ret % ({len(allb)} books with at least one trade)")
w()
book_table(allb)
win = set(d for d in day_pcts)
winb = [book_row(n, dd, win) for n, dd in books.items() if not is_acct(n)]
winb = [r for r in winb if r and r["n"] > 0]
w(f"### 4b. Only the {len(win)} sessions the live account traded ({min(win)} to {max(win)}) — ranked by fewest losing days, books on file for at least 20 of them")
w()
full = [r for r in winb if r["days"] >= 20]
full.sort(key=lambda r: (r["lose_days"] / r["days"], -r["sum"]))
book_table(full)
w("### 4c. c20_9y and ts_c20_9y alone beside the live account, same days")
w()
rows = []
agg = collections.defaultdict(lambda: [0, 0.0, 1.0, 0, []])
for dy in sorted(day_pcts):
    row = [dy]
    n, won, lost, s, pct = day_stats(LIVE[dy]["trades"])
    row += [n, f2(s), f2(pct)]
    a = agg["account"]; a[0] += n; a[1] += s; a[2] *= 1 + pct / 100; a[3] += pct < 0; a[4].append(pct)
    for b in ("c20_9y", "ts_c20_9y", "noise_brk", "spot_orb45"):
        if dy in books.get(b, {}):
            r = [t["ret"] for t in books[b][dy]]
            p = prod_pct(r)
            row += [len(r), f2(sum(r)), f2(p)]
            a = agg[b]; a[0] += len(r); a[1] += sum(r); a[2] *= 1 + p / 100; a[3] += p < 0; a[4].append(p)
        else:
            row += ["-", "", ""]
    rows.append(row)
hd = ["day", "account trades", "sum ret %", "day %"]
for b in ("c20_9y", "ts_c20_9y", "noise_brk", "spot_orb45"):
    hd += [b + " trades", "sum ret %", "day %"]
table(hd, rows)
table(["", "days on file", "losing days", "trades", "sum ret %", "mean day %", "1 lakh compounded (rule prices)"],
      [[k, len(v[4]), v[3], v[0], f1(v[1]), f2(statistics.mean(v[4])), f"{START * v[2]:,.0f}"] for k, v in agg.items()])
w("(A book's `day %` compounds its ret % figures; the account's uses its own capital in whole lots. "
  "noise_brk and spot_orb45 are shown because the account draws on them too.)")
w()

w("### 4d. The account's choosing: each pool book's own trades, split by whether the live account took them")
w()
w("A book trade counts as taken when the account entered the same contract from that book within 90 s. "
  "Only days on which the account took at least one trade from that book are counted (so the book was in the pool that day). Rule prices.")
w()
acc_by = collections.defaultdict(list)
for t in all_live_trades:
    acc_by[(t["book"], t["day"])].append(t)
rows = []
for b in sorted({t["book"] for t in all_live_trades}):
    tk, nt, nd = [], [], 0
    for (bb, dy), al in acc_by.items():
        if bb != b or dy not in books.get(b, {}):
            continue
        nd += 1
        for t in books[b][dy]:
            ti = secs(t["time_in"])
            hit = any(a["key"] == t["key"] and a["time_in"] and ti is not None and abs(secs(a["time_in"]) - ti) <= 90 for a in al)
            (tk if hit else nt).append(t["ret"])
    if tk or nt:
        rows.append([b, nd, len(tk), sum(1 for x in tk if x > 0), f1(sum(tk)), f2(sum(tk) / len(tk)) if tk else "",
                     len(nt), sum(1 for x in nt if x > 0), f1(sum(nt)), f2(sum(nt) / len(nt)) if nt else ""])
table(["book", "days", "its trades the account took", "won", "sum ret %", "average %", "its trades the account did NOT take",
       "won", "sum ret %", "average %"], rows)

w("### 4e. Expiry day against other days")
w()


def dte(key, day):
    try:
        from datetime import date
        e = key.split("|")[2]
        return (date.fromisoformat(e) - date.fromisoformat(day)).days
    except Exception:
        return None


def dte_b(key, day):
    x = dte(key, day)
    return "?" if x is None else "0. expiry day" if x == 0 else "1. one day before" if x == 1 else "2. 2-4 days before" if x <= 4 else "3. 5 or more days before"


g = grp(all_live_trades, lambda t: dte_b(t["key"], t["day"]))
w("Live account trades by days to the contract's expiry:")
w()
table(["contract"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])
exp_days = {d for d in day_pcts if any(dte(t["key"], d) == 0 for t in LIVE[d]["trades"])}
rows = []
for lab, ds in (("expiry days", sorted(exp_days)), ("other days", sorted(set(day_pcts) - exp_days))):
    c = 1.0
    for d in ds:
        c *= 1 + day_pcts[d] / 100
    rows.append([lab, len(ds), sum(1 for d in ds if day_pcts[d] < 0), f2(statistics.mean(day_pcts[d] for d in ds)),
                 f2(statistics.median(day_pcts[d] for d in ds)), f"{START * c:,.0f}", ", ".join(f"{d[5:]} {day_pcts[d]:+.0f}" for d in ds)])
table(["live account", "days", "losing days", "mean day %", "median day %", "1 lakh compounded over those days alone", "each day %"], rows)
w("The same split for single books' own records (every session on file):")
w()
rows = []
for b in ("c20_9y", "ts_c20_9y", "c20_9s", "apex_edge", "spot_orb45", "noise_brk", "spot_pb45", "t28_fill", "edge_bracket_only", "adv_expand"):
    bt_ = [dict(t, day=d) for d, tl in books.get(b, {}).items() for t in tl]
    g = grp(bt_, lambda t: "expiry day" if dte(t["key"], t["day"]) == 0 else "other days")
    for k in ("expiry day", "other days"):
        if g.get(k):
            rows.append(stat_row(f"{b} / {k}", g[k]))
table(["book / day"] + HEAD[1:], rows)

# ---------------------------------------------------------------- 5
w("## 5. Refusals — did each rule save or cost money live?")
w()
w("Each `rule_block` in the live account's journal is one signal turned away (repeats of the same book, contract and "
  "rule within 2 minutes are counted once). Where the source book took that signal in its OWN shadow book "
  "(same contract, entry within 90 s of the refusal), the book's own result says what the refusal avoided or gave up. "
  "A refusal 'saved' when the refused trades lost on balance. Rule prices. This cannot show what the account "
  "would have missed while holding the refused trade.")
w()


def norm_why(s):
    s = re.sub(r"\((CE|PE);", "(side;", s)
    s = re.sub(r"\b(CE|PE)\b", "side", s)
    s = re.sub(r"-?\d+(\.\d+)?", "N", s)
    s = re.sub(r"\(.*", "", s) if s.startswith("regime: same side") else s
    return s.strip()[:105]


def match_book(book, day, key, tsec, lo=-20, hi=90):
    best = None
    for t in books.get(book, {}).get(day, []):
        if t["key"] != key:
            continue
        ti = secs(t["time_in"])
        if ti is None or tsec is None:
            continue
        if lo <= ti - tsec <= hi and (best is None or abs(ti - tsec) < abs(secs(best["time_in"]) - tsec)):
            best = t
    return best


ref = collections.defaultdict(lambda: {"n": 0, "m": [], "days": set()})
ref_book = collections.defaultdict(lambda: {"n": 0, "m": []})
ref_rows = []
for dy in sorted(day_pcts):
    seen = {}
    for b in LIVE[dy]["blocks"]:
        cat = norm_why(b["why"])
        k = (b["book"], b["key"], cat)
        ts = secs(b["time"])
        if k in seen and ts is not None and ts - seen[k] < 120:
            seen[k] = ts
            continue
        seen[k] = ts
        r = ref[cat]
        r["n"] += 1
        r["days"].add(dy)
        mt = match_book(b["book"], dy, b["key"], ts)
        ref_book[b["book"]]["n"] += 1
        if mt:
            r["m"].append(mt["ret"])
            ref_book[b["book"]]["m"].append(mt["ret"])
        ref_rows.append([dy, b["time"], b["book"], b["key"], b["why"], "" if not mt else f"{mt['ret']:+.2f}",
                         "" if not mt else mt["time_in"], "" if not mt else mt["reason"]])
rows = []
for cat, r in ref.items():
    m = r["m"]
    verdict = ""
    if m:
        verdict = ("saved" if sum(m) < 0 else "cost") + (" (under 10 matched)" if len(m) < 10 else "")
    rows.append((cat, r["n"], len(r["days"]), len(m), sum(1 for x in m if x > 0), sum(1 for x in m if x < 0),
                 sum(m) if m else None, (sum(m) / len(m)) if m else None, verdict, min(r["days"])[5:] + " to " + max(r["days"])[5:]))
rows.sort(key=lambda r: (r[6] if r[6] is not None else 0))
table(["rule (numbers replaced by N)", "signals refused", "days", "book took it itself", "of those won", "lost",
       "sum ret % of refused trades", "average %", "live verdict", "seen"],
      [[r[0], r[1], r[2], r[3], r[4], r[5], f1(r[6]), f2(r[7]), r[8], r[9]] for r in rows])
w("By the book whose signal was refused:")
w()
table(["book", "signals refused", "matched", "won", "lost", "sum ret % of refused trades", "average %"],
      [[k, v["n"], len(v["m"]), sum(1 for x in v["m"] if x > 0), sum(1 for x in v["m"] if x < 0), f1(sum(v["m"])),
        f2(sum(v["m"]) / len(v["m"])) if v["m"] else ""] for k, v in sorted(ref_book.items(), key=lambda kv: sum(kv[1]["m"]))])
allm = [x for r in ref.values() for x in r["m"]]
w(f"All refusals together: {sum(r['n'] for r in ref.values())} signals refused, {len(allm)} matched to the book's own trade: "
  f"{sum(1 for x in allm if x > 0)} won, {sum(1 for x in allm if x < 0)} lost, sum {sum(allm):+.1f} %, "
  f"average {(sum(allm) / len(allm)) if allm else 0:+.2f} % per refused trade. Refusals only exist from 23 Nov.")
w()
with open(os.path.join(HERE, "refusals.csv"), "w", newline="", encoding="utf-8") as f:
    cw = csv.writer(f)
    cw.writerow(["day", "time", "book", "key", "why", "book_ret_pct", "book_time_in", "book_exit_reason"])
    cw.writerows(ref_rows)
w("Every refusal with its matched trade is in `refusals.csv`.")
w()
# occupied / lost priority
w("### 5b. Signals the account passed up because it was already in a trade (`occupied`)")
w()
w("(`lost_priority` events are not counted: there the signal went to a higher-ranked book of the same account, so it was not passed up.)")
w()
occ = collections.defaultdict(lambda: [0, []])
for dy in sorted(day_pcts):
    seen = {}
    for b in LIVE[dy]["occ"]:
        if b["kind"] != "occupied":
            continue
        ts = secs(b["time"])
        k = (b["book"], b["key"], b["kind"])
        if k in seen and ts is not None and ts - seen[k] < 120:
            seen[k] = ts
            continue
        seen[k] = ts
        o = occ[b["kind"]]
        o[0] += 1
        mt = match_book(b["book"], dy, b["key"], ts)
        if mt:
            o[1].append(mt["ret"])
table(["kind", "signals", "book took it itself", "won", "lost", "sum ret %", "average %"],
      [[k, v[0], len(v[1]), sum(1 for x in v[1] if x > 0), sum(1 for x in v[1] if x < 0), f1(sum(v[1])),
        f2(sum(v[1]) / len(v[1])) if v[1] else ""] for k, v in occ.items()])

# ---------------------------------------------------------------- 6
w("## 6. Exits, holding time, time of day, order of trades (live account, rule prices, 23 Dec left out)")
w()


def reason_cat(r):
    u = r.upper()
    if "SL" in u.split() or u.startswith("STOP"):
        return "stop"
    if "TRAIL" in u:
        return "trail"
    if "LOCK" in u or u.strip() == "COUNCIL BE":
        return "profit lock / break-even"
    if u.startswith("TARGET") or u.endswith(" TP"):
        return "target"
    if "TIME" in u:
        return "clock"
    if u.startswith("BOOK AT"):
        return "level (order book / day level)"
    if "STALL" in u or "GIVEBACK" in u or "CUSHION" in u:
        return "stall / giveback"
    return "other"


def reason_fine(r):
    r = re.sub(r"\(.*", "", r)
    r = re.sub(r"BOOK at .*", "BOOK at <level>", r)
    return r.strip()


T = all_live_trades
w("### 6a. By kind of exit")
w()
g = grp(T, lambda t: reason_cat(t["reason"]))
table(["exit kind"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items(), key=lambda kv: sum(t["ret"] for t in kv[1]))])
g = grp(T, lambda t: reason_fine(t["reason"]))
table(["exact exit reason"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items(), key=lambda kv: sum(t["ret"] for t in kv[1]))])

w("### 6b. Holding time")
w()
H = [t for t in T if t["hold_s"] is not None]
wn = [t["hold_s"] / 60 for t in H if t["ret"] > 0]
ls = [t["hold_s"] / 60 for t in H if t["ret"] < 0]
table(["", "trades", "median minutes held", "average minutes", "shortest", "longest"],
      [["winners", len(wn), f"{statistics.median(wn):.1f}", f"{statistics.mean(wn):.1f}", f"{min(wn):.1f}", f"{max(wn):.1f}"],
       ["losers", len(ls), f"{statistics.median(ls):.1f}", f"{statistics.mean(ls):.1f}", f"{min(ls):.1f}", f"{max(ls):.1f}"]])


def hold_b(t):
    m = t["hold_s"] / 60
    return ("1. under 2 min" if m < 2 else "2. 2-5 min" if m < 5 else "3. 5-10 min" if m < 10 else
            "4. 10-20 min" if m < 20 else "5. 20-40 min" if m < 40 else "6. over 40 min")


g = grp(H, hold_b)
table(["held for"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])

w("### 6c. Time of day (by entry time)")
w()


def tod(hms):
    s = secs(hms) if hms else None
    if s is None:
        return "?"
    return ("1. 09:15-09:45" if s < 9 * 3600 + 45 * 60 else "2. 09:45-11:00" if s < 11 * 3600 else
            "3. 11:00-13:00" if s < 13 * 3600 else "4. 13:00-15:00" if s < 15 * 3600 else "5. after 15:00")


g = grp(T, lambda t: tod(t["time_in"]))
table(["entered"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])
src = sorted({t["book"] for t in T})
w("The same buckets for those source books' OWN shadow records on every session on file "
  f"(bigger sample, but the books overlap heavily, so these are not independent trades): {', '.join(src)}")
w()
bt = [dict(t, day=d, book=b) for b in src for d, tl in books.get(b, {}).items() for t in tl]
g = grp(bt, lambda t: tod(t["time_in"]))
table(["entered"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])

w("One book at a time (own shadow record, every session on file), so nothing is counted twice:")
w()
rows = []
for b in ("c20_9y", "ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk", "spot_pb45", "t28_fill", "edge_bracket_only"):
    bt_ = [dict(t, day=d) for d, tl in books.get(b, {}).items() for t in tl]
    g = grp(bt_, lambda t: tod(t["time_in"]))
    for k in sorted(g):
        rows.append(stat_row(f"{b} / {k}", g[k]))
table(["book / entered"] + HEAD[1:], rows)
w("Live account, expiry days and other days apart:")
w()
g = grp(T, lambda t: ("expiry day" if dte(t["key"], t["day"]) == 0 else "other day") + " / " + tod(t["time_in"]))
table(["day / entered"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])

w("### 6d. First trade of the day against later trades")
w()
g = grp(T, lambda t: "1. first trade of the day" if t["idx"] == 0 else "2. second" if t["idx"] == 1 else
        "3. third" if t["idx"] == 2 else "4. fourth to sixth" if t["idx"] < 6 else "5. seventh onward")
table(["trade"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])

w("### 6e. The trade right after a loss against the trade right after a win (same day)")
w()


def after(t):
    p = t["prev"]
    if p is None:
        return "0. first of the day (nothing before it)"
    a = "loss" if p["ret"] < 0 else "win" if p["ret"] > 0 else "flat"
    s = "same side" if p["side"] == t["side"] else "other side"
    return f"after a {a}, {s}"


g = grp(T, lambda t: after(t).split(",")[0])
table(["trade"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])
g = grp(T, after)
table(["trade"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])


def gap_b(t):
    p = t["prev"]
    if p is None or p["ret"] >= 0:
        return None
    a, b = secs(t["time_in"]), secs(p["time_out"])
    if a is None or b is None:
        return None
    m = (a - b) / 60
    return "1. within 5 min of the loss" if m < 5 else "2. 5-15 min" if m < 15 else "3. 15-60 min" if m < 60 else "4. over an hour"


g = grp([t for t in T if gap_b(t)], gap_b)
w("After a loss, by how soon the next trade came:")
w()
table(["next trade came"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])

w("### 6f. Second loss in a row and beyond (what a 'stop for the day' would have skipped)")
w()
rows = []
for k in (1, 2, 3):
    skipped, dset = [], set()
    for dy in sorted(day_pcts):
        run = 0
        hit = False
        for t in [x for x in T if x["day"] == dy]:
            if hit:
                skipped.append(t)
                dset.add(dy)
                continue
            run = run + 1 if t["ret"] < 0 else 0
            if run >= k:
                hit = True
    r = [t["ret"] for t in skipped]
    rows.append([f"stop for the day after {k} loss(es) in a row", len(r), sum(1 for x in r if x > 0),
                 sum(1 for x in r if x < 0), f1(sum(r)), len(dset)])
table(["rule (hindsight count, not a test)", "trades it would have skipped", "of those won", "lost", "their sum ret %", "days touched"], rows)

w("### 6g. Expiry day against other days; side")
w()
g = grp(T, lambda t: "expiry-day contract" if (t["key"] or "").split("|")[2:3] == [t["day"]] else "not expiry day")
table([""] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])
g = grp(T, lambda t: t["side"])
table(["side"] + HEAD[1:], [stat_row(k, v) for k, v in sorted(g.items())])

w("### 6h. Size of wins and losses")
w()
wr = [t["ret"] for t in T if t["ret"] > 0]
lr = [t["ret"] for t in T if t["ret"] < 0]
table(["", "count", "average %", "median %", "sum %"],
      [["winning trades", len(wr), f2(statistics.mean(wr)), f2(statistics.median(wr)), f1(sum(wr))],
       ["losing trades", len(lr), f2(statistics.mean(lr)), f2(statistics.median(lr)), f1(sum(lr))]])
srt = sorted(wr, reverse=True)
w(f"The five largest wins sum to {sum(srt[:5]):+.1f} % of the {sum(wr) + sum(lr):+.1f} % total; "
  f"losses of -10 % or worse: {sum(1 for x in lr if x <= -10)} trades, sum {sum(x for x in lr if x <= -10):+.1f} %.")
w()

# trades csv
with open(os.path.join(HERE, "live_account_trades.csv"), "w", newline="", encoding="utf-8") as f:
    cw = csv.writer(f)
    cw.writerow(["day", "n", "book", "key", "time_in", "time_out", "hold_min", "entry", "exit", "ret_pct", "pnl_rs",
                 "capital_after", "reason", "why"])
    for t in T:
        cw.writerow([t["day"], t["idx"] + 1, t["book"], t["key"], t["time_in"], t["time_out"],
                     "" if t["hold_s"] is None else round(t["hold_s"] / 60, 2), t["entry"], t["exit"], t["ret"],
                     t["pnl_rs"], t["cap"], t["reason"], t["why"]])
w("Files beside this report: `ledger.py` (makes everything here), `live_account_trades.csv` (every live account trade), "
  "`refusals.csv`, `findings.md` (the hand-written part at the top).")

with open(os.path.join(HERE, "REPORT.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(OUT) + "\n")
print("ok", len(OUT), "lines;", len(T), "live trades;", len(day_pcts), "days")
