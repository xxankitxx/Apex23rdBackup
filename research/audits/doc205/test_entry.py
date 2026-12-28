"""Causal fixtures only. No files, feeds, or account writes."""
from copy import deepcopy
from datetime import datetime
import json
import unittest
from types import SimpleNamespace

from apex import config
from apex.engine import summit_entry as se
from research.audits.doc205.entry import _gain, _obstacle, evaluate


def fixture(side='CE', drift=0., div=0.):
    sign = 1 if side == 'CE' else -1
    now = datetime(2026, 12, 8, 11, tzinfo=config.IST).timestamp()
    key = 'NIFTY|OPT|2026-12-08|25900|' + side
    opt = dict(id=1, key=key, age=.25, rr=side, expiry='2026-12-08', bid=99., ask=100.,
               gamma=.001, delta=.5 * sign, theta_min=-.12, iv=15., strike=25900)
    pe = dict(id=1, t=now, key=key, signal_trig=dict(regime='COMPRESSION'))
    snap = dict(depth_ns=[0, int((now-.25)*1e9)], bid=[25899., 99.], ask=[25901., 100.],
                aqty=[0, 6000], bqty=[0, 6000], apx=[[], [100.]], aq=[[], [6000]],
                bpx=[[], [99.]], bq=[[], [6000]])
    tape = se.EntryTape()
    for lag in range(1800, 0, -15):
        t = int(now) - lag
        tape.frames[t] = se.Frame(t, 25900. - sign * drift * lag / 180,
                                  {key: (99., 100., 15. - div * lag / 180)})
    ctx = dict(now_s=now, by_key={key:opt}, day=dict(hi=25950., lo=25850., or_done=False, or_hi=25901.),
               entry_snap=snap, entry_tape=tape, spot=25900., spot_age=.1, entry_fid=0, fut_age=.1,
               entry_greeks={1:dict(vega=10.)}, regime={'state':'BREAKOUT'})
    return pe, SimpleNamespace(capital=100000.), ctx


class EntryScenarios(unittest.TestCase):
    def test_stalled_paths_full_allocation_and_calendar_theta(self):
        pe, cb, ctx = fixture()
        before = deepcopy((pe, cb, ctx['entry_snap'], ctx['by_key']))
        r = evaluate('apex_edge', pe, cb, ctx)
        self.assertTrue(r['veto_b'], r)
        self.assertFalse(r['veto_c'])
        self.assertEqual(r['qty_est'], 975)
        self.assertEqual(r['room'], 50.)
        self.assertAlmostEqual(r['theta_calendar'], -.12 * 375 / 1440)
        self.assertAlmostEqual(r['net_q75_pct'], -r['friction'])
        self.assertEqual((pe, cb, ctx['entry_snap'], ctx['by_key']), before)
        json.dumps(r, allow_nan=False)

    def test_signed_call_and_put_breakout(self):
        values = [evaluate('spot_orb45', *fixture(side=s, drift=14)) for s in ('CE', 'PE')]
        for r in values:
            self.assertFalse(r['veto_b'] or r['veto_c'], r)
            self.assertGreater(r['edge'], 0)
        self.assertEqual(values[0]['net_q75_pct'], values[1]['net_q75_pct'])

    def test_iv_uses_percentage_points(self):
        r = evaluate('spot_orb45', *fixture(div=.6))
        self.assertGreater(r['net_q75_pct'], 4.)
        self.assertLess(r['net_q75_pct'], 5.)
        self.assertFalse(r['veto_b'])

    def test_near_level_is_not_an_absolute_wall(self):
        pe, cb, ctx = fixture(drift=14)
        ctx['day']['or_done'] = True
        r = evaluate('spot_orb45', pe, cb, ctx)
        self.assertEqual((r['room'], r['barrier']), (1., 'or_hi'))
        self.assertLess(r['net_q75_pct'], 0)
        self.assertGreater(r['breakout_median_pct'], 3.)
        self.assertFalse(r['veto_b'])
        self.assertEqual(_obstacle({'or_done': False, 'or_lo': 99}, 100., -1), (None, None))
        self.assertEqual(_obstacle({'hi': 99, 'pdl': 96}, 100., -1), (1., 'hi'))

    def test_runner_protection(self):
        pe, cb, ctx = fixture()
        ctx['entry_tape'].frames[int(pe['t']) - 15].quotes[pe['key']] = (97., 98., 15.)
        r = evaluate('apex_edge', pe, cb, ctx)
        self.assertTrue(r['expanding'])
        self.assertFalse(r['veto_b'])
        self.assertLess(r['edge'], 0.)

    def test_weak_inputs_do_not_downsize_or_refuse(self):
        for case in ('short_bid', 'short_offer', 'stale', 'future_depth', 'missing_tape',
                     'wrong_contract', 'expiry', 'wrong_delta', 'spot', 'future'):
            pe, cb, ctx = fixture()
            opt = ctx['by_key'][pe['key']]
            snap = ctx['entry_snap']
            if case == 'short_bid':snap['bqty'][1] = 65
            if case == 'short_offer':snap['aqty'][1] = 65
            if case == 'stale':opt['age'] = 6
            if case == 'future_depth':snap['depth_ns'][1] = round(pe['t']*1e9) + 10000000
            if case == 'missing_tape':ctx['entry_tape'].frames.clear()
            if case == 'wrong_contract':opt['key'] += 'X'
            if case == 'expiry':opt['expiry'] = '2026-12-07'
            if case == 'wrong_delta':opt['delta'] = -.5
            if case == 'spot':ctx['spot_age'] = 20
            if case == 'future':snap['bid'][0] = 0.
            r = evaluate('apex_edge', pe, cb, ctx)
            self.assertFalse(r['veto_b'], case)
            self.assertIsNone(r['edge'], case)
            self.assertIn('unavailable', r['reason_b'], case)
            self.assertEqual(cb.capital, 100000.)

    def test_trigger_regime_independent_of_opportunity(self):
        pe, cb, ctx = fixture(drift=14)
        for state in ('RANGE', 'EXHAUSTION', 'WARMING', 'BREAKOUT', 'DIRECTIONAL', 'UNCERTAIN', None):
            pe['signal_trig']['regime'] = state
            r = evaluate('spot_orb45', pe, cb, ctx)
            self.assertEqual(r['veto_c'], state in ('RANGE', 'EXHAUSTION'))
            self.assertFalse(r['veto_b'])
            self.assertFalse(evaluate('apex_edge', pe, cb, ctx)['veto_c'])
        ctx['regime']['state'] = 'RANGE'
        pe['filled'] = True
        self.assertTrue(evaluate('spot_orb45', pe, cb, ctx)['veto_c'])
        pe['t'] -= 1
        self.assertFalse(evaluate('spot_orb45', pe, cb, ctx)['veto_c'])

    def test_no_future_observation_or_outcome(self):
        pe, cb, ctx = fixture()
        before = evaluate('spot_orb45', pe, cb, ctx)
        cb.trades = [dict(net_rs=-9999999.)]
        pe['exit'] = 499.
        t = int(pe['t']) + 15
        ctx['entry_tape'].frames[t] = se.Frame(t, 26500, {pe['key']:(200., 201., 21.)})
        self.assertEqual(before, evaluate('spot_orb45', pe, cb, ctx))

    def test_gain_has_no_wrong_way_convexity_or_superunit_delta(self):
        self.assertAlmostEqual(_gain(-200, .5, .01), -12.5)
        self.assertAlmostEqual(_gain(200, .5, .01), 187.5)
        self.assertAlmostEqual(_gain(-10, .5, 0.), -5.)


if __name__ == '__main__':
    unittest.main()
