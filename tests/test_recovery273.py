"""Generated price and account records only."""
import json
import subprocess
from copy import deepcopy
from pathlib import Path
from runpy import run_path
import pytest

from apex.conductor import evolution_learning as study

HOME = Path(__file__).parent
helper = run_path(str(HOME / 'payload254.py'))


def test_all_restart_modes():
    subprocess.run(['node', str(HOME / 'resume273.cjs')], check=True)


def test_worker_restart_is_read_and_disclosed(tmp_path):
    rows = json.loads(subprocess.check_output(['node', str(HOME / 'resume273.cjs'), '--json']))
    day = rows[0]['day']
    dst = tmp_path / 'evidence' / f'evolution-{day}.jsonl'
    dst.parent.mkdir()
    def log(entries):
        dst.write_bytes(b''.join(json.dumps(row).encode()+b'\n' for row in entries))
        return study.read(dst,day)
    result = log(rows)
    assert not result['clean'] and len(result['resumptions'])==2
    assert all(x['ret'] is None for x in result['obs'])
    assert result['resumptions'][0]['seconds']==5
    public,_=helper['project'](tmp_path,dict(rows=rows,lead=[]))
    panel=public['automation']
    assert not panel['accounts']['counted']
    assert any('10:00:04' in reason and '10:00:09' in reason for reason in panel['blockers'])
    for key,wrong in [('previous',0),('seconds',-1),('unknown',0)]:
        modified=deepcopy(rows)
        next(r for r in modified if r['kind']=='resumed')[key]=wrong
        with pytest.raises(ValueError):
            log(modified)
    modified=deepcopy(rows)
    next(r for r in modified if r['kind']=='path')['marks']=[{}]
    with pytest.raises(ValueError):
        log(modified)


def test_reader_rejects_same_side_across_strikes(tmp_path):
    bundle=helper['fixture']()
    items=bundle['rows']
    original=next(r for r in items if r.get('book')=='idle' and r.get('eligible') and r['kind']=='idea')
    # Use an independent idle intent and an unpriced path. It cannot affect a fill.
    other=dict(original,id='different-strike',strike=original['strike']+50)
    other['key']=f"NIFTY|OPT|{other['expiry']}|{other['strike']}|{other['rr']}"
    t=other['at']=other['signal']=original['at']+5
    items.extend([other,dict(day=original['day'],at=t,v=1,kind='path',id=other['id'],marks=[],reason='capacity')])
    items.sort(key=lambda r:r['at'])
    for i,r in enumerate(items,1):
        r['seq']=i
    path=tmp_path/'signals.jsonl'
    def check():
        path.write_bytes(b''.join(json.dumps(r).encode()+b'\n' for r in items))
        return study.read(path,original['day'])
    with pytest.raises(ValueError):
        check()
    other['expiry']='2027-01-12'
    other['key']=f"NIFTY|OPT|{other['expiry']}|{other['strike']}|{other['rr']}"
    assert len(check()['extra'])==2


def test_ten_book_luck_check_in_both_blocks():
    def block(deltas):
        base=dict(valid=True,missed=0,lost=0,runners=0,net=0,drawdown=0)
        return [dict(day=f'2027-02-{i:02}',branches=dict(srPaper=dict(mode='protect',base=base,test=dict(base,net=v))))
                for i,v in enumerate(deltas,1)]
    weak=block([10]*7+[-1])
    strong=block([10]*8)
    for phase in ('first','confirm'):
        state={'srPaper':dict(mode='protect',phase=phase,attempts=1,through='2027-01-29')}
        _,rows=study._book_choices(weak,{},True,state=state,through='2027-02-26')
        row=next(r for r in rows if r['book']=='srPaper')
        assert state['srPaper']['phase']=='first'
        assert '10 books' in row['reason'] and row['adjustedPct']==7.8125
        _,sealed=study._book_choices(weak,{},False)
        assert 'adjustedPct' not in sealed[2]
        state={'srPaper':dict(mode='protect',phase=phase,attempts=1,through='2027-01-29')}
        _,rows=study._book_choices(strong,{},True,state=state,through='2027-02-26')
        assert state['srPaper']['phase']==('review' if phase=='confirm' else 'confirm')
        assert rows[2]['adjustedPct']==3.90625


def test_no_reusing_a_date_to_earn_confirmation():
    base=dict(valid=True,missed=0,lost=0,runners=0,net=0,drawdown=0)
    record=dict(branches=dict(srPaper=dict(mode='protect',base=base,test=dict(base,net=20))))
    records=[dict(record,day=f'2027-01-{d:02}') for d in range(4,12)]
    state={}
    def close(items,through):
        return study._book_choices(items,{},True,state=state,through=through)[1][2]
    assert close(records,'2027-01-29')['status']=='Registered for confirmation'
    for bad in [records, [dict(record,day='2027-02-02')]*8]:
        assert close(bad,'2027-02-26')['status']=='Held fixed'
        assert state['srPaper']['phase']=='confirm'
    clean=[dict(record,day=f'2027-02-{d:02}') for d in range(1,9)]
    assert close(clean,'2027-02-26')['status']=='Owner review'


def test_entry_cohort_separates_missing_prices_from_overlap():
    from apex.conductor.evolution_studies import _assess
    rows=[dict(pct=1,controlPct=0,verdict='win',overlap=False) for _ in range(30)]
    rows[0].update(pct=None,controlPct=None,verdict='unknown')
    rows[1]['controlPct']=None
    rows[2]['overlap']=True
    result=_assess(rows,False)
    assert result['paired']==27 and result['missing']==2 and result['overlapping']==1
    assert '2 missing' in result['status']
