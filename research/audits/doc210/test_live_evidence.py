"""In-memory checks of the live sampling clock. No engine, files or feed."""

from types import SimpleNamespace
import unittest

from research.audits.doc210.live_evidence import LiveEvidence, TOLERANCE_NS
from research.audits.doc210.observations import Evidence, MAX_FRAMES, SECOND


FUT = "NIFTY|FUT"
CALL = "NIFTY|OPT|2030-01-01|23000|CE"
NEW_CALL = "NIFTY|OPT|2030-01-01|23050|CE"
MS = SECOND // 1000
START = 1_700_000_000 * SECOND + 123_456_789
MID, END = 30 * SECOND, 60 * SECOND


def inputs(at):
    stamp = START + at
    future = 98 if abs(at - MID) < SECOND else 100
    bid = 10 if at < SECOND else 8
    return dict(now_ns=stamp, now_s=stamp / SECOND, entry_snap=dict(
        recv_ns=[stamp, stamp], ltp=[future, 9], bid=[200, bid], ask=[202, bid + 1]))


def collect(first=-140 * MS, middle=MID - 65 * MS, extra=(), edit=None, evidence=None):
    ev = evidence or LiveEvidence()
    reg = SimpleNamespace(day="A", reg_version=1, fut_id=0, key={FUT: 0, CALL: 1})
    steps = [first, middle, END, *extra, *(s * SECOND for s in range(3, 60, 3) if s != 30)]
    for step in sorted(steps):
        ctx = inputs(step)
        if edit:
            edit(step, reg, ctx)
        ev.observe(reg, ctx)
        if ctx.get("entry_snap"):
            ctx["entry_snap"]["bid"][1] = 0
    return ev


class LiveSamples(unittest.TestCase):
    def decision(self, ev, expected, book="fade60", now_s=None):
        if now_s is None:
            now_s = inputs(END)["now_s"]
        self.assertEqual(ev.veto(book, "source", now_s, CALL, "CE"), expected == "veto")
        self.assertEqual(ev.events[-1]["decision"], expected)
        return ev.events[-1]

    def test_jitter_uses_latest_predecessor_even_when_later_observation_is_closer(self):
        def corrupt(step, reg, ctx):
            if step in (-200 * MS, 1, MID + 1):
                ctx["entry_snap"]["ltp"][0] = 150
                ctx["entry_snap"]["bid"][1] = 0

        ev = collect(extra=(-200 * MS, 1, MID + 1), edit=corrupt)
        event = self.decision(ev, "veto")
        self.assertEqual(event["sample_lag_ns"], (140 * MS, 65 * MS, 0))
        self.assertEqual(event["futures"], (100, 98, 100))
        self.assertEqual(event["quotes"], ((10, 11), (8, 9), (8, 9)))
        self.decision(ev, "allow", "conductor_p4")

    def test_boundary_and_missing_or_future_samples(self):
        self.decision(collect(first=-TOLERANCE_NS, middle=MID - TOLERANCE_NS), "veto")
        for lag in (TOLERANCE_NS + 1, -1):
            for idx, args in enumerate((dict(first=-lag), dict(middle=MID - lag))):
                with self.subTest(lag=lag, idx=idx):
                    event = self.decision(collect(**args), "unknown")
                    self.assertIsNone(event["sample_lag_ns"][idx])
                    self.assertIsNone(event["futures"][idx])

    def test_thrust_ignores_bad_option_quotes_and_trend_needs_no_history(self):
        def edit(step, reg, ctx):
            ctx["entry_snap"]["bid"][1] = 0
            if step == MID - 65 * MS:
                ctx["entry_snap"]["ltp"][0] = 102

        event = self.decision(collect(edit=edit), "veto", "conductor_p4")
        self.assertEqual(event["futures"], (100, 102, 100))
        self.assertIsNone(event["quotes"])
        ev = LiveEvidence()
        self.assertTrue(ev.veto("n01_ctl_flow", "source", inputs(END)["now_s"], CALL, "CE",
                                {"regime": "DIRECTIONAL", "regime_dir": -1}))
        self.assertNotIn("sample_lag_ns", ev.events[-1])

    def test_five_second_age_limit_is_at_target_for_both_rows(self):
        for row in (0, 1):
            for extra in (0, 1):
                with self.subTest(row=row, extra=extra):
                    def edit(step, reg, ctx):
                        if step == MID - 65 * MS:
                            ctx["entry_snap"]["recv_ns"][row] = START + MID - 5 * SECOND - extra

                    event = self.decision(collect(edit=edit), "unknown" if extra else "veto")
                    if extra:
                        self.assertIsNone(event["quotes" if row else "futures"][1])

    def test_bad_latest_sample_never_backfills_and_never_accepts_future_receipts(self):
        for row in (0, 1):
            for step_at in (MID - 65 * MS, END):
                with self.subTest(row=row, step_at=step_at):
                    def edit(step, reg, ctx):
                        if step == step_at:
                            ctx["entry_snap"]["recv_ns"][row] += 1

                    ev = collect(extra=(step_at - 10 * MS,), edit=edit)
                    self.decision(ev, "unknown")

    def test_float_only_clock_does_not_merge_submillisecond_samples(self):
        def floats(step, reg, ctx):
            del ctx["now_ns"]
            ctx["now_s"] = 1_700_000_000 + 1 / 8192 + step / SECOND
            ctx["entry_snap"]["recv_ns"] = [1_700_000_000 * SECOND + step] * 2

        trigger = 1_700_000_060 + 1 / 8192
        ev = collect(first=-100_000, middle=MID - 50_000, edit=floats)
        self.decision(ev, "veto", now_s=trigger)
        self.decision(ev, "unknown", now_s=trigger - 1 / 32768)
        self.decision(collect(first=100_000, edit=floats), "unknown", now_s=trigger)

    def test_discontinuities_clear_even_valid_predecessors(self):
        for patch in (dict(risk_only=True), dict(blackout={"on": True}), dict(entry_snap=None),
                      dict(now_ns=START), dict(now_ns=START + 19 * SECOND), None):
            with self.subTest(patch=patch):
                def edit(step, reg, ctx):
                    if step == 15 * SECOND:
                        if patch is None:
                            reg.reg_version += 1
                        else:
                            ctx.update(patch)

                event = self.decision(collect(edit=edit), "unknown")
                self.assertIsNone(event["sample_lag_ns"][0])

    def test_live_band_expansion_keeps_old_rows_but_never_inherits_spare_slot_values(self):
        def append(step, reg, ctx):
            # Even before the additions, the fixed-width table contains
            # seemingly valid numbers in both unregistered rows.
            for values in ctx["entry_snap"].values():
                values.extend([values[1], values[1]])
            if step == 15 * SECOND:
                reg.reg_version += 2
                reg.key = reg.key | {NEW_CALL: 2}
            if step == 45 * SECOND:
                reg.reg_version += 1
                reg.key = reg.key | {"another": 3}

        ev = collect(edit=append)
        self.decision(ev, "veto")
        self.decision(ev, "allow", "conductor_p4")
        self.assertFalse(ev.veto("fade60", "source", inputs(END)["now_s"], NEW_CALL, "CE"))
        self.assertEqual(ev.events[-1]["decision"], "unknown")
        self.assertEqual(ev.events[-1]["quotes"], (None, (8, 9), (8, 9)))
        # Offline sampling deliberately retains its original reset behavior.
        old = collect(first=0, middle=MID, edit=append, evidence=Evidence())
        self.decision(old, "unknown")

    def test_new_row_requires_its_own_receipt_after_registration(self):
        for offset in (-1, 0):
            with self.subTest(offset=offset):
                def append(step, reg, ctx):
                    for values in ctx["entry_snap"].values():
                        values.append(values[1])
                    if step == 0:
                        reg.reg_version += 1
                        reg.key[NEW_CALL] = 2
                        ctx["entry_snap"]["recv_ns"][2] += offset

                ev = collect(first=0, middle=MID, extra=(-SECOND,), edit=append)
                ev.veto("fade60", "source", inputs(END)["now_s"], NEW_CALL, "CE")
                self.assertEqual(ev.events[-1]["decision"], "veto" if offset == 0 else "unknown")

    def test_rebuilds_recycled_rows_and_nonmonotonic_versions_reset(self):
        for patch in (
            dict(reg_version=2),
            dict(reg_version=0, key={FUT: 0, CALL: 1, NEW_CALL: 2}),
            dict(reg_version=1, key={FUT: 0, CALL: 1, NEW_CALL: 2}),
            dict(reg_version=2, key={FUT: 0, CALL: 1, NEW_CALL: 1}),
            dict(reg_version=2, key={FUT: 0, CALL: 2, NEW_CALL: 1}),
            dict(reg_version=2, key={FUT: 0, NEW_CALL: 1}),
            dict(reg_version=1, key={FUT: 0, NEW_CALL: 1}),
            dict(reg_version=2, key={FUT: 0, CALL: 1, NEW_CALL: 2}, day="B"),
            dict(reg_version=2, key={FUT: 1, CALL: 0, NEW_CALL: 2}, fut_id=1),
        ):
            with self.subTest(patch=patch):
                def rebuild(step, reg, ctx):
                    if step == 15 * SECOND:
                        vars(reg).update(patch)

                event = self.decision(collect(edit=rebuild), "unknown", "conductor_p4")
                self.assertIsNone(event["futures"][0])

    def test_band_expansion_cannot_bypass_data_guards(self):
        for guard in (dict(blackout={"on": True}), dict(risk_only=True), dict(entry_snap=None),
                      dict(now_ns=START), dict(now_ns=START + 19 * SECOND)):
            with self.subTest(guard=guard):
                def append(step, reg, ctx):
                    if step == 15 * SECOND:
                        reg.reg_version += 1
                        reg.key[NEW_CALL] = 2
                        ctx.update(guard)

                event = self.decision(collect(edit=append), "unknown")
                self.assertIsNone(event["sample_lag_ns"][0])

    def test_overfull_history_is_bounded_and_incomplete(self):
        ev = collect(extra=range(0, END, 80 * MS))
        self.assertEqual(len(ev.frames), MAX_FRAMES)
        self.decision(ev, "unknown")

    def test_offline_clock_still_requires_exact_samples(self):
        event = self.decision(collect(evidence=Evidence()), "unknown")
        self.assertNotIn("sample_lag_ns", event)
