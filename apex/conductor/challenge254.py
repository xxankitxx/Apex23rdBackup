"""Nightly, read-only audit of the four independent, forward paper accounts.

A is the reconciled official ledger. A0 sees the pair a publication later and
must purchase it again. Requiring a lead over both prevents observer latency
from being mistaken for an entry or exit improvement. Nothing here is called
by the trading engine. Only public() may be sent to the browser.
"""
from collections import Counter
from datetime import date, timedelta
from math import floor, isclose
import re

from . import evolution_round as cycle, rounds
from .evolution_accounts import _priced, _runner
from .evolution_evidence import _number
from .evolution_sr import _checked as check, _fees, _booked, _paise, _time
from .opportunity234 import _fresh, _pos, _units


FIRST = "2027-01-04"
BLOCK = 20
# Prospective paper-only guardrails fixed before synthetic calibration.
# See docs/evidence257/account-policy.md. Keep these out of the engine.
MIN_RUNNER_TOTAL = 99
MIN_RUNNER_EACH = 95
NAMES = {"A": "Official pair", "A0": "Same-clock pair", "B": "Exit changes",
         "C": "Entry changes", "D": "Entries and exits"}
TESTS = ("B", "C", "D")
ERRORS = (ValueError, TypeError, KeyError, IndexError, ArithmeticError, AttributeError)


def adoptions(data, prior):
    """Read-only, optional record of manual deployments, never instructions.

    data/conductor/evolution/adoptions254.json has a single "adoptions" list
    of {"book":"B","approved":"YYYY-MM-DD","since":"YYYY-MM-DD","version":"<sha256>"}.
    'approved' identifies the closed confirmation, 'since' the first deployed
    session, 'version' the actual new account comparison hash. Store this
    outside the hashed sources to avoid a self-referential version.
    """
    old = next((r["accounts"]["adoptions"] for r in reversed(prior)
                if "adoptions" in (r.get("accounts") or {})), [])
    path = cycle.folder(data) / "adoptions254.json"
    try:
        if not path.exists():
            return old
        check(path.stat().st_size <= 32768)
        proposed = cycle.read(path)["adoptions"]
        check(isinstance(proposed, list) and len(proposed) <= 64 and proposed[:len(old)] == old)
        previous = ""
        for item in proposed:
            check(set(item) == {"book","approved","since","version"} and item["book"] in TESTS and
                  re.fullmatch("[0-9a-f]{64}", item["version"]) and
                  date.fromisoformat(item["approved"]).isoformat() == item["approved"] and
                  date.fromisoformat(item["since"]).isoformat() == item["since"] and
                  previous < item["approved"] < item["since"])
            previous = item["since"]
        return proposed
    except (*ERRORS, OSError):
        return [*old, {"error": True}]


def _sweep(levels, qty, buy):
    left, paid, last = qty, 0., None
    check(isinstance(levels, list) and 0 < len(levels) <= 5, "Missing visible depth")
    for p, n in levels:
        check(_pos(p) and _units(n) and (last is None or (p > last if buy else p < last)),
              "Invalid order book")
        take = min(left, n)
        paid += take*p
        left -= take
        if not left:
            return paid/qty
        last = p
    raise ValueError("Insufficient visible depth")


def _fill(r, trigger, buy, cash, *, marking=False):
    """Rebuild the affordable upper bound, then prove depth for that bound.

    A quote short of that many units cannot justify a partial purchase even
    if the smaller quantity has the correct average price.
    """
    t, qty, px, lot, size = (r[k] for k in ("at", "qty", "price", "lot", "slice"))
    check(_units(qty) and qty % lot == 0 and _pos(px), "Invalid whole-lot fill")
    check(0 < t-trigger and (marking or t-trigger <= (5 if buy else 3)), "Expired decision")
    _fresh(t, trigger, r["quoteAt"], r["depthAt"])
    ladder = r["levels"]
    check(isclose(px, _sweep(ladder, qty, buy), rel_tol=0, abs_tol=1e-8), "Fill differs from sweep")
    fee = _paise(r["fee"])
    check(fee == _booked(_fees(qty, px, buy, size)), "Fee mismatch")
    if buy:
        def fits(n, p):
            return n*p + _fees(n, p, True, size) <= cash/100 + 1e-8

        top = ladder[0][0]
        lo, hi = 0, floor(cash/100/(lot*top)+1e-10)+1
        check(hi <= 2**53, "Invalid purchase bound")
        while lo+1 < hi:
            mid = (lo+hi)//2
            if fits(mid*lot, top):
                lo = mid
            else:
                hi = mid
        check(qty <= lo*lot and fits(qty, px), "Purchase exceeds available cash")
        _sweep(ladder, lo*lot, True)
        if qty < lo*lot:
            check(not fits(qty+lot, _sweep(ladder, qty+lot, True)), "Purchase was not all-in")
    return fee


def _summary(trades):
    net = high = fall = low = 0
    for t in trades:
        net += _paise(t["net_rs"])
        high, low = max(high, net), min(low, net)
        fall = max(fall, high-net)
    return dict(net=net/100, trades=len(trades), won=sum(t["net_rs"] > 0 for t in trades),
                lost=sum(t["net_rs"] < 0 for t in trades), runners=sum(map(_runner, trades)),
                runnerNet=sum(_paise(t["net_rs"]) for t in trades if _runner(t))/100,
                lossMoney=-sum(_paise(t["net_rs"]) for t in trades if t["net_rs"] < 0)/100,
                fees=sum(_paise(t["fees_rs"]) for t in trades)/100, drawdown=fall/100,
                high=high/100, low=low/100,
                turnover=round(sum(t["qty"]*(t["fill_entry"]+t["fill_exit"]) for t in trades), 2))


def _official(day, trades, cash):
    from apex import config
    previous = _time(day, "09:15")
    seen, touch = set(), 0
    for t in trades:
        ident = t["key"], t["t_in"]
        check(ident not in seen and t["src"] and previous <= t["t_in"] <= t["t_out"] < _time(day, "16:00")
              and t["true_fill"] is True and _priced(t, cash) and t["qty"] == t["lots"]*config.LOT_SIZE
              and all(t[k] in ("sweep", "touch") for k in ("fill_in", "fill_out")),
              "Official ledger not reconciled")
        previous = t["t_out"]
        seen.add(ident)
        cash = t["capital_after"]
        touch += int("touch" in (t["fill_in"], t["fill_out"]))
    return dict(_summary(trades), estimated=touch)


_IDENTITY = ("id", "key", "rr", "strike", "expiry", "instrument", "family", "origin",
             "signal", "sourceAt", "lot", "slice")


def _source(day, r):
    from apex import config
    check(all(isinstance(r[k], str) and r[k] for k in ("id", "family", "key")) and
          r["origin"] in ("extra", "pair") and r["rr"] in ("CE", "PE") and
          _units(r["strike"]) and not r["strike"] % config.STRIKE_STEP and
          type(r["instrument"]) is int and r["instrument"] >= 0 and
          date.fromisoformat(r["expiry"]) >= date.fromisoformat(day) and
          r["key"] == f'NIFTY|OPT|{r["expiry"]}|{r["strike"]}|{r["rr"]}' and
          _units(r["lot"]) and _units(r["slice"]) and r["lot"] == config.LOT_SIZE and
          r["slice"] == config.freeze_qty(day) and
          _number(r["sourceAt"]) and _time(day, "09:15") <= r["sourceAt"] <= r["signal"] == r["at"],
          "Invalid signal identity")
    if r["origin"] == "pair":
        check(r["id"].startswith("pair:"+r["key"]+":") and
              float(r["id"].rsplit(":", 1)[-1]) == r["sourceAt"], "Wrong pair source")


def _marked(buy, mark, at):
    check(set(mark) == {"qty", "price", "fee", "depthAt", "quoteAt", "levels"} and
          mark["qty"] == buy["qty"], "Invalid marked quantity")
    _fill(dict(mark, at=at, lot=buy["lot"], slice=buy["slice"]), buy["at"], False, 0, marking=True)
    return _booked(mark["qty"]*mark["price"]-mark["fee"]-buy["debit"])


def _protection_retrace(proof, buy, t):
    """Only the futures-based leg may use a verified favorable retracement."""
    if proof["leg"] == "premium":
        check(t-proof["peakAt"] >= 3 and all(proof[k] is None for k in
              ("base","extreme","current","move","best")), "Unverified premium retreat")
        return 0.
    check(proof["leg"] == "retrace", "Unknown protection leg")
    first, best, last = [proof[k] for k in ("base","extreme","current")]
    for z in (first, best, last):
        check(isinstance(z, dict) and _pos(z["price"]) and _pos(z["at"]) and all(
            _pos(z[k]) and 0 <= z["at"]-z[k] <= 3 for k in ("stamp","received")),
            "Invalid futures witness")
    sign = 1 if buy["rr"] == "CE" else -1
    move = sign*(last["price"]-first["price"])
    high = sign*(best["price"]-first["price"])
    check(buy["at"] <= first["at"] < best["at"] < last["at"] == t and
          first["stamp"] < best["stamp"] < last["stamp"] and
          high > 0 and high > move and _number(proof["move"]) and _number(proof["best"]) and
          isclose(high, proof["best"], abs_tol=1e-8) and isclose(move, proof["move"], abs_tol=1e-8),
          "Invalid futures retreat")
    return min(1., (high-move)/high)


def _protection_noise(proof, buy, t):
    """Check the latest elapsed-time update from its two executable marks.

    The incoming accumulator is recorded, not reconstructed from unlogged ticks.
    """
    interval = proof["interval"]
    if interval is None:
        return 0.
    dt = interval["to"] - interval["from"]
    check(1 <= dt <= 3 and buy["at"] < interval["from"] and
          0 < t-interval["to"] <= 3 and _number(interval["prior"]) and interval["prior"] >= 0,
          "Invalid noise interval")
    a = _marked(buy, interval["fromMark"], interval["from"])/100
    b = _marked(buy, interval["toMark"], interval["to"])/100
    keep = .8**dt
    return keep*interval["prior"]+(1-keep)*abs(b-a)/dt


def _exit(r, buy, settings, protected):
    kind, t = r["reason"], r["at"]
    if kind == "Source exit":
        check(r["origin"] == "pair", "Unknown source exit")
        return
    if kind != "Protect profit":
        check(r["origin"] == "extra", "Unknown exit")
    if kind == "Time limit":
        check(t-buy["at"] >= settings["hold"], "Early timeout")
        return
    if kind == "Session close":
        d = r["day"]
        check(t >= _time(d, settings["zeroFlat" if r["expiry"] == d else "flat"]), "Early flatten")
        return
    proof = r["evidence"]
    net = _marked(buy, proof["mark"], t)
    check(net == _paise(proof["net"]), "Unverified exit mark")
    if kind in ("Stop", "Target"):
        check(net <= -buy["debit"]*settings["stop"] if kind == "Stop" else
              net >= buy["debit"]*settings["target"], "Threshold not crossed")
        return
    check(protected and kind == "Protect profit" and
          buy["at"] == proof["segment"] < proof["peakAt"] < t and
          proof["peak"] > proof["friction"] == buy["friction"] and
          _number(proof["noise"]) and proof["noise"] >= 0 and
          _marked(buy, proof["peakMark"], proof["peakAt"]) == _paise(proof["peak"]) > net,
          "Invalid exit evidence")
    retrace = _protection_retrace(proof, buy, t)
    noise = _protection_noise(proof, buy, t)
    check(isclose(noise,proof["noise"],abs_tol=1e-8), "Invalid noise update")
    previous = proof["prevAt"]
    check((proof["prev"] is None and previous is None) or
          (proof["prev"] is not None and _number(previous) and buy["at"] < previous < t and t-previous <= 3),
          "Invalid prior score clock")
    for obj in (proof["now"],proof["prev"]):
        check(obj is None or (isinstance(obj,dict) and set(obj) == {"score","flow","anchor","structure","stocks"}
              and all(v is None or _number(v) and abs(v) <= 100 for v in obj.values())), "Invalid score witness")
    now, prev = proof["now"] or {}, proof["prev"] or {}
    turns = [(prev[k]-now[k])/200 for k in ("stocks", "structure", "anchor", "score")
             if prev.get(k) is not None and now.get(k) is not None]
    pressure = max(0, *turns, *[-(now.get(k) or 0)/100 for k in ("stocks","structure","score","anchor","flow")])
    retain = .35+.35*retrace+.15*pressure
    check(all(_number(proof[k]) and isclose(proof[k], v, abs_tol=1e-8) for k, v in
              (("retrace", retrace), ("pressure", pressure), ("retain", retain))) and
          net <= _paise(proof["floor"]) == _booked(max(0, proof["peak"]*retain-.25*proof["noise"])),
          "Exit floor not crossed")


def _interrupted(start, end, interruptions):
    # Last known good publication is the left endpoint, first subsequent
    # observation is the right endpoint. A prior sale at left, and a fresh
    # signal originating at right, are both outside the missing interval.
    return any(end > left and start < right for left, right in interruptions)


def _checkpoint(x, interruptions, *, branch=False):
    day, end = x["day"], x["at"]
    check(type(x["version"]) is int and x["version"] == 1 and x["ended"] is True and
          x["partial"] is False and all(type(x[k]) is int and x[k] >= 0 for k in ("gaps", "missingSource"))
          and _number(end) and _time(day, "09:15") <= end < _time(day, "23:59"),
          "Closing checkpoint not verified")
    check((x["gaps"] <= len(interruptions) and x["missingSource"] == 0) if branch
          else x["gaps"] == len(interruptions), "Unlocated publication gap or source")
    check(isinstance(x.get("unseenSales", []), list) and
          len(x.get("unseenSales", [])) == x["missingSource"], "Missing source receipts differ")
    previous = _time(day, "09:15")-2
    for left, right in interruptions:
        check(_number(left) and _number(right) and previous <= left < right <= end,
              "Invalid interruption clock")
        previous = right


def _unseen_sales(absent, x, interruptions):
    """An official position can fit entirely between two good publications.

    Require the collector's exact sale receipt and independent official
    entry/exit identity. Otherwise no unobserved purchase can be inferred
    merely because the final count happens to agree.
    """
    receipts = {(r["key"],r["sourceAt"]):r for r in x.get("unseenSales", [])}
    check(len(receipts) == len(absent) == x["missingSource"], "Unobserved source count differs")
    for t in absent:
        r = receipts.get(_ident(t))
        check(r and r["sale"] == t["t_out"] and _number(r["at"]) and _number(r["previous"]) and
              _time(x["day"],"09:15") <= r["previous"] < r["at"] <= x["at"] and
              r["sale"] <= r["at"] and
              (r["previous"] < t["t_in"] and r["at"]-r["previous"] <= 4.5 or
               _interrupted(t["t_in"], t["t_out"], interruptions)),
              "Missing purchase has no matching sale and publication interval")


def _audit(book, rows, x, settings, eligible_signals, pair=None, *, protected=False, interruptions=()):
    """One funded position or pending decision at a time. Reconcile to the close."""
    _checkpoint(x, interruptions, branch=pair is None)
    day, end, final = x["day"], x["at"], x["books"][book]
    cash = _paise(settings["start"])
    check(cash == _paise(final["start"]) == 10_000_000, "Wrong starting capital")
    signal = buy = trigger = None
    last = _time(day, "09:15")
    seen, extras, trades, sources = set(), {}, [], []
    counts, reasons = Counter(), Counter()
    for r in rows:
        kind, t = r["kind"], r["at"]
        check(r.get("day", day) == day and _number(t) and last <= t <= end and
              r["book"] == book and _paise(r["cash"]) == cash, "Event order or cash changed")
        last = t
        if kind == "account_fault":
            raise ValueError("Observer fault · " + str(r.get("reason") or "unavailable"))
        if kind in ("account_signal", "account_displaced"):
            _source(day, r)
            check(r["id"] not in seen, "Duplicate intent")
            seen.add(r["id"])
            if r["origin"] == "extra":
                check(book not in ("A0", "B"), "Unexpected extra entry")
                extras[r["id"]] = r
            else:
                sources.append((r["key"], r["sourceAt"], r["family"]))
            occupied = signal is not None
            declined = (r["origin"] == "pair" and book in ("C", "D") and
                        pair[(r["key"], r["sourceAt"])]["allow"] is False)
            check((kind == "account_displaced") == (occupied or declined), "Decision differs from order")
            if kind == "account_displaced":
                # A model veto and an occupied account have different economic
                # meanings. Attribute occupancy from the reconstructed state.
                expected = "Already occupied" if buy else "Order pending" if signal else None
                why = r["reason"]
                check(isinstance(why, str) and why and
                      (why == expected if occupied else why not in ("Already occupied", "Order pending")),
                      "Displacement reason differs from account state")
                counts["displaced"] += 1
                continue
            check(signal is None, "Overlapping orders")
            signal = r
            continue
        check(signal and all(signal[k] == r[k] for k in _IDENTITY), "Unmatched event")
        if kind == "account_miss":
            check(not buy and ((r["reason"] == "No full ask" and t-signal["at"] >= 5)
                  or (r["reason"] == "Pair priority" and book in ("C", "D") and r["origin"] == "extra")
                  or (r["reason"] == "Source already sold" and r["origin"] == "pair")
                  or r["reason"] in ("Unfunded purchase","Signal interrupted","Session ended",
                                      "Source unavailable or delayed")), "Unverified or interrupted order")
            counts["missed"] += 1
            reasons[r["reason"]] += 1
            signal = None
        elif kind == "account_buy":
            check(buy is None, "Overlapping purchases")
            check(signal["at"]-signal["sourceAt"] <= 5, "Delayed source cannot be purchased")
            fee = _fill(r, signal["at"], True, cash)
            debit = _booked(r["qty"]*r["price"] + fee/100)
            check(0 < debit == _paise(r["debit"]) <= cash, "Unfunded purchase")
            check(_pos(r["bid"]) and _paise(r["friction"]) == _booked(
                r["fee"] + _fees(r["qty"], r["price"], False, r["slice"]) +
                r["qty"]*max(0, r["price"]-r["bid"])), "Invalid purchase friction")
            buy = r
        elif kind == "account_trigger":
            check(buy and not trigger and t >= buy["at"] and t == r["trigger"] and
                  isinstance(r["reason"], str) and r["reason"], "Invalid exit decision")
            _exit(dict(r, day=day), buy, settings, protected)
            trigger = r
        elif kind == "account_sell":
            check(trigger and r["qty"] == buy["qty"] and r["trigger"] == trigger["at"] and
                  r["reason"] == trigger["reason"], "Unmatched sale")
            # An overdue sale still occupies capital until the first later
            # executable full bid. Carry that cash but exclude the path from
            # the evidence component. Never accept an unlabelled late fill.
            delayed = t-trigger["at"] > 3
            check(r.get("delayed", False) is delayed, "Sale delay flag inconsistent")
            fee = _fill(r, trigger["at"], False, cash, marking=delayed)
            net = _booked(r["qty"]*r["price"] - fee/100 - debit/100)
            cash += net
            check(_paise(r["net"]) == net and _paise(r["cashAfter"]) == cash and cash >= 0,
                  "Sale cash does not reconcile")
            check(r["entry"] == buy["price"] and r["fill"] == buy["at"] and r["entryFee"] == buy["fee"] and
                  buy["at"] <= r["peakAt"] <= t and
                  _marked(buy, r["peakMark"], r["peakAt"]) == _paise(r["peakNet"]) >= net and
                  r["runner"] is (r["peakNet"] >= .2*buy["debit"]),
                  "Invalid peak return")
            counts["runners"] += int(r["runner"])
            incidents = r.get("interruptions", 0)
            check(type(incidents) is int and incidents >= 0 and
                  (incidents == 0 and r.get("interruptedAt") is None or
                   incidents and buy["at"] < r["interruptedAt"] <= t), "Invalid interruption record")
            counts["interruptions"] += incidents
            counts["delayedSales"] += int(delayed)
            affected = incidents or _interrupted(r["sourceAt"], t, interruptions)
            exclusion = "Delayed sale" if delayed else "Publication interruption" if affected else None
            if exclusion:
                reasons[exclusion] += 1
            trades.append(dict(key=r["key"], t_in=r["sourceAt"], t_out=t, origin=r["origin"], src=r["family"],
                               exclusion=exclusion,
                               reason=r["reason"], peak=r["peakNet"],
                               qty=r["qty"], fill_entry=buy["price"], fill_exit=r["price"],
                               fees_rs=(_paise(buy["fee"])+fee)/100, net_rs=net/100))
            signal = buy = trigger = None
        else:
            raise ValueError("Unknown event")
    check(not signal and final["holding"] is False and final["pending"] is False and
          final["invalid"] is False, "Account incomplete")
    s = _summary(trades)
    counts.update(trades=s["trades"], won=s["won"], lost=s["lost"], flat=s["trades"]-s["won"]-s["lost"])
    check(all(type(final[k]) is int and counts[k] == final[k] for k in
              ("trades", "won", "lost", "flat", "missed", "displaced", "runners")) and
          all(type(final.get(k, 0)) is int and counts[k] == final.get(k, 0)
              for k in ("interruptions", "delayedSales")) and
          _paise(final["cash"]) == cash and all(_paise(final[k]) == _paise(s[k]) for k in
                                                ("fees", "net", "drawdown")), "Closing totals differ")
    if book not in ("A0", "B"):
        expected = {"extra:"+str(e["id"]): e for e in eligible_signals}
        check(len(expected) == len(eligible_signals) and expected.keys() == extras.keys(),
              "Eligible entry coverage differs")
        for ident, e in expected.items():
            r = extras[ident]
            check(r["sourceAt"] == r["signal"] == e["signal"] and e["eligible"] is True and
                  all(r[k] == e[k] for k in ("key", "family", "rr", "strike", "expiry", "instrument")),
                  "Eligible entry differs from its decision")
    measured = [t for t in trades if not t["exclusion"]]
    malformed = final.get("malformed", 0)
    check(type(malformed) is int and malformed >= 0, "Invalid observation counter")
    return dict(s, missed=counts["missed"], displaced=counts["displaced"], exclusions=dict(reasons),
                interruptions=counts["interruptions"], delayedSales=counts["delayedSales"], malformed=malformed,
                measuredTrades=len(measured), excludedTrades=len(trades)-len(measured),
                measuredNet=sum(_paise(t["net_rs"]) for t in measured)/100,
                peakRunners=counts["runners"]), trades, sources


def _why(exc):
    return str(exc)[:100] if type(exc) is ValueError and str(exc) else "Invalid account evidence"


def validate_branch(rows, x, settings, eligible_signals, *, protected=False, interruptions=()):
    """Audit one independent branch. No variant feeds the official comparison."""
    try:
        check(len(x["books"]) == 1)
        s, _, sources = _audit(next(iter(x["books"])), rows, x, settings, eligible_signals,
                              protected=protected, interruptions=interruptions)
        check(not sources, "Unexpected official entry")
        return dict(s, valid=True, issues=[])
    except ERRORS as exc:
        return dict(valid=False, issues=[_why(exc)])


def _harm(base, trial):
    """Use source identities, never nearest timestamps, to find displaced or cut winners."""
    by_id = {(t["key"], t["t_in"]): t for t in trial if t["origin"] == "pair"}
    cut = lost = original = retained = 0
    for t in base:
        other = by_id.get((t["key"], t["t_in"]))
        if _runner(t):
            old, new = _paise(t["net_rs"]), _paise(other["net_rs"]) if other else 0
            original += old
            retained += new
            cut += int(not other or new*100 < old*MIN_RUNNER_EACH)
        if t["net_rs"] >= 0 and other and other["net_rs"] < 0:
            lost += 1
    return dict(cut=cut, newLoss=lost, runnerBaseline=original/100, runnerRetained=retained/100)


def _changes(base, trades):
    """Exact net bridge. A shared trade includes any changed size, costs and fills."""
    remaining = {(t["key"], t["t_in"]): t for t in base}
    extra = omitted = protected = shared = triggers = reversals = 0
    for t in trades:
        profit = _paise(t["net_rs"])
        if t["origin"] == "extra":
            extra += profit
            continue
        original = remaining.pop((t["key"],t["t_in"]), None)
        if not original:
            # A0 could not mirror this purchase. Retain the realized money,
            # but never classify this difference as protective-exit evidence.
            shared += profit
            continue
        difference = profit-_paise(original["net_rs"])
        if t["reason"] == "Protect profit":
            protected += difference
            triggers += 1
        else:
            shared += difference
        reversals += int(t["peak"] > 0 and profit < 0)
    omitted = -sum(_paise(t["net_rs"]) for t in remaining.values())
    check(extra+omitted+protected+shared ==
          sum(_paise(t["net_rs"]) for t in trades)-sum(_paise(t["net_rs"]) for t in base))
    return dict(extra=extra/100, omitted=omitted/100, protected=protected/100, other=shared/100,
                protectedSales=triggers, reversed=reversals)


def _ident(t):
    return t["key"], t["t_in"]


def _touch(t):
    return "touch" in (t["fill_in"], t["fill_out"])


def _unmeasured(lead, mirror, interruptions):
    reasons = {}
    for t in lead:
        key = _ident(t)
        if key not in mirror:
            reasons[key] = "Mirror missing"
        elif mirror[key]["exclusion"]:
            reasons[key] = mirror[key]["exclusion"]
        elif _interrupted(t["t_in"], t["t_out"], interruptions):
            reasons[key] = "Official window interrupted"
    return reasons


def _evidence(lead, mirror, path, own, excluded, ref):
    """Split one *booked* daily difference into disjoint execution evidence.

    Cash after an omitted trade is the real balance that funded later orders.
    Removing the omitted trade from the account would invent different lots.
    A touch or a gap downgrades its contribution in both comparisons while
    retaining downside and runner checks on every booked trade.
    """
    target = {_ident(t): t for t in path if t["origin"] == "pair"}
    misses = {(r["key"], r["sourceAt"]):r["reason"] for r in own
              if r["origin"] == "pair" and r["kind"] == "account_miss"}
    displaced = {(r["key"], r["sourceAt"]) for r in own if r["origin"] == "pair"
                 and r["kind"] == "account_displaced" and r["reason"] in ("Already occupied","Order pending")}
    counts, amounts, reasons = Counter(), Counter(), Counter()
    skipped = winners = forgone = avoided = 0

    def add(delta, cause, estimate=False):
        cat = "excluded" if cause else "touch" if estimate else "depth"
        counts[cat] += 1
        amounts[cat] += delta
        if cause:
            reasons[cause] += 1

    for t in lead:
        key = _ident(t)
        orig = t if ref == "A" else mirror.get(key)
        other = target.get(key)
        paid = _paise(orig["net_rs"]) if orig else 0
        made = _paise(other["net_rs"]) if other else 0
        why = excluded.get(key) or misses.get(key) or (other and other["exclusion"])
        add(made-paid, why, _touch(t))
        if key in displaced:
            skipped += paid
            winners += int(paid>0)
            forgone += max(0, paid)
            avoided += max(0, -paid)
    for t in path:
        if t["origin"] == "extra":
            add(_paise(t["net_rs"]), t["exclusion"])
    return dict(depthDelta=amounts["depth"]/100, touchDelta=amounts["touch"]/100,
                excludedDelta=amounts["excluded"]/100, depthTrades=counts["depth"],
                estimatedTrades=counts["touch"], excludedTrades=counts["excluded"],
                displacedCost=skipped/100, displacedWinners=winners,
                displacedProfit=forgone/100, displacedLoss=avoided/100,
                displacedSources=len(displaced), exclusionReasons=dict(reasons))


def _daily(day, rows, x, lead, settings, clean, decisions, pair_decisions, interruptions=()):
    values, paths, faults = {}, {}, {}
    excluded, source_times = {}, {}
    try:
        values["A"] = _official(day, lead, settings["start"])
        paths["A"] = lead
        check(clean is True, "Session or journal incomplete")
        _checkpoint(x, interruptions)
        check(x["day"] == day and set(x["books"]) == set(NAMES)-{"A"} and
              all(r["book"] in x["books"] for r in rows), "Unexpected account")
        pair = {(p["key"], p["sourceAt"]): p for p in pair_decisions}
        required = [(t["key"], t["t_in"], t["src"]) for t in lead if _ident(t) in pair]
        absent = [t for t in lead if _ident(t) not in pair]
        _unseen_sales(absent, x, interruptions)
        check(len(pair) == len(pair_decisions) == len(required) and
              all(type(pair[(key, at)]["allow"]) is bool for key, at, _ in required),
              "Pair decisions do not cover the official ledger")
        by_id = {(t["key"], t["t_in"]): t for t in lead}
        mirror = {}
        for k in ("A0", *TESTS):
            try:
                own = [r for r in rows if r["book"] == k]
                s, path, sources = _audit(k, own, x, settings, decisions, pair, protected=k in ("B", "D"),
                                          interruptions=interruptions)
                check(sources == required, "Source sequence differs from official")
                for r in own:
                    if r["origin"] != "pair":
                        continue
                    ident = r["key"], r["sourceAt"]
                    t = by_id[ident]
                    check(r["signal"] == source_times.setdefault(ident, r["signal"]) ==
                          pair[ident].get("signal", r["signal"]) and r["instrument"] == t.get("id", r["instrument"]),
                          "Source publication differs")
                    if r["kind"] == "account_trigger" and r["reason"] == "Source exit":
                        check(r["at"] >= (t.get("exit_trigger_t") or t["t_in"]), "Premature source exit")
                    if r["kind"] == "account_buy":
                        check(r["at"] <= t["t_out"], "Bought after source sale")
                if k == "A0":
                    mirror = {_ident(t): t for t in path}
                    excluded = _unmeasured(lead, mirror, interruptions)
                    s["missing"] = len(lead)-len(path)
                    s["drift"] = round(s["net"]-values["A"]["net"], 2)
                    for name,field in (("buyDrift","fill_entry"),("sellDrift","fill_exit")):
                        s[name] = round(sum((mirror[ident][field]-a[field])*a["qty"]
                                            for ident, a in by_id.items() if ident in mirror), 2)
                else:
                    s["harm"] = {a: _harm(paths[a], path) for a in ("A", "A0") if a in paths}
                    s["changes"] = {a: _changes(paths[a], path) for a in ("A", "A0") if a in paths}
                    s["evidence"] = {}
                    for ref in ("A","A0"):
                        if ref not in paths:
                            continue
                        e = _evidence(lead, mirror, path, own, excluded, ref)
                        check(sum(_paise(e[g]) for g in ("depthDelta","touchDelta","excludedDelta")) ==
                              _paise(s["net"])-_paise(values[ref]["net"]), "Daily attribution mismatch")
                        s["evidence"][ref] = e
                values[k] = s
                paths[k] = path
            except ERRORS as exc:
                faults[k] = _why(exc)
    except ERRORS as exc:
        faults["A" if not values else "session"] = _why(exc)
    return dict(values=values, faults=faults, interruptions=len(interruptions),
                excludedSources=len(excluded), exclusions=dict(Counter(excluded.values())))


def _totals(days, key, ref="A"):
    """Safety tests are evaluated against *both* benchmarks on identical dates."""
    policy = cycle.review_policy()
    target = [v[key] for v in days]
    base = [v[ref] for v in days]
    diffs = [round(t["net"]-b["net"], 2) for t, b in zip(target, base)]
    delta = round(sum(diffs), 2)
    without_best = round(delta-max(diffs), 2)
    p = cycle._sign_flip_pct(diffs)
    adjusted = min(1, p*len(TESTS)/100) if p is not None else None
    different = sum(d != 0 for d in diffs)
    turnover = sum(t["turnover"]-b["turnover"] for t, b in zip(target, base))
    stress = round(delta-policy["stress_gate_bps"]*turnover/10000, 2)

    def risk(rows):
        # Starting cash resets daily. Drawdown is the largest observed drop
        # from a closed cash peak *inside* one account day, as in the ledger.
        lost = sum(t["lost"] for t in rows)
        n = sum(t["trades"] for t in rows)
        return dict(lost=lost, lossRate=lost/n if n else None,
                    lossMoney=round(sum(t["lossMoney"] for t in rows), 2),
                    losingDays=sum(t["net"] < 0 for t in rows),
                    worstDay=min(t["net"] for t in rows), drawdown=max(t["drawdown"] for t in rows))

    stats = dict(net=round(sum(t["net"] for t in target), 2), trades=sum(t["trades"] for t in target),
                 fees=round(sum(t["fees"] for t in target), 2), runners=sum(t["runners"] for t in target),
                 runnerNet=round(sum(t["runnerNet"] for t in target), 2),
                 cutRunners=sum(t.get("harm", {}).get(ref, {}).get("cut", 0) for t in target),
                 newLoss=sum(t.get("harm", {}).get(ref, {}).get("newLoss", 0) for t in target),
                 missed=sum(t.get("missed", 0) for t in target), displaced=sum(t.get("displaced", 0) for t in target),
                 interruptions=sum(t.get("interruptions",0) for t in target),
                 delayedSales=sum(t.get("delayedSales",0) for t in target),
                 malformed=sum(t.get("malformed",0) for t in target),
                 delta=delta, withoutBest=without_best, stressed=stress, adjustedP=adjusted,
                 different=different, better=sum(d > 0 for d in diffs), worse=sum(d < 0 for d in diffs),
                 **risk(target))
    if key not in TESTS:
        if key == "A":
            stats["estimatedTrades"] = sum(t["estimated"] for t in target)
            stats["depthTrades"] = stats["trades"]-stats["estimatedTrades"]
        else:
            stats["missing"] = sum(t.get("missing",0) for t in target)
        return stats, []
    samples = [t["evidence"][ref] for t in target]
    complete = all(v["A"]["estimated"] <= e["estimatedTrades"] + e["excludedTrades"] and
                   _paise(d) == sum(_paise(e[k]) for k in ("depthDelta","touchDelta","excludedDelta"))
                   for v, e, d in zip(days, samples, diffs))
    depth = [e["depthDelta"] for e in samples if e["depthDelta"]]
    dp = p if depth == [d for d in diffs if d] else cycle._sign_flip_pct(depth)
    reasons = Counter()
    for e in samples:
        reasons.update(e["exclusionReasons"])
    stats.update(depthDifferent=len(depth),
                 depthAdjustedP=min(1, dp*len(TESTS)/100) if dp is not None else None,
                 depthWithoutBest=round(sum(depth)-max(depth, default=0), 2),
                 exclusionReasons=dict(reasons))
    for field in ("depthDelta","touchDelta","excludedDelta","depthTrades","estimatedTrades",
                  "excludedTrades","displacedCost","displacedWinners","displacedSources",
                  "displacedProfit","displacedLoss"):
        stats[field] = round(sum(e[field] for e in samples), 2)
    for field in ("runnerBaseline", "runnerRetained"):
        stats[field] = round(sum(t["harm"][ref][field] for t in target), 2)
    bridges = [t.get("changes", {}).get(ref) for t in target]
    if all(bridges):
        stats["changes"] = {k: round(sum(b[k] for b in bridges), 2) for k in bridges[0]}
    hurdles = [
        (different >= rounds.MIN_DIFFERENT, "Too few differing days"),
        (stats["better"] > stats["worse"], "No majority of better days"),
        (stats["net"] > 0, "No net profit"),
        (delta > 0 and delta >= different*policy["minimum_lead_rs"], "Insufficient net lead"),
        (without_best > 0, "Depends on the best day"),
        (stress > 0, "Lead fails turnover stress"),
        (adjusted is not None and adjusted <= policy["adjusted_gate_pct"]/100, "Weak adjusted paired evidence"),
        (complete and len(depth) >= policy["depth_different_needed"] and
         stats["depthDelta"] >= len(depth)*policy["minimum_lead_rs"] and stats["depthWithoutBest"] > 0
         and stats["depthAdjustedP"] is not None and stats["depthAdjustedP"] <= policy["adjusted_gate_pct"]/100,
         "Insufficient full-depth evidence"),
        (not stats["cutRunners"], "A runner was displaced or retained less than 95%"),
        (_paise(stats["runnerRetained"])*100 >= _paise(stats["runnerBaseline"])*MIN_RUNNER_TOTAL,
         "Less than 99% of matched runner money retained"),
        (not stats["newLoss"], "A non-loser became a loss"),
    ]
    risks = risk(base)
    for field, why in (("lost", "More losing trades"), ("lossMoney", "Higher losing rupees"),
                       ("losingDays", "More losing days"),
                       ("drawdown", "Larger drawdown"), ("worstDay", "Worse worst day")):
        hurdles.append((stats[field] >= risks[field] if field == "worstDay" else stats[field] <= risks[field], why))
    return stats, [why for ok, why in hurdles if not ok]


def _previous(day, count=1):
    """Calendar slots, independent of which days recorded evidence."""
    from apex import config
    cursor = date.fromisoformat(day)
    out = []
    for _ in range(count*4+30):
        cursor -= timedelta(days=1)
        if config.is_trading_day(cursor):
            out.append(cursor.isoformat())
            if len(out) == count:
                return out[::-1]
    raise ValueError("Trading calendar unavailable")


def _watch(past, day, adoptions):
    """Manual deployment ledger only. Report deterioration, never place a rollback."""
    watch = []
    for item in adoptions:
        if item.get("book") not in TESTS or item.get("since", "") > day:
            continue
        k, since = item["book"], item.get("since")
        row = dict(book=k, status="Unverified", sessions=0, reason="Deployment has no matched approval.")
        watch.append(row)
        try:
            _, after = cycle.window(day, register=[{"from": since, "sessions": BLOCK}])
            # Never replace the first twenty deployment sessions with a later,
            # better-looking window. The closing result is retained thereafter.
            if not after or after[0] != since:
                last = past.get(_previous(day)[0], {})
                carry = next((w for w in last.get("watch", []) if w.get("since") == since and w["book"] == k), None)
                if carry:
                    row.update(carry)
                continue
            approved = past[item["approved"]]
            check(approved["recommendation"] == k and approved["released"] and approved["day"] < since)
            check(re.fullmatch("[0-9a-f]{64}", item["version"]) and item["version"] != approved["version"])
            before = _previous(since, BLOCK)
            row.update(since=since, sessions=len(after))
            def trusted(d, version):
                rec = past.get(d, {})
                if rec.get("version") == version and rec.get("leadClean"):
                    return rec["today"]["values"]["A"]
            pre = [v for d in before if (v := trusted(d, approved["version"]))]
            post = [v for d in after if (v := trusted(d, item["version"]))]
            row.update(status="Watching", reason="Collecting verified post-deployment closes.")
            if len(pre) < rounds.MIN_CLEAN or len(post) != len(after):
                row.update(status="Check coverage", reason="Missing or changed versions around deployment.")
                continue
            alarm = []
            if min(r["net"] for r in post) < min(r["net"] for r in pre):
                alarm.append("worse daily loss")
            if max(r["drawdown"] for r in post) > max(r["drawdown"] for r in pre):
                alarm.append("larger drawdown")
            if len(post) >= rounds.MIN_CLEAN:
                for field, direction in (("net", 1), ("lost", -1), ("runners", 1)):
                    if direction*sum(r[field] for r in post)*len(pre) < direction*sum(r[field] for r in pre)*len(post):
                        alarm.append({"net":"lower net", "lost":"more losses", "runners":"fewer runners"}[field])
            if alarm:
                row.update(status="Review rollback", reason="Observed after change · " + ", ".join(alarm))
            elif len(post) == BLOCK:
                row.update(status="Reviewed", reason="No deterioration detected on these checks.")
        except ERRORS:
            pass
    return watch


def _paired_day(session):
    """Only a covered official account with a reconciled mirror can open discovery."""
    rec = session.get("today") or {}
    faults, values = rec.get("faults", {}), rec.get("values", {})
    version = session.get("version")
    return (session.get("leadClean") is True and isinstance(version, str)
            and bool(re.fullmatch("[0-9a-f]{64}", version))
            and not any(k in faults for k in ("A", "A0", "session"))
            and all(k in values for k in ("A", "A0")))


def evaluate(day, rows, x, lead, settings, prior, *, version, clean=True, adoptions=(),
             decisions=(), pairDecisions=(), interruptions=(), missingReason=None):
    """Consume already-sealed summaries, plus today's observer and official ledgers.

    Sessions are neither backfilled nor selected for profitability. The first
    successful block nominates one book for the next *entire* block. A failed
    confirmation cannot be substituted with a better-looking competitor.
    """
    _, dates = cycle.window(day, register=[{"from": FIRST, "sessions": BLOCK}])
    active = bool(dates and dates[-1] == day)
    released = active and len(dates) == BLOCK
    past, duplicates = {}, set()
    for rec in prior:
        if isinstance(rec, dict) and isinstance(rec.get("day"), str) and rec["day"] < day:
            if rec["day"] in past:
                duplicates.add(rec["day"])
            past[rec["day"]] = rec
    for d in duplicates:
        past.pop(d)
    # No observation on the last date must not erase 19 reconciled days.
    # Carry only the tested identity, never cash or an invented zero result.
    if missingReason is not None and version is None:
        version = next((past[d]["version"] for d in dates[:-1] if _paired_day(past.get(d, {}))), None)
    valid_version = isinstance(version, str) and bool(re.fullmatch("[0-9a-f]{64}", version))
    if missingReason is not None:
        clean = False
        today = dict(values={}, faults={"session":str(missingReason)[:140]}, interruptions=0,
                     excludedSources=0, exclusions={})
    else:
        today = _daily(day, rows, x, lead, settings, clean, decisions, pairDecisions, interruptions)
    result = dict(day=day, version=version if valid_version else None, today=today,
                  released=released, required=BLOCK, days=len(dates), sessions=len(dates),
                  leadClean=active and valid_version and clean is True and "A" in today["values"],
                  nomination=None, recommendation=None, issues=[], rows=[], books={})
    past[day] = result
    result["adoptions"] = [r for r in adoptions if not r.get("error")]
    if len(result["adoptions"]) != len(adoptions):
        result["issues"].append("Deployment register damaged or altered. Previous records retained.")
    result["watch"] = _watch(past, day, result["adoptions"])
    previous = past.get(_previous(dates[0])[0], {}) if dates else {}
    nominee = previous.get("nomination") if previous.get("released") else None
    if nominee not in TESTS:
        nominee = None
    phase = "confirmation" if nominee else "discovery"
    result.update(phase=phase if active else "pending", testing=nominee)
    if not active:
        result["issues"].append("Outside a scheduled comparison session.")
    sessions = [(d, past.get(d, {})) for d in dates]
    changed_registration = any("testing" in r and r["testing"] != nominee for _, r in sessions)
    if changed_registration:
        result["issues"].append("Confirmation registration unavailable or changed.")
    # Rejected opening dates consume their slots but cannot freeze the version.
    # Once frozen, even a failed date can reveal drift. Confirmation is frozen
    # from the previous nomination before its first scheduled date.
    start = 0 if nominee else next((i for i, (_, r) in enumerate(sessions) if _paired_day(r)), len(sessions))
    frozen = sessions[start:]
    baseline = previous.get("version") if nominee else (frozen[0][1]["version"] if frozen else None)
    drift = [d for d, r in frozen if r.get("version") and baseline != r["version"]]
    if drift:
        result["issues"].append("Frozen version changed on " + drift[0] + ". No recommendation.")
    result.update(baseline=baseline, dates=dates, changed=drift)
    common, missing = [], []
    for d, r in sessions:
        if not _paired_day(r) or not baseline or r.get("version") != baseline:
            missing.append(d)
            continue
        common.append((d, r["today"]))
    result.update(clean=len(common), comparable=active and day not in missing and not today["faults"],
                  excluded=missing, interruptions=today["interruptions"],
                  excludedSources=today["excludedSources"], counted=active and day not in missing)
    if missing:
        result["issues"].append(f"{len(missing)} scheduled session(s) lack a verified matching pair.")
    for k, why in today["faults"].items():
        result["issues"].append(k+" · "+why)
    remaining = BLOCK-len(dates)
    possible = len(common)+remaining
    eligible = (nominee,) if nominee else TESTS
    # Coverage and version feasibility only. Never expose account rankings,
    # return signs, or preliminary hypothesis tests while the block is open.
    subsets = {k: [(d, r["values"]) for d, r in common if k in r["values"] and k not in r["faults"]]
               for k in NAMES}
    depth_needed = cycle.review_policy()["depth_different_needed"]
    progress, possible_by_book = {}, {}
    for k in TESTS:
        subset = subsets[k]
        progress[k] = {"required": depth_needed}
        possible_by_book[k] = len(subset) == len(common)
        for reference in ("A","A0"):
            differing = depth = 0
            for _, values in subset:
                row = values[k]
                differing += int(row["net"] != values[reference]["net"])
                depth += int(bool(row.get("evidence", {}).get(reference, {}).get("depthDelta")))
            # Descriptive pace includes missed dates. It never affects eligibility.
            progress[k][reference] = dict(dates=depth, projected=round(depth*BLOCK/len(dates), 1) if subset else None)
            if differing + remaining < rounds.MIN_DIFFERENT or depth + remaining < depth_needed:
                possible_by_book[k] = False

    coverage = any(possible_by_book[k] for k in eligible)
    result["canPass"] = bool(active and not drift and not changed_registration and
                             possible >= rounds.MIN_CLEAN and coverage)
    if possible < rounds.MIN_CLEAN:
        result["issues"].append("Too few scheduled sessions remain for 15 clean dates.")
    elif active and not coverage:
        result["issues"].append("Incomplete accounts or too few dates left for eight fully evidenced differences.")
    passed = []
    for k in NAMES:
        subset = subsets[k]
        book = dict(days=len(subset), issues=[], status="Collecting")
        if k in TESTS:
            book["depthProgress"] = progress[k]
        result["books"][k] = book
        if len(subset) < len(common):
            book["issues"].append("Incomplete on a matching date.")
        if day not in missing and k in today["faults"]:
            book["issues"].append(today["faults"][k])
        if not released:
            if book["issues"]:
                book["status"] = "Check evidence"
            continue
        if len(subset) < rounds.MIN_CLEAN:
            book["issues"].append("Fewer than 15 clean dates.")
        if drift or not valid_version:
            book["issues"].append("No single frozen version.")
        if changed_registration:
            book["issues"].append("No consistent registration.")
        if subset:
            values = [v for _, v in subset]
            book["totals"], notes = _totals(values, k)
            if k in TESTS:
                book["mirror"], other = _totals(values, k, "A0")
                book["issues"].extend("A · "+note for note in notes)
                book["issues"].extend("A0 · "+note for note in other)
            if k == "A0":
                for field in ("buyDrift", "sellDrift"):
                    book["totals"][field] = round(sum(v["A0"][field] for v in values), 2)
        if k not in TESTS:
            book["status"] = "Reference" if not book["issues"] else "Incomplete"
        elif nominee and nominee != k:
            book["status"] = "Not registered"
        elif book["issues"]:
            book["status"] = "Did not qualify"
        else:
            book["status"] = "Passed"
            passed.append(k)

    if nominee and nominee in passed:
        result["recommendation"] = nominee
        status = "Owner review"
        decision = f"{nominee} passed two consecutive, non-overlapping blocks."
        followup = "Review fills and approve or decline manually. No account has changed."
    elif passed:
        # Prefer the largest smaller lead, excluding the best day, versus
        # both references. Ties keep the prospectively listed B, C, D order.
        def criterion(k):
            b = result["books"][k]
            return min(b["totals"]["withoutBest"], b["mirror"]["withoutBest"])
        chosen = result["nomination"] = max(passed, key=criterion)
        status = "Confirmation registered"
        decision = f"{chosen} qualified for a fresh 20-session comparison."
        followup = f"Only {chosen} can qualify next block. Keep the same frozen version."
    elif released:
        status = "No change"
        decision = "Confirmation failed." if nominee else "No account met all requirements."
        followup = "Start a fresh comparison on the next scheduled session."
    else:
        status = "Collecting" if active else "Pending"
        decision = (f"Only {nominee} can confirm this block." if nominee else
                    "No ranking before all 20 scheduled dates have elapsed.")
        followup = ("This block can no longer qualify. Keep every scheduled date."
                    if not result["canPass"] else
                    "Require a lead after costs over the official and same-clock pair.")
    if released:
        result["canPass"] = bool(passed)
    result.update(status=status, decision=decision, followup=followup)
    for k, book in result["books"].items():
        detail = book["issues"][0] if book["issues"] else (
            "Closed block" if released else "Results sealed until the block closes")
        result["rows"].append(dict(id=k, name=NAMES[k], status=book["status"], days=book["days"], detail=detail))
    return result


def public(accounts):
    """Allow-list the dashboard. Never copy daily cash paths or unreleased figures."""
    result = {k: accounts[k] for k in (
        "day", "status", "days", "sessions", "phase", "required", "clean", "comparable", "released",
        "canPass", "counted", "interruptions", "excludedSources",
        "issues", "rows", "testing", "nomination", "recommendation", "decision", "followup", "watch")}
    keys = ["status", "issues", "days"]
    if accounts["released"]:
        keys.extend(("totals", "mirror"))
    result["books"] = {k: {field: b[field] for field in keys if field in b} for k, b in accounts["books"].items()}
    for k in TESTS:
        p = accounts["books"].get(k, {}).get("depthProgress")
        if p:
            progress = {"required": p["required"]}
            for ref in ("A", "A0"):
                progress[ref] = {field: p[ref][field] for field in ("dates", "projected")}
            result["books"][k]["depthProgress"] = progress
    return result
