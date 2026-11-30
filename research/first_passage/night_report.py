"""28-29 Nov: the report of the overnight full-engine replay (night_replay.py), today's account rule on every tape.

    py -3.13 research/first_passage/night_report.py            every tape of the driver's list
    py -3.13 research/first_passage/night_report.py --partial  allow tapes that are not finished (marked, not counted)

Reads only. For each tape: data/replay/batch/today28_<day>/manifest.json must say "ok" and the run must report no
missed rows, counterfactual errors or recorder faults, else the tape is listed as NOT counted. The quarantined day
(data/learning/defects.json) is replayed but never counted. Every day starts from Rs 1,00,000 (checked, not assumed).

Writes research/first_passage/out/night_report.json, night_days.md, night_trades.md and prints the summary."""
import json
import os
import statistics
import sys

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT)
BATCH = os.path.join(ROOT, "data", "replay", "batch")
OUT = os.path.join(ROOT, "research", "first_passage", "out")
START = 100000.0
PREFIX = os.environ.get("NIGHT_PREFIX", "today28")
TAG = "" if PREFIX == "today28" else "_" + PREFIX
ACCOUNT, SOURCES = "conductor", ("apex_edge", "spot_orb45")
NAMES = {"apex_edge": "pullback", "spot_orb45": "ORB"}


def load(path):
    with open(path, "rb") as f:
        raw = f.read()
    return json.loads(raw)


def driver_days():
    with open(os.path.join(BATCH, f"{PREFIX}_driver.log"), encoding="utf-8") as f:
        starts = [ln for ln in f if "driver start:" in ln and "at a time:" in ln]
    # the last start is the run as it finished (a variant's log opens with a guard line, and may hold restarts)
    return sorted(starts[-1].split("at a time:")[1].split())


def quarantined():
    try:
        return {d["day"] for d in load(os.path.join(ROOT, "data", "learning", "defects.json"))}
    except (OSError, ValueError):
        return set()


def slim(t):
    return {"time_in": t.get("time_in"), "time_out": t.get("time_out"), "src": t.get("src"), "strike": t.get("strike"),
            "rr": t.get("rr"), "expiry": t.get("expiry"), "entry": t.get("entry"), "exit": t.get("exit"),
            "lots": t.get("lots"), "pnl_rs": t.get("pnl_rs"), "ret_pct": 100.0 * (t["exit"] / t["entry"] - 1.0),
            "capital_after": t.get("capital_after"), "reason": str(t.get("reason")),
            "card": ((t.get("conviction") or {}).get("reach") or {}).get("status")}


def read_tape(day):
    """One tape's record, or a dict with only `problem` set."""
    run = os.path.join(BATCH, f"{PREFIX}_{day}")
    try:
        man = load(os.path.join(run, "manifest.json"))
    except (OSError, ValueError):
        return {"problem": "no run folder or manifest"}
    if man.get("status") != "ok":
        return {"problem": f"manifest says '{man.get('status')}'"}
    tot = man.get("totals") or {}
    bad = {k: tot.get(k) for k in ("missed_rows", "cf_errors", "recorder_faults") if tot.get(k)}
    if bad:
        return {"problem": f"run reported {bad}"}
    try:
        j = load(os.path.join(run, "paper", f"{day}.json"))
    except (OSError, ValueError) as e:
        return {"problem": f"day file unreadable: {e}"}
    rec = {"code": man.get("source_hash"), "commit": (man.get("git") or {}).get("commit", "")[:7],
           "wall_min": round((man.get("wall_s") or 0) / 60), "books": {}}
    for name in (ACCOUNT,) + SOURCES:
        b = j.get(name)
        if not isinstance(b, dict):
            return {"problem": f"book {name} missing from the day file"}
        if b.get("pos"):
            return {"problem": f"{name} still holds a position at the end"}
        tr = [slim(t) for t in (b.get("trades") or []) if not t.get("adjustment")]
        cap = float(b.get("capital"))
        start = cap - sum(float(t["pnl_rs"]) for t in tr)
        if abs(start - START) > 1.0:
            return {"problem": f"{name} did not start from Rs 1,00,000 (works back to {start:,.2f})"}
        rec["books"][name] = {"capital": cap, "day_pct": 100.0 * (cap / START - 1.0), "trades": tr}
    blocks = []
    try:
        with open(os.path.join(run, "paper", f"{ACCOUNT}_{day}.jsonl"), encoding="utf-8") as f:
            for line in f:
                e = json.loads(line)
                if e.get("event") == "rule_block":
                    blocks.append({"time": e.get("time"), "book": e.get("book"), "why": e.get("why")})
    except (OSError, ValueError):
        return {"problem": "account log unreadable"}
    rec["blocks"] = blocks
    rec["expiry"] = any(t.get("expiry") == day for t in rec["books"][ACCOUNT]["trades"])
    return rec


def live_day(day):
    """The live account's own record of that day, if it traded as an account then."""
    try:
        b = load(os.path.join(ROOT, "data", "paper", f"{day}.json")).get(ACCOUNT)
    except (OSError, ValueError):
        return None
    if not isinstance(b, dict) or b.get("capital") is None:
        return None
    tr = [t for t in (b.get("trades") or []) if not t.get("adjustment") and t.get("exit") is not None]
    cap = float(b["capital"])
    start = cap - sum(float(t.get("pnl_rs") or 0) for t in tr)
    return {"capital": cap, "start": start, "day_pct": 100.0 * (cap / start - 1.0) if start else None, "n": len(tr),
            "entries": [(t.get("time_in"), t.get("src")) for t in tr]}


def stats(days, R, book=ACCOUNT):
    pct = [R[d]["books"][book]["day_pct"] for d in days]
    tr = [t for d in days for t in R[d]["books"][book]["trades"]]
    r = [t["ret_pct"] for t in tr]
    comp = 1.0
    for p in pct:
        comp *= 1.0 + p / 100.0
    if not days:
        return None
    return {"days": len(days), "up": sum(p > 0 for p in pct), "down": sum(p < 0 for p in pct), "flat": sum(p == 0 for p in pct),
            "sum_pct": sum(pct), "mean_pct": statistics.mean(pct), "median_pct": statistics.median(pct),
            "best": max(pct), "worst": min(pct), "compounded_pct": 100.0 * (comp - 1.0),
            "trades": len(tr), "won": sum(x > 0 for x in r), "lost": sum(x < 0 for x in r),
            "mean_trade": statistics.mean(r) if r else None, "median_trade": statistics.median(r) if r else None,
            "ge20": sum(x >= 19.5 for x in r), "p10_20": sum(10 <= x < 19.5 for x in r), "p0_10": sum(0 < x < 10 for x in r),
            "m8_0": sum(-8 < x <= 0 for x in r), "le8": sum(x <= -8 for x in r)}


def show(label, s):
    if not s:
        print(f"{label}: nothing")
        return
    print(f"{label}: {s['days']} days, {s['up']} up / {s['down']} down / {s['flat']} flat; day % sum {s['sum_pct']:+.1f}, "
          f"mean {s['mean_pct']:+.2f}, median {s['median_pct']:+.2f}, best {s['best']:+.1f}, worst {s['worst']:+.1f}; "
          f"if carried day to day {s['compounded_pct']:+.1f} %")
    if s["trades"]:
        print(f"    {s['trades']} trades, {s['won']} won, {s['lost']} lost; mean {s['mean_trade']:+.2f} %, median "
              f"{s['median_trade']:+.2f} %; >=+20: {s['ge20']}, +10..20: {s['p10_20']}, 0..10: {s['p0_10']}, "
              f"-8..0: {s['m8_0']}, <=-8: {s['le8']}")


def main():
    partial = "--partial" in sys.argv
    q = quarantined()
    days = driver_days()
    R, problems = {}, {}
    for d in days:
        rec = read_tape(d)
        if "problem" not in rec:
            # 30 Nov: a manifest can say "ok" for a run whose tape reader stopped mid-day (26 Nov, vetooff29: OSError
            # at 11:34 market time). A run counts only if its own output shows the engine reached the close.
            import glob, re
            end = ""
            for p in glob.glob(os.path.join(BATCH, f"{PREFIX}_{d}", "tape_*.out")):
                with open(p, encoding="utf-8", errors="replace") as f:
                    m = re.findall(r"mkt=(\d\d:\d\d:\d\d)", f.read())
                end = max(end, m[-1] if m else "")
            if end < "15:25:00":
                rec = {"problem": f"the run stopped at market time {end or 'unknown'}, before the close"}
        if "problem" in rec:
            problems[d] = rec["problem"]
        else:
            R[d] = rec
    print(f"tapes in the driver's list: {len(days)}; finished clean: {len(R)}; not usable: {len(problems)}")
    for d, p in sorted(problems.items()):
        print(f"    NOT counted {d}: {p}")
    if problems and not partial:
        print("Stopped: not every tape is finished. Use --partial for a progress look only.")
        return 1
    good = [d for d in sorted(R) if d not in q]
    print(f"quarantined, replayed but never counted: {sorted(d for d in R if d in q)}")
    codes = {}
    for d in sorted(R):
        codes.setdefault((R[d]["commit"], R[d]["code"]), []).append(d)
    for (c, h), ds in codes.items():
        print(f"code {c} / {h}: {len(ds)} tapes ({ds[0]} .. {ds[-1]})" if len(ds) > 4 else f"code {c} / {h}: {' '.join(ds)}")
    print()
    show("ACCOUNT, all counted days", stats(good, R))
    show("  before 9 Nov (no live account then)", stats([d for d in good if d < "2026-11-09"], R))
    show("  9 Nov on (live account's period)", stats([d for d in good if d >= "2026-11-09"], R))
    show("  expiry days", stats([d for d in good if R[d]["expiry"]], R))
    show("  other days", stats([d for d in good if not R[d]["expiry"]], R))
    for b in SOURCES:
        show(f"BOOK {NAMES[b]} on its own", stats(good, R, b))
    for b in SOURCES:
        r = [t["ret_pct"] for d in good for t in R[d]["books"][ACCOUNT]["trades"] if t["src"] == b]
        rs = sum(t["pnl_rs"] for d in good for t in R[d]["books"][ACCOUNT]["trades"] if t["src"] == b)
        if r:
            print(f"account's trades from {NAMES[b]}: {len(r)}, won {sum(x > 0 for x in r)}, lost {sum(x < 0 for x in r)}, "
                  f"mean {statistics.mean(r):+.2f} %, sum {sum(r):+.1f}, worst {min(r):+.1f}, best {max(r):+.1f}, Rs {rs:+,.0f}")
    nb = sum(len(R[d]["blocks"]) for d in good)
    print(f"entries the account's rule refused: {nb}")
    for d in good:
        for e in R[d]["blocks"]:
            print(f"    {d} {e['time']} {NAMES.get(e['book'], e['book'])}: {e['why']}")

    live = {d: live_day(d) for d in good}
    both = [d for d in good if live[d]]
    print()
    if both:
        rp = sum(R[d]["books"][ACCOUNT]["day_pct"] for d in both)
        lp = sum(live[d]["day_pct"] for d in both)
        def secs(x):
            h, m, s = (int(v) for v in str(x).split(":"))
            return 3600 * h + 60 * m + s

        def same_entries(d):
            a = [(t["time_in"], t["src"]) for t in R[d]["books"][ACCOUNT]["trades"]]
            b = live[d]["entries"]
            return len(a) == len(b) and all(x[1] == y[1] and abs(secs(x[0]) - secs(y[0])) <= 10 for x, y in zip(a, b))

        same = [d for d in both if same_entries(d)]
        print(f"days the live account also traded: {len(both)}; day % sum replay {rp:+.1f} against live {lp:+.1f}; "
              f"same entries (same book, within 10 seconds) on {len(same)} of {len(both)} days: {' '.join(same)} "
              f"(the live pool and rule changed over the period; the replay uses those of 27 Nov throughout)")
        for d in same:
            print(f"    {d}: same entries, replay {R[d]['books'][ACCOUNT]['day_pct']:+.1f} % against live "
                  f"{live[d]['day_pct']:+.1f} % - the gap is fills and exits alone")

    try:
        A = load(os.path.join(OUT, "all_days.json"))["out"]["A"]
    except (OSError, ValueError, KeyError):
        A = {}

    os.makedirs(OUT, exist_ok=True)
    L = ["| Day | Trades | Won | Lost | Refused | Day % | Account end Rs | Pullback book alone % | ORB book alone % | "
         "Doc 117 (recorded trades) % | Live account that day |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    T = ["| Day | In → out | Book | Option | Paid → sold | Result % | Lots | Rs | Account after | Exit |",
         "|---|---|---|---|---|---:|---:|---:|---:|---|"]
    for d in sorted(R):
        a = R[d]["books"][ACCOUNT]
        tr = a["trades"]
        lv = live.get(d) if d in live else None
        tag = " (expiry)" if R[d]["expiry"] else ""
        tag += " **not counted: bad quotes**" if d in q else ""
        L.append(f"| {d}{tag} | {len(tr)} | {sum(t['ret_pct'] > 0 for t in tr)} | {sum(t['ret_pct'] < 0 for t in tr)} | "
                 f"{len(R[d]['blocks'])} | {a['day_pct']:+.1f} | {a['capital']:,.0f} | "
                 f"{R[d]['books']['apex_edge']['day_pct']:+.1f} | {R[d]['books']['spot_orb45']['day_pct']:+.1f} | "
                 + (f"{A[d]['ret_day_pct']:+.1f}" if d in A else "—") + " | "
                 + (f"{lv['day_pct']:+.1f} % in {lv['n']} trades" if lv else "no account yet") + " |")
        for t in tr:
            T.append(f"| {d} | {t['time_in']} → {t['time_out']} | {NAMES.get(t['src'], t['src'])} | {float(t['strike']):.0f} "
                     f"{t['rr']} | {t['entry']:.2f} → {t['exit']:.2f} | {t['ret_pct']:+.1f} | {t['lots']} | {t['pnl_rs']:+,.0f} | "
                     f"{t['capital_after']:,.0f} | {t['reason'].split(' (')[0][:34]} |")
    for d, p in sorted(problems.items()):
        L.append(f"| {d} **NOT FINISHED: {p}** | | | | | | | | | | |")
    with open(os.path.join(OUT, f"night_days{TAG}.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    with open(os.path.join(OUT, f"night_trades{TAG}.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(T) + "\n")
    with open(os.path.join(OUT, f"night_report{TAG}.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"days": R, "problems": problems, "quarantined": sorted(q), "live": live}, f, indent=1)
    print(f"written: night_days.md ({len(L) - 2} rows), night_trades.md ({len(T) - 2} trades), night_report.json")

    # the reach card on the replayed trades: only tapes whose trades carry a version-3 card can be scored
    from apex import reach_score as S
    found = {}
    for d in good:
        f1, _ = S.collect(os.path.join(BATCH, f"{PREFIX}_{d}", "paper"), prefix=d, today=True)
        for k, v in f1.items():
            found.setdefault(k, []).extend(v)
    v3 = sum(1 for d in good if any((t["card"] or "").startswith("first_passage_v3")
                                     for b in SOURCES for t in R[d]["books"][b]["trades"]))
    print(f"\nreach card on the replayed trades ({v3} of {len(good)} counted tapes carry version-3 cards):")
    print(S.report(found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
