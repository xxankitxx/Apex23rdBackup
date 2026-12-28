"""Reconcile Doc 210 against completed CSVs. No engine, tapes or trade simulation."""

import csv
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

from .rules import PROFILES

ROOT = Path(__file__).resolve().parents[3]
TABLES = ROOT / "data/replay/batch/doc205/tables"
DEFECT = "2026-10-19"
LATER = "2026-11-23"


def rows(key):
    with (TABLES / f"results_{key}.csv").open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def check(ok, error):
    if not ok:
        raise ValueError(error)


def qualifies(r, minimum):
    return (int(r["days"]) >= minimum and int(r["changed"]) >= 3
            and D(r["delta"]) > 0 and D(r["stressDelta"]) > 0
            and int(r["loss"]) < int(r["baseLoss"]) and int(r["red"]) <= int(r["baseRed"])
            and int(r["runners"]) >= int(r["base20"]))


def selections():
    table = defaultdict(dict)
    for r in rows("shadow_comparison"):
        table[r["book"], r["rule"]][r["sample"]] = r
    check(len(table) == 171 * 6, "Unexpected comparison set")
    nominees = defaultdict(list)
    for (name, rule), results in table.items():
        if qualifies(results["early"], 11):
            nominees[name].append((-D(results["early"]["delta"]), rule))
    passed = {}
    for name, eligible in nominees.items():
        _, rule = min(eligible)
        parts = table[name, rule]
        if (qualifies(parts["later"], 12) and D(parts["later"]["exBest"]) > 0
                and D(parts["laterStrict"]["delta"] or "0") > 0):
            passed[name] = rule
    check(passed == PROFILES, "Historical nominations and installed profiles differ")
    return {name: table[name, rule] for name, rule in passed.items()}


def shadow_rows():
    results = selections()
    daily, pair = defaultdict(list), {}
    for r in rows("shadow_daily"):
        if r["day"] == DEFECT:
            continue
        if r["book"] == "conductor":
            check(pair.setdefault(r["day"], D(r["base"])) == D(r["base"]), "Pair baseline mismatch")
        if PROFILES.get(r["book"]) == r["rule"]:
            daily[r["book"]].append(r)
    check(len(pair) == 45, "Incomplete comparison dates")
    fields = ("net base delta baseTr trades baseLoss loss baseRed red base20 runners "
              "avoidedLoss refusedWin lost20 added20 direct cashPath stress baseStress changed").split()
    distinct, positive, ahead, worse_rates, full_depth = set(), [], [], [], []
    lines = []
    for book, rule in sorted(PROFILES.items(), key=lambda item: (item[1], item[0])):
        data = sorted(daily[book], key=lambda r: r["day"])
        late = [r for r in data if r["day"] >= LATER]
        distinct.add(tuple((r["day"], r["delta"]) for r in late))
        groups = {"all": data, "early": [r for r in data if r["day"] < LATER],
                  "later": late, "laterStrict": [r for r in late if r["whole"] == "True"]}
        for sample, group in groups.items():
            summary = results[book][sample]
            dates = {r["day"] for r in group}
            check(len(group) == len(dates) == int(summary["days"]) and dates == set(summary["dates"].split("|")),
                  (book, sample, "days"))
            for field in fields:
                check(sum(D(r[field]) for r in group) == D(summary[field]), (book, sample, field))
            check(D(summary["net"]) - D(summary["base"]) == D(summary["delta"]) ==
                  D(summary["direct"]) + D(summary["cashPath"]), (book, sample, "delta"))
            check(D(summary["delta"]) - max(D(r["delta"]) for r in group) == D(summary["exBest"]),
                  (book, sample, "exBest"))
            check(D(summary["stress"]) - D(summary["baseStress"]) == D(summary["stressDelta"]),
                  (book, sample, "stress"))
        a, l = results[book]["all"], results[book]["later"]
        positive.append((D(a["net"]) > 0, D(l["net"]) > 0))
        ahead.append(tuple(D(summary["net"]) > sum(pair[r["day"]] for r in group)
                           for summary, group in ((a, data), (l, late))))
        if int(a["baseLoss"]) * int(a["trades"]) < int(a["loss"]) * int(a["baseTr"]):
            worse_rates.append(book)
        if sum(D(r["delta"]) for r in data if r["sweepsOnly"] == "1") > 0:
            full_depth.append(book)
        check(int(a["lost20"]) == 0 and a["base20"] == a["runners"], (book, "runners"))
        tag = {"failed_thrust": "T", "trend_conflict": "D", "unconfirmed_recovery": "R"}[rule]
        lines.append(f"| `{book}` | {tag} | {a['days']}/{l['days']} | {D(a['base']):,.2f} | "
                     f"{D(a['net']):,.2f} | {D(a['delta']):+,.2f} | {D(l['net']):,.2f} | "
                     f"{a['baseTr']}→{a['trades']} | {a['baseLoss']}→{a['loss']} | "
                     f"{a['baseRed']}→{a['red']} | {a['refusedWin']} | {a['runners']} |")
    for outcomes, counts in ((positive, (15, 2, 0)), (ahead, (14, 2, 0))):
        check((sum(a for a, b in outcomes), sum(b for a, b in outcomes), sum(a and b for a, b in outcomes))
              == counts, "Matched-date conclusions changed")
    check(len(distinct) == 18 and len(worse_rates) == 6 and len(full_depth) == 4, "Sensitivity results changed")
    return lines


def native_rows():
    daily = defaultdict(dict)
    for r in rows("daily"):
        if r["day"] != DEFECT and r["valid"] == "True":
            daily[r["account"]][r["day"]] = r
    names = ["conductor", "trial_summit", "trial_plan_pressure", "regime", "combined"]
    lines = []
    for name in names:
        data = daily[name]
        check(len(data) == 45 and data.keys() == daily["conductor"].keys(), name)
        amounts = [sum(D(r["profit"]) for d, r in data.items() if d >= start)
                   for start in ("", LATER, "2026-12-21")]
        counts = [sum(int(r[k]) for r in data.values()) for k in ("trades", "losses", "runners20")]
        red = sum(D(r["profit"]) < 0 for r in data.values())
        lines.append(f"| `{name}` | " + " | ".join(f"{v:,.2f}" for v in amounts)
                     + f" | {counts[0]} | {counts[1]} | {red} | {counts[2]} |")
    diffs = [D(r["profit"]) - D(daily["trial_summit"][d]["profit"])
             for d, r in daily["trial_plan_pressure"].items()]
    check(sum(v != 0 for v in diffs) == 6 and sum(sorted(diffs)[:-2]) == D("-1577.43"), "Plan comparison")
    return lines


if __name__ == "__main__":
    report = ROOT / "docs/210_ISOLATED_SHADOW_BOOK_CHANGES_28DEC.md"
    entries = shadow_rows() + native_rows()
    if report.exists():
        text = report.read_text(encoding="utf-8").splitlines()
        for line in entries:
            check(text.count(line) == 1, f"Missing or changed report row {line}")
        print("Reconciled 24 shadow rows and 5 engine rows against the saved CSVs.")
    else:
        print(*entries, sep="\n")
