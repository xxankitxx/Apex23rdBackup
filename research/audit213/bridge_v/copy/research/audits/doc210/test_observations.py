"""Synthetic observations only. No engine, data files or external clock."""

from types import SimpleNamespace
import unittest

from research.audits.doc210.observations import Evidence


START_MS = 1_700_000_000_123
FIVE_S = 5_000_000_000
FUT = "NIFTY|FUT"
CALL = "NIFTY|OPT|2030-01-01|23000|CE"
PUT = "NIFTY|OPT|2030-01-01|23000|PE"
OTHER = "NIFTY|OPT|2030-01-08|23000|CE"


def registry():
    return SimpleNamespace(day="A", reg_version=1, fut_id=0, key={FUT: 0, CALL: 1, PUT: 2})


def snapshot(ms):
    """Weak call, failed put thrust, and a flat premium on the put."""
    stamp = (START_MS + ms) * 1_000_000
    future = 100 if ms in (0, 60_000) else 98
    bid = 10 if ms == 0 else 8
    return dict(now_s=(START_MS + ms) / 1000, fut=200, fut_mid=201,
                entry_snap=dict(recv_ns=[stamp] * 3, ltp=[future, 9, 10],
                                bid=[200, bid, 10], ask=[202, bid + 1, 11]))


def capture(change=None, times=range(0, 60_001, 3000)):
    evidence, reg = Evidence(), registry()
    for ms in times:
        ctx = snapshot(ms)
        if change:
            change(ms, reg, ctx)
        evidence.observe(reg, ctx)
        # Any arrays shared with the caller would now give a different decision.
        if ctx.get("entry_snap"):
            for column in ctx["entry_snap"].values():
                column[:] = [0] * len(column)
    return evidence


class Observations(unittest.TestCase):
    def check(self, ev, expected, book="fade60", key=CALL, right="CE", ms=60_000, signal=None):
        trigger = (START_MS + ms) / 1000
        self.assertEqual(ev.veto(book, "fixture", trigger, key, right, signal, fire_id=0),
                         expected == "veto")
        event = ev.events[-1]
        self.assertEqual(event["decision"], expected)
        self.assertEqual((event["trigger"], event["source"], event["fire_id"]), (trigger, "fixture", 0))
        return event

    def test_raw_prices_and_copied_arrays_at_exact_millisecond(self):
        ev = capture(times=range(0, 60_001, 100))
        self.assertEqual(len(ev.frames), 601)
        self.assertEqual(next(iter(ev.frames)), START_MS * 1_000_000)
        event = self.check(ev, "veto")
        self.assertEqual(event["futures"], (100, 98, 100))
        self.assertEqual(event["quotes"], ((10, 11), (8, 9), (8, 9)))
        self.check(ev, "veto", "conductor_p4", PUT, "PE")
        self.check(ev, "allow", key=PUT, right="PE")
        ev.observe(registry(), snapshot(60_100))
        self.assertNotIn(START_MS * 1_000_000, ev.frames)
        shifted = self.check(ev, "allow", ms=60_100)
        self.assertEqual(shifted["futures"], (98, 98, 98))

    def test_option_at_row_zero_and_futures_elsewhere(self):
        def swap(ms, reg, ctx):
            reg.fut_id = reg.key[FUT] = 1
            reg.key[CALL] = 0
            for values in ctx["entry_snap"].values():
                values[0], values[1] = values[1], values[0]

        self.check(capture(swap), "veto")

    def test_ages_measured_against_each_observation(self):
        for at in (0, 30_000, 60_000):
            for row in (0, 1):
                for age in (FIVE_S, FIVE_S + 1, -1):
                    with self.subTest(at=at, row=row, age=age):
                        def adjust(ms, reg, ctx):
                            if ms == at:
                                ctx["entry_snap"]["recv_ns"][row] -= age

                        ev = capture(adjust)
                        event = self.check(ev, "veto" if age == FIVE_S else "unknown")
                        if age != FIVE_S:
                            column = "quotes" if row else "futures"
                            self.assertIsNone(event[column][at // 30_000])

    def test_missing_endpoint_never_moves_to_a_later_frame_or_fill(self):
        for at in (0, 30_000):
            times = [t + 1 if t == at else t for t in range(0, 60_001, 3000)]
            event = self.check(capture(times=times), "unknown")
            self.assertIsNone(event["futures"][at // 30_000])
        ev = capture()
        self.check(ev, "unknown", ms=60_001)
        ev.observe(registry(), snapshot(60_001))
        self.check(ev, "unknown", ms=60_000)

    def test_registry_change_day_and_clock_discontinuities_reset_history(self):
        for field, value in (("reg_version", 2), ("day", "B"), ("fut_id", 2)):
            ev, reg = capture(), registry()
            setattr(reg, field, value)
            reg.key = {FUT: reg.fut_id, OTHER: 1}
            ev.observe(reg, snapshot(60_100))
            self.assertEqual(len(ev.frames), 1)
            self.assertNotIn(CALL, ev.keys)
            self.assertIn(OTHER, ev.keys)
        for ms in (59_999, 65_001):
            ev = capture()
            ev.observe(registry(), snapshot(ms))
            self.assertEqual(len(ev.frames), 1)
        self.check(capture(times=range(0, 60_001, 5000)), "veto")

    def test_duplicate_poll_replaces_just_one_instant(self):
        ev = capture()
        length = len(ev.frames)
        ev.observe(registry(), snapshot(60_000))
        self.check(ev, "veto")
        newer = snapshot(60_000)
        newer["entry_snap"]["bid"][1] = 9
        ev.observe(registry(), newer)
        self.check(ev, "allow")
        self.assertEqual(len(ev.frames), length)

    def test_unavailable_tick_breaks_history_even_between_sampling_times(self):
        for patch in (dict(blackout={"on": True}), dict(risk_only=True), dict(entry_snap=None)):
            def interrupt(ms, reg, ctx):
                if ms == 15_000:
                    ctx.update(patch)

            self.check(capture(interrupt), "unknown")

    def test_stale_or_invalid_market_never_uses_a_fallback(self):
        for field, row, value in (("ltp", 0, 0), ("ltp", 0, float("nan")), ("ltp", 0, float("inf")),
                                  ("ltp", 0, True), ("ltp", 0, None), ("bid", 1, None),
                                  ("recv_ns", 0, None), ("recv_ns", 1, float("inf")),
                                  ("recv_ns", 0, 0), ("recv_ns", 1, 0), ("bid", 1, 0),
                                  ("bid", 1, float("nan")), ("ask", 1, float("inf")), ("ask", 1, 7)):
            with self.subTest(field=field, row=row, value=value):
                def corrupt(ms, reg, ctx):
                    if ms == 30_000:
                        ctx["entry_snap"][field][row] = value

                self.check(capture(corrupt), "unknown")

    def test_invalid_rows_and_spot_substitution(self):
        for row in (None, -1, True, 3):
            def invalid(ms, reg, ctx):
                reg.key[CALL] = row

            self.check(capture(invalid), "unknown")

        def spot_only(ms, reg, ctx):
            reg.key["NIFTY|SPOT"] = reg.key.pop(FUT, 0)

        self.check(capture(spot_only), "unknown")

    def test_contract_identity_and_trigger_metadata(self):
        ev = capture()
        self.check(ev, "unknown", key=OTHER)
        for bad in (PUT, None, "BANKNIFTY|OPT|2030-01-01|23000|CE"):
            self.check(ev, "unknown", key=bad)
            self.check(ev, "unknown", "conductor_rg", bad, signal={"regime": "BREAKOUT", "regime_dir": -1})
        trend = self.check(Evidence(), "veto", "conductor_rg", signal={"regime": "BREAKOUT", "regime_dir": -1})
        self.assertIsNone(trend["futures"])
        self.assertIsNone(trend["quotes"])
        self.check(ev, "unknown", "conductor_rg", signal="invalid")
