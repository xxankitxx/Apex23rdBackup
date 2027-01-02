"""Verify Docs 249–250. Run with Python 3.13 and NumPy, without -O.

Read closed journals, snapshots and existing one-second extracts. No tape reads,
engine imports, simulated decisions or writes. JSON output goes to stdout.
"""
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DAYS = ("2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01")
REF = json.loads((ROOT / "docs/evidence249/verification.json").read_bytes())


def raw(path):
    data = (ROOT / path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == REF["inputs"][path], path
    return data


def closed(day, account, saved):
    """One open trade at a time. Reconcile every exit to both cash records."""
    pending, trades, balance = None, [], D(100000)
    for line in raw(f"data/paper/{account}_{day}.jsonl").splitlines():
        event = json.loads(line, parse_float=D)
        if event["event"] == "entry":
            assert pending is None
            pending = event
        elif event["event"] == "exit":
            t = saved["trades"][len(trades)]
            assert pending["book"] == event["book"] == t["src"]
            assert pending["key"] == event["key"] == t["key"]
            assert pending["t"] == t["t_in"] <= t["t_out"] == event["t"]
            assert pending["lots"] == t["lots"] and t["qty"] == 65 * t["lots"]
            assert t["qty"] * t["fill_entry"] + t["buy_fee"] <= balance
            for k in ("net_rs", "fees_rs", "pnl_rs", "fill_entry", "fill_exit", "fill_in", "fill_out"):
                assert t[k] == event[k], (account, day, k)
            # Only the journal's rounded charge survives. Allow one paisa of rounding.
            assert abs((t["fill_exit"] - t["fill_entry"]) * t["qty"] - t["fees_rs"] - t["net_rs"]) <= D(".01")
            balance += t["net_rs"]
            assert balance == event["capital"] == t["capital_after"]
            trades.append(dict(t, journal_day=day))
            pending = None
    assert not pending and not saved["pos"] and balance == saved["capital"]
    assert len(trades) == len(saved["trades"])
    return trades


def sums(trades):
    return dict(trades=len(trades), losses=sum(t["net_rs"] < 0 for t in trades),
                net_rs=sum(t["net_rs"] for t in trades), fees_rs=sum(t["fees_rs"] for t in trades),
                rule_rs=sum(t["pnl_rs"] for t in trades),
                sweep_both=sum(t["fill_in"] == t["fill_out"] == "sweep" for t in trades),
                touch=sum("touch" in (t["fill_in"], t["fill_out"]) for t in trades))


def handover(day, sale, buy):
    assert sale["t_out"] == buy["t_in"] and buy["src"] == "apex_edge"
    path = ROOT / f"research/loss30/px/{day}.npz"
    result = dict(day=day, at=sale["t_out"], net=sale["net_rs"], replacement=buy["key"],
                  paid=buy["fill_entry"], qty=buy["qty"], cash=sale["capital_after"],
                  debit=buy["qty"] * buy["fill_entry"] + buy["buy_fee"])
    if not path.exists():
        return dict(result, extract="missing locally")
    # px_extract.py keeps the last packet per integer second with forward fill.
    # Bin 0 can predate the sale. Bin 5 can extend beyond exactly five seconds.
    with np.load(path, allow_pickle=False) as z:
        i = list(z["keys"]).index(buy["key"])
        j = int(buy["t_in"]) - int(z["base"])
        q = z["a"][i, j:j+6]
        assert len(q) == 6 and np.all(z["age"][i, j:j+6] == 0)
    return dict(result, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                ask_0_to_5=[round(float(x), 2) for x in q[:, 3]],
                top_qty_0_to_5=[int(x) for x in q[:, 4]],
                top_qty_sufficient_bins_1_to_5=int(sum(q[1:, 4] >= buy["qty"])))


def ledger():
    books, handoffs, net = defaultdict(list), [], defaultdict(dict)
    for day in DAYS:
        saved = json.loads(raw(f"data/paper/{day}.json"), parse_float=D)
        for account, dates in REF["cash"].items():
            if day not in dates:
                assert account not in saved
                continue
            trades = closed(day, account, saved[account])
            for field, value in sums(trades).items():
                if field != "touch":
                    assert D(dates[day][field]) == value, (day, account, field)
            books[account].extend(trades)
            net[account][day] = sums(trades)["net_rs"]
            for i, t in enumerate(trades):
                if account == "conductor_fd" and t["src"] == "orbfade":
                    handoffs.append(handover(day, t, trades[i+1]))
        del saved
    lead = books["conductor"]
    matches = {}
    for account in ("conductor_pp", "conductor_pf"):
        pairs = list(zip(lead, books[account], strict=True))
        assert all(a[k] == b[k] for a,b in pairs for k in ("t_in", "key", "src"))
        matches[account] = dict(count=len(pairs), different_lots=sum(a["lots"] != b["lots"] for a,b in pairs),
                                different_paid=sum(a["fill_entry"] != b["fill_entry"] for a,b in pairs))
    orb, other = [], []
    for a,b in zip(lead, books["conductor_pp"], strict=True):
        if a["src"] == "spot_orb45":
            assert a["lots"] == b["lots"] and a["fill_entry"] == b["fill_entry"]
            orb.append(dict(at=a["t_in"], lead=a["net_rs"], pp=b["net_rs"], gain=b["net_rs"]-a["net_rs"]))
        else:
            other.append(b["net_rs"]-a["net_rs"])
    return dict(daily_net=net, totals={k:sums(v) for k,v in books.items()}, matches=matches, orb=orb,
                orb_delta=sum(o["gain"] for o in orb), other_delta=sum(other),
                stops_dec31=Counter(t["src"] for t in lead if t["journal_day"] == DAYS[-2] and t["reason"].startswith("STOP")),
                breadth_n=Counter(t["weather_trig"]["breadth_n"] for t in lead),
                lead_without_top_three=sum(sorted(t["net_rs"] for t in lead)[:-3]),
                fade60=sums([t for t in books["conductor_fd"] if t["src"] == "fade60"]), handovers=handoffs)


def observer(day):
    rows = [json.loads(l, parse_float=D) for l in raw(f"data/evidence/opportunity-{day}.jsonl").splitlines()]
    counts = Counter(r["kind"] for r in rows)
    assert counts == REF["observer"][day]["events"]
    signals = Counter(r["id"] for r in rows if r["kind"] == "signal")
    assert signals == Counter(r["id"] for r in rows if r["kind"] in ("miss","entry"))
    entries = {r["id"]:r for r in rows if r["kind"] == "entry"}
    outcomes = [r for r in rows if r["kind"] == "outcome"]
    assert len(entries) == counts["entry"] and all(r["model"]["blocks"] == 0 for r in entries.values())
    assert Counter((r["id"], r["h"]) for r in outcomes) == Counter((k,h) for k in entries for h in (60,180))
    history = []
    for r in rows:
        if r["kind"] in ("reset","start"):
            start = r["at"]
        elif r["kind"] == "entry":
            history.append(r["at"] - start)
    waits = [r["at"] - entries[r["id"]]["at"] for r in outcomes]
    arms = ("execution_pair","limit_pair","exit_pair")
    def controls(kind):
        return Counter((r["book"], r["t_in"], r["key"]) for r in rows if r["kind"] == kind)
    assert all(controls(k) == controls("pair_open") for k in arms)
    matched = [r for r in rows if r["kind"] in arms and r["state"] == "matched"]
    buys = Counter((r["key"],r["t_in"],r["qty"],r["altIn"],r["altEntry"],r["delta"])
                   for r in matched if r["kind"] != "exit_pair")
    assert all(r["delta"] == 0 for r in matched if r["kind"] == "exit_pair")
    # Exact timestamp join only. The print clock alone cannot establish cause.
    resets = Counter(r["at"] for r in rows if r["kind"] == "reset" and r["why"] == "Market data unavailable")
    clock = Counter()
    path = f"data/evidence/{day}.jsonl"
    digest = hashlib.sha256()
    with (ROOT / path).open("rb") as f:
        for line in f:
            digest.update(line)
            row = json.loads(line, parse_float=D)
            at = row["at"]
            if at in resets:
                age = at - row["quoteClock"]["print"]
                clock["old" if age > 3 else "ahead" if age < 0 else "in_range"] += resets.pop(at)
    assert digest.hexdigest() == REF["inputs"][path]
    clock["unmatched"] = sum(resets.values())
    return dict(counts=counts, max_history=round(max(history),2), max_wait=round(max(waits),2),
                valid=sum(r["net"] is not None for r in outcomes), exact_clock=clock,
                arms={k:Counter(r["state"] for r in rows if r["kind"] == k) for k in arms},
                matched_buy_groups=[dict(identity=k, rows=v) for k,v in buys.items()])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    print(json.dumps(dict(cash=ledger(), opportunities={d:observer(d) for d in DAYS[-3:]}), default=str, indent=2))
