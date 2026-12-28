"""Aggregate 28 December account closures and previously computed scores.

Read-only. Does not start the app, open market tapes, run pricing strategies
or reconstruct missing observations. Prints a JSON summary to stdout.
"""
import datetime as dt
import math
from pathlib import Path
from collections import Counter
import json

DATA = Path(__file__).resolve().parents[3] / "data"
PAPER = DATA / "paper/2026-12-28.json"
DAY = "2026-12-28"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
BEGIN = dt.datetime(2026, 12, 28, tzinfo=IST).timestamp()
KEYS = ("key src t_in t_out qty entry exit true_fill fill_entry fill_exit net_rs fees_rs buy_fee "
        "fill_in fill_out unpriced pnl_rs reason adjustment unresolved peak_pts peak_t last").split()


def num(x):
    return type(x) in (int, float) and math.isfinite(x)


def positive(x):
    return num(x) and x > 0


def clock(x):
    return dt.datetime.fromtimestamp(x, IST).strftime("%H:%M:%S") if num(x) and BEGIN <= x < BEGIN+86400 else None


def fee(qty, px, buy):
    # Day-specific copy of apex/engine/summit_entry.py:fees and apex/config.py:slices.
    # Keep this tiny process separate from imports that initialize the trading app.
    v = qty * px
    return 1.18 * (20 * (-(-qty // 1755)) + .0003563 * v) + v * (.00003 if buy else .0015)



def project(t):
    return {k: t[k] for k in KEYS if k in t}



def window(t):
    # Unrounded epochs, never HH:MM string matching.
    return t.get("key"), t.get("t_in"), t.get("t_out")


def identity(book, t):
    return (book, t.get("src")) + window(t)


def index(items, checks):
    rows, conflicts = {}, set()
    for book, t in items:
        k = identity(book, t)
        if not k[2] or not clock(k[3]) or not clock(k[4]) or k[4] < k[3]:
            checks["invalid_identity"] += 1
            continue
        if k in conflicts:
            continue
        if k in rows:
            if rows[k] != t:
                conflicts.add(k)
                del rows[k]
                checks["identity_conflicts"] += 1
            else:
                checks["duplicates_removed"] += 1
        else:
            rows[k] = t
    return rows


def matches(t, other):
    return bool(other and positive(t.get("entry")) and positive(t.get("exit")) and
                t["entry"] == other.get("entry") and t["exit"] == other.get("exit"))


def side_rows(path, report):
    checks = Counter()
    buf = path.read_bytes()
    rows = {"native": [], "variant": []}
    for line in buf.splitlines():
        if not line.strip():
            continue
        try:
            t = json.loads(line)
            if t.get("book") not in report["books"] or t.get("side") not in rows:
                raise ValueError("unknown comparison row")
            rows[t["side"]].append((t["book"], project(t)))
        except (ValueError, AttributeError):
            checks["incomplete_or_unreadable_rows"] += 1
    return index(rows["native"], checks), index(rows["variant"], checks), checks


def price_row(lane, name, t, peak_source, account, source, held=False):
    """Separate the source rule from its account. No counterfactual exit is called tradable."""
    entry, exit_px = t.get("entry"), t.get("last" if held else "exit")
    qty = account.get("qty")
    qty = qty if type(qty) is int and qty > 0 else None
    rule = source == "rule_fee_model"
    buy = entry if rule else account.get("fill_entry")
    sale = exit_px if rule or held else account.get("fill_exit")
    a, z = t.get("t_in"), t.get("t_out")
    peak_pts = peak_source.get("peak_pts") if peak_source else None
    peak_t = peak_source.get("peak_t") if peak_source else None
    # A zero is seeded at entry. It proves no positive source excursion, not a
    # post-buy maximum that could have been sold at a better price.
    high = entry + peak_pts if positive(peak_pts) and positive(entry) else None
    if high is None or not clock(peak_t) or not clock(a) or peak_t < a or (z and peak_t > z):
        peak_t = None
    before = bool(peak_t and peak_t > a and (held or peak_t < z))
    pct = 100 * (high - buy) / buy if high and positive(buy) else None
    rule_pct = 100 * peak_pts / entry if num(peak_pts) and positive(entry) else None
    net, costs, top_net = None, None, None
    unpriced = not rule and (account.get("unpriced") or account.get("fill_in") not in ("touch", "sweep")
                             or not held and account.get("fill_out") not in ("touch", "sweep"))
    if qty and positive(buy):
        cost_in = account.get("buy_fee")
        if rule or not num(cost_in) or cost_in < 0:
            cost_in = fee(qty, buy, True)
        if high:
            top_net = round((high-buy) * qty - cost_in - fee(qty, high, False), 2)
        if positive(sale):
            if held or rule:
                costs = cost_in + fee(qty, sale, False)
                net = round((sale-buy) * qty - costs, 2)
                costs = round(costs, 2)
            else:
                net, costs = account.get("net_rs"), account.get("fees_rs")
    valid_cash = num(net) and num(costs) and costs >= 0 and not unpriced
    red = valid_cash and net < 0
    gross_turn = bool(positive(pct) and positive(sale) and sale < buy)
    rule_turn = bool(positive(rule_pct) and positive(exit_px) and exit_px < entry)
    turn = bool(red and positive(top_net) and before)
    rec = dict(lane=lane, book=name, src=t.get("src"), key=t.get("key"), t_in=a, t_out=z,
               bought=clock(a), sold=clock(z), peak_t=peak_t, peak_at=clock(peak_t),
               rule_buy=entry, rule_end=exit_px, buy=buy, end=sale, qty=qty, basis=source,
               pricing="rule" if rule else (account.get("fill_in") or "?") + "/" + ("last" if held else account.get("fill_out") or "?"),
               high=round(high, 6) if high else None, rule_peak_pct=round(rule_pct, 4) if num(rule_pct) else None,
               peak_pct=round(pct, 4) if num(pct) else None, peak_net_est=top_net, fees=costs, net=net,
               giveback_est=round(top_net-net, 2) if num(top_net) and valid_cash else None,
               rule_turn=rule_turn, price_turn=gross_turn, net_turn=turn,
               reason=str(t.get("reason") or "")[:120])
    if held:
        rec["status"] = "open_last_mark" if positive(exit_px) else "open_mark_missing"
    elif turn:
        rec["status"] = "net_turn"
    elif not valid_cash:
        rec["status"] = "cash_or_price_unverified"
    elif not num(peak_pts):
        rec["status"] = "no_peak_record"
    elif red and positive(top_net):
        rec["status"] = "pre_exit_time_unproven"
    elif red and positive(pct):
        rec["status"] = "peak_did_not_cover_costs"
    elif rule_turn:
        rec["status"] = "rule_only"
    else:
        rec["status"] = "other"
    # Compare unrounded premium differences at exact cutoffs.
    rec["levels"] = [k for k in (5, 10, 15) if turn and pct + 1e-9 >= k]
    return rec

def analyze(native_data, side, report, source):
    written, books = native_data
    controls, variants, issues = side
    checks = Counter(issues)
    native = index(((name, t) for name, b in books.items() for t in b["closed"]), checks)
    totals, by_book = {}, {}
    cases, open_rows, unobserved, champion = [], [], [], []
    distinct = {k: set() for k in ("closed", "net_turn", "at5", "at10", "at15")}
    for lane, names in (("native", books), ("improved", report.get("books", {}))):
        totals[lane] = Counter(books=len(names), closed=0, open=0, losses=0, net_turn=0, at5=0, at10=0, at15=0,
                               missing_peak=0, price_turn=0, rule_turn=0, open_red=0)
        by_book[lane] = {name: Counter() for name in names}

    def add(r):
        lane, name = r["lane"], r["book"]
        total, book = totals[lane], by_book[lane][name]
        if lane == "native" and name == "conductor":
            champion.append(r)
        if r["t_out"] is None:
            open_rows.append(r)
            total["open"] += 1
            book["open"] += 1
            if r["net_turn"]:
                total["open_red"] += 1
            if positive(r["giveback_est"]):
                total["open_below_peak"] += 1
            return
        fields = ["closed"]
        total[r["basis"]] += 1
        distinct["closed"].add(window(r))
        if num(r["net"]) and r["net"] < 0 and r["status"] != "cash_or_price_unverified":
            fields.append("losses")
        if r["rule_peak_pct"] is None:
            fields.append("missing_peak")
            unobserved.append({k: r[k] for k in ("lane", "book", "key", "t_in", "t_out", "bought", "sold", "net")})
        if r["rule_turn"]:
            fields.append("rule_turn")
        if r["price_turn"]:
            fields.append("price_turn")
        if r["net_turn"]:
            fields.append("net_turn")
            fields.extend("at"+str(k) for k in r["levels"])
        elif r["status"] in ("cash_or_price_unverified", "pre_exit_time_unproven", "peak_did_not_cover_costs"):
            fields.append(r["status"])
        if r["net_turn"] or r["price_turn"] or r["rule_turn"] or r["status"] in ("pre_exit_time_unproven", "peak_did_not_cover_costs"):
            cases.append(r)
        for f in fields:
            total[f] += 1
            book[f] += 1
            if f in distinct:
                distinct[f].add(window(r))

    for ident, t in native.items():
        if t.get("adjustment") or t.get("unresolved"):
            checks["excluded_recoveries"] += 1
            continue
        control = controls.get(ident)
        if t.get("true_fill"):
            source_kind, acc = "paper_account", t
        elif matches(t, control):
            source_kind, acc = "shadow_control", control
        else:
            source_kind, acc = "rule_fee_model", t
        add(price_row("native", ident[0], t, t, acc, source_kind))
    for name, b in books.items():
        t = b["position"]
        if t and not t.get("unresolved"):
            add(price_row("native", name, t, t, t, "paper_account" if t.get("true_fill") else "rule_fee_model", True))
    for ident, t in variants.items():
        ref = native.get(ident)
        ok = matches(t, ref) and not ref.get("adjustment") and not ref.get("unresolved")
        add(price_row("improved", ident[0], t, ref if ok else None, t, "shadow_variant"))
    for name, b in report.get("books", {}).items():
        v = b["variant"]
        stats = by_book["improved"][name]
        if v.get("open"):
            totals["improved"]["open"] += 1
            stats["open_identity_unavailable"] = 1
        if v.get("trades") != stats["closed"]:
            checks["variant_report_count_mismatches"] += 1
        if b.get("forecast_exit_gaps") or v.get("issue") or b["native"].get("issue"):
            checks["books_with_comparison_warnings"] += 1
    cases.sort(key=lambda r: (not r["net_turn"], -(r["peak_pct"] or 0), r["book"]))
    return {
        "day": DAY, "native_asof": clock(written), "native_source": source,
        "shadow_asof": report.get("asof"), "coverage": {k: report.get(k) for k in (
            "status", "session", "comparable", "outages", "long_steps", "dropped", "packet_errors", "torn")},
        "checks": dict(checks), "totals": totals, "by_book": by_book,
        "unique_contract_windows": {k: len(v) for k, v in distinct.items()},
        "cases": cases, "open": open_rows, "unobserved": unobserved, "champion": champion,
        "notes": [
            "IST. net_turn = positive modeled peak net strictly before a negative net exit. at5/10/15 are nested gross premium gains versus that row's buy.",
            "High = sampled last traded price measured from rule entry. Peak sale depth and a fill at that price are unproven. No high credit for the seeded zero.",
            "The rule_fee_model uses rule prices and modeled charges. Account and sidecar closes use their own charges and net. No summation across accounts.",
            "Improved peaks are native proxies only for the exact book, source, contract, unrounded buy/sell epochs and rule prices. Changed windows have no peak record.",
            "Open positions use the stored last mark, with unknown freshness and depth. Improved opens have counts only. Open red is provisional.",
            "Unique windows collapse identical contract and unrounded times across books. Different windows may still be correlated.",
        ]
    }



def recorded_scores():
    # Day journal contains just the logged subset. No carry-forward for a missing price.
    scores = {}
    counts = Counter()
    with (DATA / "evidence" / (DAY + ".jsonl")).open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            counts["logged"] += 1
            t = row["at"]
            if not BEGIN + 33300 < t < BEGIN + 54000 or row.get("halted"):
                continue
            budget, quality, value, pts, _ = row["detail"][4]
            rr = row["contract"][1]
            if budget != 15 or not positive(quality) or not num(value) or not num(pts) or rr not in ("CE", "PE"):
                continue
            if abs(pts - 15 * quality * value / 100) > 1e-8:
                raise ValueError("S/R units")
            counts["scored"] += 1
            raw = round(value * (1 if rr == "CE" else -1), 2)
            if raw == 0 or raw in scores:
                continue
            facts = (row.get("votes") or [{}, {}, {}, {}, {}])[4] or {}
            scores[raw] = dict(time=clock(t) + f".{int(t*1000)%1000:03d}", at=t,
                               raw=raw, coverage_pct=round(quality*100, 4),
                               futures_as_logged=facts.get("fut"), spot=None)
    return dict(counts=counts, positive=[scores[k] for k in sorted(scores, reverse=True) if k>0][:5],
                negative=[scores[k] for k in sorted(scores) if k<0][:5])


def main():
    reports = [p for p in (DATA / "shadow24" / DAY).glob("*/comparison.json")
               if p.parent.name == "6d8fe70f0c994d7d818148cfc4e441ff"]
    if len(reports) != 1:
        raise ValueError("Requires the original 28 December session archive")
    report = json.loads(reports[0].read_bytes())
    if report["day"] != DAY or report["status"] != "Closed" or len(report["books"]) != 24:
        raise ValueError("Incomplete comparison")
    books = {}
    for name, b in json.loads(PAPER.read_bytes()).items():
        if b["day"] != DAY or b["name"] != name:
            raise ValueError("Book identity")
        books[name] = dict(closed=[project(t) for t in b["trades"]],
                           position=project(b["pos"]) if b.get("pos") else None)
    if len(books) != 171:
        raise ValueError("Missing native books")
    side = side_rows(reports[0].with_name("trades.jsonl"), report)
    out = analyze((PAPER.stat().st_mtime, books), side, report, "paper")
    delta = {}
    for key, pair in report["books"].items():
        valid = report["comparable"] and not pair.get("forecast_exit_gaps") and all(
            not any(pair[k].get(f) for f in ("open", "pending", "issue")) for k in ("native", "variant"))
        delta[key] = round(pair["variant"]["net"] - pair["native"]["net"], 2) if valid else None
    print(json.dumps({**{k:out[k] for k in ("day","totals","checks","unique_contract_windows","coverage")},
                      "eligible_delta":delta, "logged_subset_only":recorded_scores()}, indent=2))


if __name__ == "__main__":
    main()
