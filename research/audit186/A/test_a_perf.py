"""Auditor A: timing of the account helpers (docs/185 'Performance boundary'). Seven batches of 1,000 calls, median µs per call."""
import json
import statistics
import time

from apex import config, engine_main
from apex.engine import paper
from apex.engine.voice import Voice
from tests.test_ideas184_accounts import _round_trip

_num = paper._num


def recon_184(trades):
    """MY RECONSTRUCTION of the docs/184 helper from its docstring (three piles, legs, unknown), i.e. the current
    function with every docs/185 addition removed (bool guard, ref/fee unknown flags, incomplete, divergence counts).
    It is NOT the received file, which was not archived."""
    if not any(t.get("true_fill") for t in trades):
        return None
    n = wins = losses = flat = unknown = unpriced = adj_n = old_n = 0
    net = ref = fee = adj = old = 0.0
    adj_ok = old_ok = True
    legs = {"sweep": 0, "touch": 0, "ltp": 0}
    for t in trades:
        true = bool(t.get("true_fill"))
        move = _num(t.get("net_rs") if true else t.get("pnl_rs"))
        if t.get("adjustment"):
            adj_n += 1
            if move is None:
                adj_ok = False
            else:
                adj += move
        elif not true:
            old_n += 1
            if move is None:
                old_ok = False
            else:
                old += move
        else:
            n += 1
            for k in ("fill_in", "fill_out"):
                if t.get(k) in legs:
                    legs[t[k]] += 1
            unpriced += bool(t.get("unpriced") or "ltp" in (t.get("fill_in"), t.get("fill_out")))
            ref += _num(t.get("pnl_rs")) or 0.0
            fee += _num(t.get("fees_rs")) or 0.0
            if move is None:
                unknown += 1
            else:
                net += move
                wins += move > 0
                losses += move < 0
                flat += move == 0
    return {"trades": n, "wins": wins, "losses": losses, "flat": flat, "unknown": unknown,
            "net_rs": None if unknown else round(net, 2) + 0.0, "ref_rs": round(ref, 2) + 0.0,
            "fees_rs": round(fee, 2) + 0.0, "legs": legs, "estimated": bool(legs["touch"] or legs["ltp"]),
            "unpriced": unpriced, "adj_n": adj_n, "adj_rs": round(adj, 2) + 0.0 if adj_ok else None,
            "legacy_n": old_n, "legacy_rs": round(old, 2) + 0.0 if old_ok else None}


def med(fn, reps=1000, batches=7):
    out = []
    for _ in range(batches):
        t0 = time.perf_counter()
        for _ in range(reps):
            fn()
        out.append((time.perf_counter() - t0) / reps * 1e6)
    return statistics.median(out), min(out), max(out)


def test_perf():
    cb, _, _, t = _round_trip()
    res = {}
    for n in (1, 25, 100):
        book = paper.Book("trial_summit", {}, cb.day)
        book.capital = cb.capital
        book.trades = [paper.ClosedTrade(dict(t)) for _ in range(n)]
        plain = [dict(t) for _ in range(n)]
        res[n] = {
            "totals_updated": med(lambda: paper._account_totals(book.trades)),
            "totals_recon184": med(lambda: recon_184(book.trades)),
            "stats_cached (key build + row)": med(book.stats),
            "_stats_totals cached": med(book._stats_totals),
            "_account_row": med(lambda a=book._stats_totals()[6]: paper._account_row(a, book.capital)),
            "account_basis": med(lambda: engine_main.account_basis(book, True)),
            "row+basis+json": med(lambda: json.dumps(engine_main.account_basis(book, True), separators=(",", ":"))),
            "voice._day (uncached, 1/s)": med(lambda: Voice._day(book)),
            "bytes basis json": len(json.dumps(engine_main.account_basis(book, True), separators=(",", ":"))),
            "bytes acct only": len(json.dumps(book.stats()["acct"], separators=(",", ":"))),
        }
        b2 = paper.Book("x", {}, cb.day); b2.trades = plain; b2.capital = cb.capital
        res[n]["stats with PLAIN dict rows (no cache)"] = med(b2.stats)
        # one close in a day: recompute once
        def invalidate_then_stats():
            book.trades[-1]["hold_s"] = 1
            book.stats()
        res[n]["stats after a rewrite (recompute)"] = med(invalidate_then_stats)
    for n, d in res.items():
        print(f"\n  == {n} closes")
        for k, v in d.items():
            print("   ", k, ":", v if isinstance(v, int) else "median %.2f  (min %.2f max %.2f) µs" % v)
    # the legacy part of the cached tuple alone, for scale
    print("\n  bytes added by 185 keys:", len(',"incomplete":0,"rule_gain_cash_loss":1,"rule_loss_cash_gain":0'))
