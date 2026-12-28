"""Audit 213 (worker), question 5: rules T, R, D against docs/210 section 2, worked by hand; unknown keeps the
original decision; fees charged once. Private data dir, no engine, no feed."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
for k in list(os.environ):
    if k.startswith("APEX_") and k != "APEX_PORT":
        del os.environ[k]
priv = HERE / "doc210" / "rules"
os.environ.update(APEX_DATA=str(priv), APEX_RESEARCH=str(priv / "research"), APEX_FAST="1")
sys.path.insert(0, r"D:\ApexOptions"); os.chdir(r"D:\ApexOptions")
from research.audits.doc210.rules import decide, PROFILES
from collections import Counter

bad = []
def want(label, got, expected):
    ok = got == expected
    print(("ok   " if ok else "FAIL ") + f"{label}: {got} (by hand: {expected})")
    if not ok:
        bad.append(label)

T, R, D = "failed_thrust", "unconfirmed_recovery", "trend_conflict"
print(Counter(PROFILES.values()))
# T: decline when d(F1-F0) > 0 and d(F2-F0) <= 0
want("T1 call 25000>25010>25000", decide(T, 1, (25000, 25010, 25000)), "veto")
want("T2 call 25000>25010>25001", decide(T, 1, (25000, 25010, 25001)), "allow")
want("T3 put  25000>24990>25000", decide(T, -1, (25000, 24990, 25000)), "veto")
want("T4 put  25000>24990>24999", decide(T, -1, (25000, 24990, 24999)), "allow")
want("T5 call 25000>24990>24980 (never favourable)", decide(T, 1, (25000, 24990, 24980)), "allow")
want("T6 call 25000>25010>24990 (fell through)", decide(T, 1, (25000, 25010, 24990)), "veto")
# R: only when d(F1-F0) < 0 and B1 < B0, require d(F2-F1) > 0 and B2 >= A1. quotes are (bid, ask) at -60, -30, 0
want("R1 call weak, futures turn, bid 99 = prior ask 99", decide(R, 1, (25000, 24990, 24995), ((100, 101), (98, 99), (99, 100))), "allow")
want("R2 call weak, futures turn, bid 98.95 < prior ask 99", decide(R, 1, (25000, 24990, 24995), ((100, 101), (98, 99), (98.95, 100))), "veto")
want("R3 put weak, futures turn, bid 100.95 < prior ask 101 (doc example)", decide(R, -1, (25000, 25010, 25005), ((102, 103), (100, 101), (100.95, 102))), "veto")
want("R4 put weak, futures turn, bid 101 = prior ask 101", decide(R, -1, (25000, 25010, 25005), ((102, 103), (100, 101), (101, 102))), "allow")
want("R5 call futures fell, bid not lower: rule does not apply", decide(R, 1, (25000, 24990, 24980), ((100, 101), (100, 101), (90, 91))), "allow")
want("R6 call weak, bid covers prior ask, futures did not turn", decide(R, 1, (25000, 24990, 24990), ((100, 101), (98, 99), (99.5, 100))), "veto")
# D: decline only on DIRECTIONAL or BREAKOUT with direction exactly -d
want("D1 call DIRECTIONAL dir -1", decide(D, 1, regime="DIRECTIONAL", regime_dir=-1), "veto")
want("D2 call BREAKOUT dir +1", decide(D, 1, regime="BREAKOUT", regime_dir=1), "allow")
want("D3 put BREAKOUT dir +1", decide(D, -1, regime="BREAKOUT", regime_dir=1), "veto")
want("D4 call RANGE dir -1", decide(D, 1, regime="RANGE", regime_dir=-1), "allow")
want("D5 put DIRECTIONAL dir 0", decide(D, -1, regime="DIRECTIONAL", regime_dir=0), "allow")
# unknown input
want("U1 T missing -30 s price", decide(T, 1, (25000, None, 25000)), "unknown")
want("U2 R missing current quote", decide(R, 1, (25000, 24990, 24995), ((100, 101), (98, 99), None)), "unknown")
want("U3 D regime None", decide(D, 1, regime=None, regime_dir=-1), "unknown")
want("U4 D direction None", decide(D, 1, regime="BREAKOUT", regime_dir=None), "unknown")

# unknown keeps the original decision: veto() must answer False
from research.audits.doc210.observations import Evidence
from research.audits.doc210.live_evidence import LiveEvidence
for cls in (Evidence, LiveEvidence):
    for book in ("conductor_alt", "fade60", "conductor_four"):
        ev = cls()
        refused = ev.veto(book, book, 1.0, "NIFTY|OPT|2026-12-29|25000|CE", "CE", None)
        want(f"U5 {cls.__name__}.veto {book} with no history / no regime", (refused, ev.events[-1]["decision"]), (False, "unknown"))

# fees once. Gross signal book priced by the ledger at the touch: buy at ask 100, sell at bid 110.
from apex import config
from apex.engine import paper
from research.audits.doc210.net import NetLedger
from research.audits.doc210.test_net import frame, signal, DAY, NOW, KEY
def fee(q, value, buy):                      # the formula of apex/engine/summit_entry.fees, written out again
    return 1.18 * (20 * config.slices(q, DAY) + value * .0003563) + value * (.00003 if buy else .0015)
book, cash = paper.Book("signal", {}, DAY), NetLedger(DAY)
book.pos = signal()
cash.update(book, frame(bid=99., ask=100.))
book.trades.append(dict(book.pos, t_out=NOW + 1, exit=110.)); book.pos = None
cash.update(book, frame(NOW + 1, bid=110., ask=111.))
t = cash.trades[0]
q = t["qty"]
by_hand_fees = round(round(fee(q, q * 100., True), 2) + fee(q, q * 110., False), 2)
by_hand_net = round(q * (110. - 100.) - (round(fee(q, q * 100., True), 2) + fee(q, q * 110., False)), 2)
print("gross book through NetLedger:", dict(qty=q, fill_entry=t["fill_entry"], fill_exit=t["fill_exit"], fees_rs=t["fees_rs"], net_rs=t["net_rs"]))
want("F1 signal-book fees = one buy fee + one sell fee", t["fees_rs"], by_hand_fees)
want("F2 signal-book net = qty x 10 - fees", t["net_rs"], by_hand_net)
want("F3 not doubled", t["fees_rs"] < 1.5 * by_hand_fees and round(q * 10. - t["net_rs"], 2) == t["fees_rs"], True)
# Account (conductor) trade: the account already charged itself; the ledger must report the same money, not less.
from types import SimpleNamespace
from apex.engine import conductor
acct, cash2 = paper.Book("test", {"conductor": True}, DAY), NetLedger(DAY)
ctx = frame()
conductor.Conductor._open(SimpleNamespace(name="test", day=DAY), acct, signal(), ctx, {"book": "signal"})
tr = paper.close_trade(acct, ctx, 101., "fixture", ctx["by_key"][KEY])
cash2.update(acct, ctx)
s = cash2.summary()
print("account trade:", dict(qty=tr["qty"], fill_entry=tr.get("fill_entry"), fill_exit=tr.get("fill_exit"), fees_rs=tr["fees_rs"], net_rs=tr["net_rs"]), "ledger:", dict(net=s["net"], fees=s["fees"]))
hand = round(round(fee(tr["qty"], tr["qty"] * tr["fill_entry"], True), 2) + fee(tr["qty"], tr["qty"] * tr["fill_exit"], False), 2)
want("F4 account fees in the trade = one buy + one sell", tr["fees_rs"], hand)
want("F5 ledger shows the account's own net and fees", (s["net"], s["fees"]), (tr["net_rs"], tr["fees_rs"]))
print("FAILED:" if bad else "ALL AS WORKED BY HAND", bad)
