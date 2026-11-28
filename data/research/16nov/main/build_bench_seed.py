"""The bench's starting record: apex/rules/bench_seed.json (docs/65).

For every filler (the pool's tier-2 books, the shadow fillers, and two sister books kept for comparison) each of its
own trades on the recorded sessions as [day, expiry_day, ret_pct, in_scenario]; in_scenario says whether the trade's
trigger photograph passes the book's own rule. The discovery sessions always; the sealed sessions only with --sealed,
which is passed only AFTER the sealed test has been judged.

usage: build_bench_seed.py [--sealed]"""
import json
import os
import pickle
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import lab  # noqa: E402
from apex.engine import conductor as cond  # noqa: E402

warnings.filterwarnings("ignore")
EXTRA = {"t28_dur20": "R-022", "t28_gap": "R-022"}          # sisters of the live filler: the same account under R-022
# the new entry books of 16 Nov never ran in an engine replay: their starting record is the fast simulator's trades of
# the 12 discovery sessions it holds, as the agents saved them (book -> (file, key inside the file or None))
AG = os.path.join(os.path.dirname(HERE), "agents")
FAST = {"sq_expand": (os.path.join(AG, "a15_new_trend", "out_s09_sq_expand.pkl"), None),
        "rev_fbreak": (os.path.join(AG, "a16_new_revert", "out_s07.pkl"), "fbreak")}


def fast_rows(book):
    path, key = FAST[book]
    d = pickle.load(open(path, "rb"))
    d = d[key] if key else d
    return [[day, day in lab.EXPIRY, round(float(t["ret"]), 3), 1] for day in sorted(d) if day in lab.DISCOVERY for t in d[day] or []]


def main():
    B = dict(lab.books_by_day())
    sealed = "--sealed" in sys.argv
    if sealed:
        S = pickle.load(open(os.path.join(HERE, "sealed_books_by_day.pkl"), "rb"))
        assert not set(S) & set(B)
        B.update(S)
    rules_of = dict(EXTRA, **cond.filler_rules())
    out = {}
    for b, rid in sorted(rules_of.items()):
        rows = []
        for d in sorted(B):
            for t in (B[d].get(b) or {}).get("trades") or []:
                if t.get("ret_pct") is None:
                    continue
                rows.append([d, cond._expiry_of(t) == d, round(float(t["ret_pct"]), 3), cond.in_scenario(rid, t.get("weather_trig"))])
        if not rows and b in FAST and not sealed:
            rows = fast_rows(b)
        elif b in FAST and sealed:                # the sealed sessions are not in the agents' files: keep what is seeded
            rows = fast_rows(b)
        out[b] = rows
    doc = {"about": "The fillers' own trades on the recorded sessions, the bench's starting record (apex/engine/conductor.py, "
                    "docs/65). [day, expiry_day, ret_pct, in_scenario] per trade; in_scenario: 1 the trade's trigger photograph "
                    "passes the book's rule, 0 it does not (left out of the record), null it cannot be told. "
                    + ("All 19 recorded sessions to 16 Nov: 12 replayed and 1 live used for discovery, and the 6 sealed "
                       "sessions, added after their test." if sealed else
                       "Research rows: 12 replayed sessions and the live record of 16 Nov; the six sealed sessions are added "
                       "after their test."),
           "through": "2026-11-16", "sessions": len(B), "rules": rules_of, "books": out}
    p = cond.BENCH_SEED
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, separators=(",", ":"))
        fh.write("\n")
    print("seed written:", p, "| sessions", len(B))
    for b, rows in out.items():
        ins = [r for r in rows if r[3] != 0]
        print(f"  {b:16} rule {str(rules_of[b]):6} trades {len(rows):4} in scenario {len(ins):4} "
              f"| 17 Nov expiry: {cond.bench_verdict(b, '2026-11-17', True)[1].split(': ', 1)[-1][:90]}")
        print(f"  {'':16} {'':11} {'':24} | a normal day:  {cond.bench_verdict(b, '2026-11-18', False)[1].split(': ', 1)[-1][:90]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
