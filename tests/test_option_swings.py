"""Generated inputs only. No market connection, recorded data, strategy or orders."""
import json
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config, dashboard_anchors as av
from apex.engine.sidewatch_samples import _pivots, _bar
from apex.option_swings import OptionSwings
from apex.table import ROW_DTYPE

DAY = "2026-12-22"
KEYS = [f"{25600+(50 if rr=='PE' else -50)*offset}|{rr}"
        for rr in ("CE", "PE") for offset in (0, 1, 2, -1)]


def series(seconds):
    # Each contract has its own path. The high and low of the first leg
    # occur in minutes 2 and 5, with different quantities at each print.
    now = np.arange(seconds)[:,None]
    j = np.arange(len(KEYS))[None,:]
    px = 110+j*15+np.array([0,2,14,4,-1,-13,-2,1])[(now//60+j)%8] + now%60*.01
    qty = 2+(now+j)%5
    q = qty.cumsum(0).astype(float)
    avg = (px*qty).cumsum(0)/q
    return SimpleNamespace(ltp=px, ttq=q, avg=avg, weights=qty,
                           age=np.zeros_like(px), fwd_fresh=np.ones(seconds,bool))


def tick(d,i,expiry=DAY):
    return {expiry+"|"+key: (str(j),d.ltp[i,j],d.avg[i,j],d.ttq[i,j])
            for j,key in enumerate(KEYS)}


def test_all_eight_match_sidewatch_and_independent_trade_sums():
    d=series(55*60+1)
    history=OptionSwings()
    for i in range(len(d.ltp)):
        v=history.update(i+.8,DAY,0,tick(d,i))
        if i==299:
            assert not v['rows'][KEYS[0]]['pivots']
        if i==300:
            assert v['rows'][KEYS[0]]['pivots'][0]['known']=='09:20'
        if i%60 or i<300:
            continue
        assert set(v['rows'])==set(KEYS)
        for j,key in enumerate(KEYS):
            r=v['rows'][key]
            assert r['minutes']==min(i//60,45)
            assert r['pivots']==_pivots(d,j,i)
            if i>=12*60:
                assert {p['kind'] for p in r['pivots']}=={'high','low'}
            for p in r['pivots']:
                h,m=map(int,p['t'].split(':'))
                start=(60*h+m-555)*60
                assert i-start>=180
                direct=np.average(d.ltp[start:i,j],weights=d.weights[start:i,j])
                assert p['line']==pytest.approx(direct,abs=.005001)
    assert v['through']=='10:10'
    assert all(len(track.bars)<=45 for track in history.tracks.values())


@pytest.mark.parametrize("damage", ["missing","volume_reset","token","invalid"])
def test_one_bad_row_does_not_break_other_contracts(damage):
    d=series(661)
    history=OptionSwings()
    key=DAY+'|'+KEYS[0]
    for i in range(661):
        samples=tick(d,i)
        if i==330:
            token,px,avg,qty=samples[key]
            if damage=='missing':
                del samples[key]
            elif damage=='volume_reset':
                samples[key]=(token,px,avg,1.)
            elif damage=='invalid':
                samples[key]=(token,float('nan'),avg,qty)
            else:
                samples[key]=('other',px,avg,qty)
        v=history.update(i,DAY,0,samples)
        if i==330:
            assert KEYS[0] not in v['rows']
            assert v['rows'][KEYS[1]]['minutes']==5
        if i==600:
            if damage=='missing':
                assert v['rows'][KEYS[0]]['minutes']==9
                assert history.tracks[key].bars[5] is None
            else:
                assert v['rows'][KEYS[0]]=={'minutes':4,'pivots':[]}
    assert v['rows'][KEYS[0]]['minutes']==(10 if damage=='missing' else 5)
    assert v['rows'][KEYS[1]]['minutes']==11


def test_duplicate_skipped_slot_reconnect_expiry_and_session():
    d=series(366)
    for cause in ('gap','reconnect','expiry','rewind'):
        h=OptionSwings()
        for i in range(301):
            v=h.update(i,DAY,0,tick(d,i))
        assert h.update(300.95,DAY,0,{})==v
        session='2026-12-29' if cause=='expiry' else DAY
        i={'gap':302,'rewind':44}.get(cause,301)
        assert h.update(i,session,int(cause=='reconnect'),tick(d,i,session))['rows']=={}
        assert h.update(360,session,1,tick(d,360,session))['rows'][KEYS[0]]['minutes']==0
        assert h.update(390*60,session,1,tick(d,361,session)) is None
        assert not h.tracks


def test_real_reader_no_prior_history_required_and_no_writes(tmp_path,monkeypatch):
    d=series(723)
    path=tmp_path/'instruments.json'
    items=[dict(kind='opt',id=j,key='NIFTY|OPT|'+DAY+'|'+key,week=0,expiry=DAY,token=str(j))
           for j,key in enumerate(KEYS)]
    path.write_text(json.dumps(dict(version=1,items=items)))
    monkeypatch.setattr(config,'INSTRUMENTS_JSON',str(path))
    reader=av.Anchors(DAY,tmp_path,tmp_path)
    rows=np.zeros(len(KEYS),dtype=ROW_DTYPE)
    ctrl={'feed_state':2,'reg_version':1,'reconnects':0}
    table=SimpleNamespace(rows=rows,c=ctrl.get)
    monkeypatch.setattr(av.time,'time',lambda:now)
    for i in range(723):
        now=reader.open+i+.8
        rows['ltp']=d.ltp[i]
        rows['avg']=d.avg[i]
        rows['ttq']=d.ttq[i]
        rows['recv_ns']=int((now-.15)*1e9)
        rows['ltt']=int(now)
        if i==721:
            rows['seq'][0]=1
            rows['ltt'][1]-=6
        if i==722:
            ctrl['feed_state']=3
        before=rows.tobytes()
        view=reader.sample(table)
        assert rows.tobytes()==before
        if i==720:
            assert set(view['marks'])==set(KEYS)
            assert view['marks'][KEYS[0]]==[d.ltp[i,0],int(now)]
            assert all(row[1:]==[None,None] for row in view['options'].values())
            assert all(len(v['pivots'])==2 for v in view['swings']['rows'].values())
            assert len(view['swings']['rows'])==8
            assert json.loads(json.dumps(view,allow_nan=False))['swings']['through']=='09:27'
        if i==721:
            assert set(view['marks'])==set(KEYS[2:])
            assert set(view['swings']['rows'])==set(KEYS[2:])
        if i==722:
            assert view is None and not reader.swings.tracks


def test_all_eight_ordered_windows_match_reference_over_rollover():
    d=series(61*60+1)
    h=OptionSwings()
    previous={DAY+'|'+k:(110+15*j,12000) for j,k in enumerate(KEYS)}
    for i in range(len(d.ltp)):
        v=h.update(i+.8,DAY,0,tick(d,i),previous)
        if i%60 or i<60:
            continue
        for j,key in enumerate(KEYS):
            t=v['rows'][key]['timing']
            prev=(*previous[DAY+'|'+key],-1)
            five=(i-60)//300*300
            prior=(five-300)//900*900
            def bar(e,size):
                return _bar(d,j,prev,e,size)
            def below(r):
                return bool(r['below'] and r['stayed_below']) if r else None
            b=bar(five,300)
            one=bar(five+60,60)
            assert t['latest']==below(bar(i//900*900,900))
            assert t['prior']==below(bar(prior,900))
            assert t['bounce']==(b['bounce'] if b else None)
            assert t['follow']==(one['stayed_above'] and one['close']>b['close'] if b and one else None)


def test_first_ordered_sequence_and_intrabar_breach():
    h=OptionSwings()
    prev={DAY+'|'+k:(100,50000) for k in KEYS}
    for i in range(1261):
        samples={}
        for j,key in enumerate(KEYS):
            px=95 if key.endswith('PE') else (102 if i<900 else 105)
            if key.endswith('CE'):
                if i==900: px=102
                if i==920: px=99
                if i>=1200: px=108
            if key==KEYS[5] and i==300: px=101
            samples[DAY+'|'+key]=(str(j),px,100,i+1)
        view=h.update(i+.5,DAY,0,samples,prev)
        if i==1259:
            assert view['rows'][KEYS[0]]['timing']['prior'] is None
    rows=view['rows']
    assert rows[KEYS[0]]['timing']==dict(latest=False,prior=False,bounce=True,follow=True)
    assert rows[KEYS[4]]['timing']==dict(latest=True,prior=True,bounce=False,follow=False)
    assert rows[KEYS[5]]['timing']['prior'] is False
    assert rows[KEYS[5]]['timing']['latest'] is False
    assert 'timing' not in h.update(1261,DAY,0,samples,{})['rows'][KEYS[0]]
