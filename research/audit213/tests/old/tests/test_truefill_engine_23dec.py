"""23 Dec (docs/179 F-01): the order-book fill inside the WHOLE engine. A source book's trigger is taken by the live
account, which books its own price and quantity; the source book's own trade is untouched; the account's position
survives a save and reload; when the source leaves, the account's capital moves by its own result after charges."""
import json

import pytest

from apex import config
from apex.engine import paper, truefill
from apex.engine import summit as S

DAY, EXP = "2026-12-23", "2026-12-29"


@pytest.fixture(autouse=True)
def _all_rules_on(monkeypatch):
    monkeypatch.setattr(config, "SUMMIT_RULES_OFF", {})


def test_account_takes_a_source_trigger_at_its_own_price_and_pays_charges(monkeypatch):
    from tests import test_wp2
    monkeypatch.setattr(test_wp2, "EXP", EXP)
    rig = test_wp2.Rig("tf23", DAY)
    try:
        rig.warm(25240.0)
        eng = rig.eng
        key = f"NIFTY|OPT|{EXP}|25200|CE"
        src, acc = eng.books[S.BRK], eng.books["conductor"]
        paper.request_entry(src, eng.ctx, eng.ctx["by_key"][key], "NOISE brk")
        eng._conductor_step(eng.ctx)
        assert acc.ctl["owner"]["book"] == S.BRK
        for _ in range(60):                                    # the source fills on its first print after the trigger
            rig.step(25240.0, 1)
            if acc.pos is not None:
                break
        assert src.pos is not None and acc.pos is not None, (src.blocked, acc.blocked, eng.conductor.reason)
        held = acc.pos
        assert held["true_fill"] is True and held["fill_in"] in (truefill.SWEEP, truefill.TOUCH, truefill.LTP)
        assert held["entry"] == src.pos["entry"] and "true_fill" not in src.pos       # rules read the source's price
        assert held["qty"] % config.LOT_SIZE == 0 and held["buy_fee"] > 0
        assert held["qty"] * held["fill_entry"] + held["buy_fee"] <= config.START_CAPITAL + 1e-6
        if held["fill_in"] != truefill.LTP:                    # a quoted price is never under the bid
            assert held["fill_entry"] >= eng.ctx["by_key"][key]["bid"]
        # a restart: the saved account position carries its own fill
        again = paper.Book.from_json(json.loads(json.dumps(acc.to_json()))).pos
        assert again["true_fill"] is True and again["fill_entry"] == held["fill_entry"] and again["buy_fee"] == held["buy_fee"]
        # the source leaves: the account follows at its own price, after charges
        o = eng.ctx["by_key"][key]
        paper.close_trade(src, eng.ctx, float(o["ltp"]), "TEST source exit", o)
        eng._conductor_step(eng.ctx)
        assert acc.pos is None and len(acc.trades) == 1
        t = acc.trades[0]
        assert t["true_fill"] and t["fill_out"] in (truefill.SWEEP, truefill.TOUCH, truefill.LTP)
        assert t["net_rs"] == pytest.approx((t["fill_exit"] - t["fill_entry"]) * t["qty"] - t["fees_rs"], abs=.02)
        assert t["fees_rs"] > held["buy_fee"] and t["exit"] == src.trades[-1]["exit"]
        assert t["pnl_rs"] == round((t["exit"] - t["entry"]) * t["qty"], 2)         # the rules' figure, unchanged
        assert acc.capital == pytest.approx(config.START_CAPITAL + t["net_rs"])
        assert src.trades[-1]["pnl_rs"] == round((src.trades[-1]["exit"] - src.trades[-1]["entry"]) * src.trades[-1]["qty"], 2)
        rig.step(25240.0, 20)                                  # the engine runs on, publishing the account row
        assert not eng.guard.on
        # docs/184 (183 C-02): inside the whole engine the account's own result is published BESIDE the rule figures
        from apex import engine_main
        exits = [e for e in eng.events if e["k"] in ("EXIT", "COND-EXIT") and "TEST source exit" in e["x"]]
        assert len(exits) == 1, [e["x"] for e in eng.events][:6]
        basis = paper.fill_basis(t)
        assert f"account after charges ₹{t['net_rs']:+,.2f}" in exits[0]["x"] and basis["text"] in exits[0]["x"]
        assert "(rule price, before charges)" in exits[0]["x"] and "order-book prices" not in exits[0]["x"]
        assert ("estimated" in exits[0]["x"]) is basis["estimated"]
        entries = [e for e in eng.events if e["k"] in ("ENTRY", "COND-ENTRY") and "account paid" in e["x"]]
        assert len(entries) == 1 and f"account paid {held['fill_entry']:.2f}" in entries[0]["x"]
        a = acc.stats()["acct"]
        assert (a["trades"], a["wins"] + a["losses"] + a["flat"]) == (1, 1) and a["net_rs"] == t["net_rs"]
        assert a["reconciled"] is True and a["ref_rs"] == t["pnl_rs"] and (a["wins"] == 1) is (t["net_rs"] > 0)
        legacy = acc.stats()
        assert legacy["wins"] == (1 if t["pnl_pts"] > 0 else 0) and legacy["pnl_rs"] == round(t["pnl_rs"], 0)
        row = engine_main.account_basis(acc, True)
        assert row["basis"] == ("net_estimated" if basis["estimated"] else "net_order_book") and row["acct"] == a
        print("FILL", held["fill_in"], held["fill_entry"], held["entry"], t["fill_out"], t["fill_exit"], t["exit"], t["fees_rs"], t["net_rs"])
    finally:
        rig.close()
