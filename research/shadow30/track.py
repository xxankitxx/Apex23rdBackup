"""Counts the two open leads of docs/192 from the saved records. Read only; run after the close.
    py -3.13 research/shadow30/track.py [first day] [last day]        default: from 2026-12-28
Lead 1: futures_only trades whose saved 30-minute futures trend is 20 points or more with the trade. Settled at 150 trades.
Lead 2: ch_break trades with gamma rent 1.5 or more. Settled at 100 trades.
Cost: the saved ask at the buy and bid at the sale are not in the record, so 0.51 % is taken off the book's own result."""
import json, re, sys
from pathlib import Path
A = sys.argv[1] if len(sys.argv) > 1 else "2026-12-28"; Z = sys.argv[2] if len(sys.argv) > 2 else "9999"
T = {"futures": [], "channel": []}; blank = 0
for p in sorted(Path(__file__).resolve().parents[2].glob("data/paper/20??-??-??.json")):
    if not A <= p.stem <= Z: continue
    b = json.loads(p.read_bytes()); b = b.get("books", b)
    for t in (b.get("futures_only") or {}).get("trades", []):
        if t.get("adjustment") or t.get("ret_pct") is None: continue
        v = (t.get("signal") or {}).get("trend30"); v = v if v is not None else (t.get("signal_trig") or {}).get("trend30")
        blank += v is None; T["futures"].append((p.stem, t["ret_pct"] - .51, v is not None and v >= 20))
    for t in (b.get("ch_break") or {}).get("trades", []):
        m = re.search(r"gamma rent (-?[\d.]+)", t.get("why") or "")
        if t.get("adjustment") or t.get("ret_pct") is None: continue
        T["channel"].append((p.stem, t["ret_pct"] - .51, bool(m) and float(m[1]) >= 1.5))
avg = lambda x: sum(x) / len(x) if x else 0.0
for name, need, label in (("futures", 150, "Futures push with the 30-minute trend"), ("channel", 100, "Channel break with gamma rent 1.5 or more")):
    k = [(d, r) for d, r, y in T[name] if y]; o = [r for _, r, y in T[name] if not y]; r = sorted(x for _, x in k)
    print(f"{label}: {len(k)} of {need} trades counted, {sum(x <= 0 for x in r)} lost")
    if not k: print("   nothing to count yet"); continue
    day = {}; [day.setdefault(d, []).append(x) for d, x in k]; best = max(day, key=lambda d: sum(day[d]))
    a, b2, bd = avg(r), avg(r[:-2]), avg([x for d, x in k if d != best]); gap = a - avg(o)
    print(f"   {a:+.2f} % a trade; without the best two {b2:+.2f}; without the best day ({best}) {bd:+.2f}; the book's other {len(o)} trades {avg(o):+.2f}")
    print("   " + ("NOT SETTLED YET: do not decide on this" if len(k) < need else "PASS" if a >= 1 and b2 > 0 and bd > 0 and gap >= 1 else "FAIL" if a <= 0 else "IN BETWEEN: no new book"))
if blank: print(f"({blank} futures_only trades had no 30-minute trend saved, counted as without it: too early in the day)")
