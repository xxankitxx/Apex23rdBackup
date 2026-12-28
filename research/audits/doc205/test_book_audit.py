"""Small in-memory accounting and rule-selection tests, with no tape or engine."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import shadow_context as history
import shadow_report as report
import shadow_orders as sim

class BookAudit(unittest.TestCase):
    def test_weak_cell_needs_independent_dates(self):
        h=lambda a:history.history(list(enumerate(a)))[0]
        self.assertFalse(h([-9,-9,-9]))
        self.assertFalse(h([-20,-1,-1,3]))
        self.assertFalse(h([-9,-9,1,1]))
        self.assertTrue(h([-10,-4,-3,1]))
    def test_unknown_regime_cannot_be_blocked(self):
        self.assertIsNone(history.cell('orb',{'regime':'RANGE','t_in':90}))
        self.assertIsNone(history.confirm({'rr':'PE','trigger_t':300,'key':'x'},{}))
    def test_same_day_signal_votes_once(self):
        signal=dict(src='break',trigger_t=1,signal_trig={'regime':'RANGE'})
        trades=[(n,r,None,None,None,None,100,100) for n,r in enumerate((-4000,1000))]
        votes=history.train_day('main',[signal,signal],dict(legs=trades))
        self.assertEqual(votes,{('main','break','RANGE'):-5})
    def test_later_results_cannot_pick_a_different_rule(self):
        def result(g):
            return dict(days=22,changed=5,delta=g,redChange=-1,lossChange=-1,stressDelta=g,
                base20=1,runners=1,exBest=g-5)
        def candidate(early,later):
            return dict(early=result(early),later=result(later),laterStrict=result(later),all=dict(result(early+later),baseTr=10))
        v=report.qualify('test',dict(first=candidate(100,-200),second=candidate(10,300)),{})
        self.assertEqual((v['selected'],v['verdict']),('first','failed later checks'))
        self.assertFalse(report.eligible(dict(result(20),runners=0),22))
    def test_no_quote_means_no_pnl(self):
        trade=dict(t_in=0,t_out=4)
        day=sim.account('2026-12-01','x',{},[(trade,{},None,None,'absent',None)],{},'base')
        self.assertFalse(day['valid']);self.assertNotIn('net',day)
    def test_refusal_changes_later_lot_count(self):
        d='2026-12-11';q=lambda p:{'bid':p,'ask':p,'book':None,'last':p}
        seq=[(dict(t_in=i*3,t_out=i*3+1),{'skip':i==0},q(100),q(s),None,None)for i,s in enumerate((50,110))]
        a=sim.account(d,'x',{},seq,{},'base');b=sim.account(d,'x',{},seq,{},'skip')
        self.assertLess(a['legs'][1][6],b['legs'][0][6])
        rows=[];result=report.daily_pair('x',d,a,b,[['','start','end','regime','book','stop',0]]*2,rows,True)
        self.assertEqual([x['kind'] for x in rows],['refusal','cash path'])
        self.assertAlmostEqual(result['direct']+result['cashPath'],result['delta'])
if __name__=='__main__':unittest.main()
