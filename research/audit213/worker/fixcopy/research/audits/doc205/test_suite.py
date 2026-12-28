"""Native Conductor stepping on in-memory fixtures. No feed, tapes or disk writes."""
import copy
from datetime import datetime
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from apex import config as C
from apex.engine import conductor as con, paper
from research.audits.doc205 import entry, exit_rules

_entry_screen = entry.evaluate

# The offline worker imports these alongside its script. Keep tests local too.
with patch.dict(sys.modules, entry=entry, exit_rules=exit_rules):
    from research.audits.doc205 import experiments as ex


class AccountFixtures(unittest.TestCase):
    day = '2026-12-29'
    start = datetime(2026,12,29,10,15,tzinfo=C.IST).timestamp()

    def setUp(self):
        self.enterContext(patch.object(C,'PAPER_DIR',None))
        self.enterContext(patch.object(C,'PAIR_FROM','2026-10-17'))
        self.enterContext(patch.object(C,'TRUE_FILLS_FROM','2026-10-17'))
        self.enterContext(patch.object(con.rules,'register_rules',return_value=[]))
        self.books = {k:paper.Book(k,C.VARIANTS.get(k,C.VARIANTS['conductor']),self.day)
                      for k in (*ex.SOURCES,*C.live_books(self.day))}
        self.native = ex.Quiet(self.day,list(self.books),'pair','native_fixture',log_dir='')
        self.reference = paper.Book('fixture',C.VARIANTS['conductor'],self.day)
        self.suite = ex.Suite(SimpleNamespace(day=self.day,books=self.books))
        self.ratings = dict(apex_edge=.1,spot_orb45=1.,ts_c20_9y=2.,noise_brk=.3)
        self.evaluator = self.enterContext(patch.object(ex.entry,'evaluate',side_effect=self.rate))
        self.keys = {b:'NIFTY|OPT|2026-12-29|'+str(25900+i*50)+'|CE' for i,b in enumerate(ex.SOURCES)}

    def rate(self,book,pe,cb,ctx):
        return dict(veto_b=False,veto_c=False,edge=self.ratings[book],
                    reason_b='fixture',reason_c='fixture')

    def context(self,t,bid=99.9,move=0):
        now = self.start+t
        receipts = [round((now-.05)*1e9)]*4
        quotes = {key:dict(key=key,id=i,bid=bid,ask=bid+.1,age=.05,ltp=bid+.05,
                          rr='CE',strike=25900+i*50,expiry=self.day)
                  for i,key in enumerate(self.keys.values())}
        snap = dict(recv_ns=receipts,depth_ns=receipts,bpx=[[bid]]*4,apx=[[bid+.1]]*4,
                    aqty=[15000]*4,bqty=[15000]*4,aq=[[15000]]*4,bq=[[15000]]*4)
        return dict(now_s=now,now_dt=datetime.fromtimestamp(now,C.IST),entry_snap=snap,by_key=quotes,
                    regime=dict(state='DIRECTIONAL',dir=1 if move>=0 else -1,breadth=.8),
                    spot=25900.+move,spot_age=.1,fut=25910.+move,fut_age=.2,fut_mid=25910.+move,
                    blackout={'on':False},risk_only=False)

    def fire(self,*src,t=0):
        for book in src:
            self.books[book].ctl['pending_entry']=dict(t=self.start+t, key=self.keys[book],
                                                       time='10:15:00',why='case')

    def fill(self,book,t=.2):
        src = self.books[book]
        pe = src.ctl.pop('pending_entry')
        src.pos = dict(key=pe['key'],id=ex.SOURCES.index(book),trigger_t=pe['t'],t_in=self.start+t,
                       time_in='10:15:00',entry=99.95,qty=65,rr='CE',dir=1,spot_in=25900.,fut_in=25910.,
                       why='case',strike=int(pe['key'].split('|')[-2]),expiry=self.day,
                       nested=dict(a=[1,2]))

    def close(self,book,t,bid):
        src = self.books[book]
        src.trades.append(dict(src.pos,exit=bid,reason='source stop',t_out=self.start+t,
                                time_out='10:15:03',exit_bid=bid,exit_ask=bid+.1))
        src.pos = None

    def step(self,t=0,**kwargs):
        ctx=self.context(t,**kwargs)
        before=copy.deepcopy(({k:vars(b) for k,b in self.books.items()},ctx))
        self.native.step(self.reference,self.books,ctx)
        self.suite.step(self.books,ctx)
        self.assertEqual(before,({k:vars(b) for k,b in self.books.items()},ctx))
        actual=self.suite.book['control']
        self.assertEqual((self.reference.capital,self.reference.pos,self.reference.trades),
                         (actual.capital,actual.pos,actual.trades))

    def test_tie_sorted_only_inside_slot_variants_and_real_fills(self):
        edge,orb,lead,_ = ex.SOURCES
        initial={k:r.members for k,r in self.suite.runners.items()}
        before=copy.deepcopy(initial)
        self.fire(edge,orb,lead)
        self.step()
        for tag,r in self.suite.runners.items():
            self.assertIs(r.members,initial[tag])
            self.assertEqual(r.members,before[tag])
            chosen=orb if 'D' in r.rules else edge
            self.assertEqual(self.suite.book[tag].ctl['owner']['book'],chosen)
        self.assertEqual(len([v for v in self.suite.events if v['event']=='tie']),3)
        for k in (edge,orb,lead):
            self.fill(k)
        self.step(.2)
        a,b=self.suite.book['slot'],self.suite.book['control']
        self.assertEqual((a.pos['src'],b.pos['src']),(orb,edge))
        self.assertEqual(a.pos['qty'],975)
        self.assertEqual(a.pos['fill_in'],'sweep')
        self.assertIsNot(a.pos['nested']['a'],self.books[orb].pos['nested']['a'])
        self.close(edge,1.1,93.)
        self.step(1.1,bid=93.)
        self.assertIsNotNone(a.pos)
        self.assertIsNone(b.pos)
        self.assertLess(b.capital,100000.)
        self.assertEqual(a.capital,100000.)
        self.close(orb,1.6,110.)
        self.close(lead,1.6,110.)
        self.step(1.6,bid=110.)
        self.assertGreater(a.capital,100000.)
        self.assertTrue(all(r['status']=='closed' for r in self.suite.alts))
        self.assertGreater(len(self.suite.alts),0)
        self.assertEqual(self.suite.alts[0]['altQty'],975)

    def test_missing_tied_estimate_keeps_pair_order(self):
        self.ratings['apex_edge']=None
        self.fire(*C.PAIR_BOOKS)
        self.step()
        self.assertTrue(all(b.ctl['owner']['book']=='apex_edge' for b in self.suite.book.values()))

    def test_native_entry_screen_refuses_only_its_regime(self):
        # Exercise the real rule without fabricating a tape or option greeks.
        self.evaluator.side_effect = _entry_screen
        self.fire('spot_orb45')
        self.books['spot_orb45'].ctl['pending_entry']['signal_trig']={'regime':'RANGE'}
        self.step()
        for k,b in self.suite.book.items():
            self.assertEqual(bool(b.ctl.get('owner')), 'C' not in ex.VARIANTS[k])
        self.assertTrue(any(e.get('reason_b','').startswith('unavailable') for e in self.suite.entries))

    def test_separate_occupied_order_has_own_cash_and_exit(self):
        self.fire('apex_edge')
        self.step()
        self.fill('apex_edge')
        self.step(.2)
        self.fire('spot_orb45',t=1)
        self.step(1)
        self.assertEqual(len(self.suite.pending),1)
        who={tag for tag,src,key,at in self.suite.pending[0]['owners']}
        self.assertEqual(who,set(ex.VARIANTS))
        self.fill('spot_orb45',t=1.5)
        self.step(1.5)
        self.assertEqual(self.suite.active[0][1].pos['qty'],975)
        self.close('spot_orb45',t=2.,bid=119.)
        self.step(2.,bid=119.)
        self.assertEqual(len(self.suite.alts),1)
        self.assertGreater(self.suite.alts[0]['altNet'],0.)
        self.assertTrue(all(b.capital == 100000. and b.pos['src']=='apex_edge' and not b.trades
                            for b in self.suite.book.values()))

    def test_plus_only_eligible_leader_after_pair(self):
        self.fire('ts_c20_9y')
        self.step()
        for k,b in self.suite.book.items():
            self.assertEqual(bool(b.ctl.get('owner')),k=='combined_plus')
        self.fill('ts_c20_9y')
        self.step(.2)
        self.assertEqual(self.suite.book['combined_plus'].pos['src'],'ts_c20_9y')
        self.assertIsNone(self.suite.book['combined'].pos)

    def test_zero_headroom_leader_is_excluded_from_plus(self):
        self.ratings['ts_c20_9y'] = 0.
        self.fire('ts_c20_9y')
        self.step()
        self.assertFalse(any(b.ctl.get('owner') for b in self.suite.book.values()))

    def test_restores_members_on_error(self):
        self.fire(*C.PAIR_BOOKS)
        r=self.suite.runners['slot']
        previous=r.members
        with patch.object(r,'admit',side_effect=RuntimeError('fixture interruption')):
            with self.assertRaisesRegex(RuntimeError,'fixture interruption'):
                r.step(self.suite.book['slot'],self.books,self.context(0))
        self.assertIs(r.members,previous)

    def test_early_failure_uses_subsequent_book_once_and_never_closes_source(self):
        self.fire('apex_edge')
        self.step()
        self.fill('apex_edge')
        self.step(.2)
        self.step(1.2,bid=94.,move=-6)
        self.step(2.2,bid=94.,move=-8)
        self.assertTrue(all(b.pos for b in self.suite.book.values()))
        self.step(2.4,bid=92.,move=-10)
        for tag,r in self.suite.runners.items():
            b=self.suite.book[tag]
            if 'E' in r.rules:
                self.assertIsNone(b.pos)
                t=b.trades[0]
                self.assertEqual(t['fill_exit'],92.)
                self.assertEqual(t['fill_out'],'sweep')
                self.assertLess(t['exit_trigger_t'],t['t_out'])
                events=[e for e in self.suite.exits if e['account']==tag and e.get('exit_e')]
                self.assertEqual(len(events),1)
                self.assertTrue(events[0]['executed'])
                self.assertEqual(self.suite.samples[tag],2)
            else:
                self.assertIsNotNone(b.pos)
        self.assertEqual(self.books['apex_edge'].trades,[])
        self.close('apex_edge',3.,98.)
        self.step(3.,bid=98.)
        self.assertTrue(all(len(b.trades)==1 for b in self.suite.book.values()))

    def test_source_exit_preempts_own_armed_exit(self):
        self.fire('apex_edge')
        self.step()
        self.fill('apex_edge')
        self.step(.2)
        self.step(1.2,bid=94.,move=-6)
        self.step(2.2,bid=94.,move=-8)
        self.close('apex_edge',2.4,90.)
        self.step(2.4,bid=90.,move=-10)
        self.assertTrue(all(b.trades[0]['reason']=='source stop' for b in self.suite.book.values()))
        self.assertFalse(any(e.get('executed') for e in self.suite.exits))

    def test_probe_tracks_lapse_without_any_purchase(self):
        self.fire(*C.PAIR_BOOKS)
        self.step()
        for b in self.books.values():
            b.ctl.pop('pending_entry',None)
        self.step(.2)
        self.assertTrue(self.suite.alts)
        self.assertTrue(all(v['status']=='no fill' for v in self.suite.alts))
        self.assertTrue(all(b.pos is None and not b.trades for b in self.suite.book.values()))


if __name__=='__main__':
    unittest.main()
