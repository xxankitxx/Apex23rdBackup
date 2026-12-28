"""Small deterministic observations for the research rules, no tape or account reads."""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'doc203')]
import shadow_policies as s


DAY = '2026-12-24'
STAMP = 1_798_090_000.3
NS = 1_798_090_000_300_000_000


def trade(right='CE'):
    return dict(key='NIFTY|OPT|2026-12-29|23000|' + right, rr=right, trigger_t=STAMP,
                signal_trig={'regime': 'DIRECTIONAL', 'regime_dir': 1})


def frame(t, offset, future=23000, bid=100., ask=None, size=130):
    when = NS + offset * s.SECOND
    if ask is None:
        ask = bid + .1
    return [when, t['key'], when, [bid, bid, size, ask, size, None, None], when,
            [[bid, size, ask, size]], None, [when, future, None]]


def index(*items):
    return {(f[0], f[1]): f for f in items}


def active(t, frames):
    return {k for k, v in s.decisions(t, frames).items() if v}


def setup_exit(right='CE', when=60):
    t = dict(trade(right), t_in=STAMP, t_out=STAMP + 700)
    sign = 1 if right == 'CE' else -1
    before = s.CHECKS[when]
    rows = index(frame(t, 0), frame(t, before, 23000 - 2 * sign, 99.5),
                 frame(t, when, 23000 - 4 * sign, 99.), frame(t, when + 1, bid=98.))
    return t, rows


def sale(t, frames):
    return s.early_exit(t, frames, 130, 100., DAY)


class Entries(unittest.TestCase):
    def test_metadata_only_never_reads_fill_or_later_regime(self):
        t = trade('PE')
        self.assertEqual(set(s.decisions(t, {})), set(s.LABELS) - {s.BASE, s.EXIT})
        self.assertEqual(active(t, {}), {'trend_conflict'})
        t.update(regime='BREAKOUT', regime_dir=-1, t_in=STAMP + 1, net_rs=1e6)
        self.assertEqual(active(t, index(frame(t, 1, bid=80, ask=100))), {'trend_conflict'})
        t['signal_trig']['regime'] = 'RANGE'
        self.assertFalse(active(t, {}))
        t['signal_trig']['regime'] = 'BREAKOUT'
        self.assertEqual(active(t, {}), {'trend_conflict'})
        t.pop('trigger_t')
        self.assertFalse(active(t, index(frame(t, 1, bid=80, ask=100))))

    def test_trigger_only_clock_and_bad_frames(self):
        t = trade()
        class TriggerOnly(dict):
            def get(self, key):
                if key[0] > NS:
                    raise AssertionError('future data requested')
                return super().get(key)
        q = frame(t, 0, bid=99., ask=100.)
        rows = TriggerOnly(index(q))
        self.assertEqual(active(t, rows), {'spread_toll'})
        for invalid in (NS - 5 * s.SECOND - 1, NS + 1):
            q[2] = invalid
            self.assertFalse(active(t, rows))
        q[2] = NS
        q[1] = 'different contract'
        self.assertFalse(active(t, rows))

    def test_failed_thrust_and_option_refusal_both_sides(self):
        for side, sign in (('CE', 1), ('PE', -1)):
            t = trade(side)
            t['signal_trig']['regime_dir'] = sign
            old, prior = frame(t, -60), frame(t, -30, 23000 + sign)
            self.assertEqual(active(t, index(old, prior, frame(t, 0))), {'failed_thrust'})
            q = frame(t, 0, 23000 + 2 * sign)
            rows = index(old, prior, q)
            self.assertEqual(active(t, rows), {'premium_refusal'})
            q[3][3] += .1
            self.assertFalse(active(t, rows))
            q[3][3] -= .1
            prior[7][0] -= 6 * s.SECOND
            self.assertFalse(active(t, rows))

    def test_recovery_requires_both_legs(self):
        t = trade()
        old, prior = frame(t, -60), frame(t, -30, 22990, 98., 98.4)
        for future, bid, confirmed in ((22990, 98.4, False), (22991, 98.3, False), (22991, 98.4, True)):
            rows = index(old, prior, frame(t, 0, future, bid))
            self.assertEqual(active(t, rows), set() if confirmed else {'unconfirmed_recovery'})
        prior[3] = None
        self.assertFalse(active(t, index(old, prior, frame(t, 0, 22989, 98.))))


class Sales(unittest.TestCase):
    def test_all_decision_marks_and_sides(self):
        for when in s.CHECKS:
            for side in ('CE', 'PE'):
                t, records = setup_exit(side, when)
                x = sale(t, records)
                self.assertEqual(x['trigger'], STAMP + when)
                self.assertEqual(x['t_out'], STAMP + when + 1)
                self.assertEqual(x['bid'], 98.)
                self.assertTrue(x['reason'])

    def test_both_updates_required_then_full_size_weighted_bid_even_after_rebound(self):
        t, records = setup_exit()
        decision = NS + 60 * s.SECOND
        records[(NS + 61 * s.SECOND, t['key'])][2] = decision
        stale = frame(t, 62)
        stale[4] = decision
        two_levels = frame(t, 64, bid=102., size=65)
        two_levels[5].append([101., 65, 103., 65])
        records.update(index(stale, frame(t, 63, size=65), two_levels))
        x = sale(t, records)
        self.assertEqual(x['bid'], 101.5)
        self.assertEqual(x['t_out'], STAMP + 64)

    def test_charges_determine_whether_two_marks_are_underwater(self):
        t, records = setup_exit()
        records.update(index(frame(t, 30, 22998, 100.1), frame(t, 60, 22996, 100.05)))
        self.assertIsNotNone(sale(t, records))
        records.update(index(frame(t, 10, bid=103.)))
        self.assertIsNone(sale(t, records))

    def test_incomplete_or_recovering_or_conflicting_inputs_keep_original(self):
        t, records = setup_exit()
        for bad in (frame(t, 0, future=None), frame(t, 30, size=65), frame(t, 60, 22999, 99.),
                    frame(t, 60, 22996, 99.5), frame(t, 60, 23001, 99.), frame(t, 61, size=65)):
            self.assertIsNone(sale(t, records | index(bad)))
        self.assertIsNone(sale(dict(t, t_out=STAMP + 61), records))
        self.assertIsNone(sale(dict(t, exit_trigger_t=STAMP + 61), records))
        self.assertIsNone(s.early_exit(t, records, 65.5, 100., DAY))

    def test_order_expires_without_retry_or_fill_substitution(self):
        t, records = setup_exit()
        del records[NS + 61 * s.SECOND, t['key']]
        records.update(index(frame(t, 66), frame(t, 90, 22997, 98.), frame(t, 120, 22995, 97.),
                             frame(t, 121, bid=96.)))
        self.assertIsNone(sale(t, records))
        records.update(index(frame(t, 65, bid=98.)))
        self.assertEqual(sale(t, records)['t_out'], STAMP + 65)


if __name__ == '__main__':
    unittest.main()
