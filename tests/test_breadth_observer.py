"""Offline contract checks only. Never import the broker SDK or open a network connection."""
import json
import sys
from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pytest

from apex import config, breadth_live as live, dashboard_anchors as av
from apex.table import ROW_DTYPE

DAY = '2026-12-22'
EXP = '2026-12-29'
NOW = datetime(2026, 12, 22, 10, 30, tzinfo=config.IST).timestamp()


def master(names):
    header = 'Token, "ShortName", "ExchangeCode", "CompanyName", "Series"\n'
    return (header + ''.join(f'{i+1}, "B{i}", "{name}", "Name {i}", "EQ"\n' for i, name in enumerate(names))).encode()


def test_all_rows_and_reconnect():
    w = live.roster()
    assert len(w)==50 and sum(v[0] for v in w.values())==pytest.approx(100)
    rooms, aliases = live.resolve(w,master(w))
    assert len(rooms)==len(set(rooms.values()))==50
    b=live.Basket(DAY,w,rooms,aliases)
    g=b.reset('new')
    for i,k in enumerate(w):
        raw=f'NSE,B{i},123,125,124,124.5,8,{DAY} 10:30:00,1SEC'
        assert b.receive(raw,g,NOW+.2)
        assert not b.receive(raw,g,NOW+.3)
    data=b.snapshot(NOW+.5)
    assert data['weights_source']=='dated_csv' and 'verified' not in data
    assert data['asof'].replace('-', '') == live.WEIGHTS.stem.split('_')[-1]
    assert len(data['stocks'])==50 and all(r[4]==124.5 for r in data['stocks'])
    assert data['resolved']==50
    b.reset('lost')
    assert not b.receive(raw,g,NOW+.8)
    assert all(r[4] is None for r in b.snapshot(NOW+1)['stocks'])


def test_invalid_catalogue_and_ticks():
    w=live.roster()
    data=master(w)+b'222, "other", "INFY", "dup", "EQ"\n'
    rooms, aliases=live.resolve(w,data)
    assert 'INFY' not in rooms and len(rooms)==49
    b=live.Basket(DAY,w,rooms,aliases)
    raw=f'NSE,B1,123,125,124,124.5,8,{DAY} 10:30:00,1SEC'
    assert not b.receive(raw,0,NOW+6)
    for a,z in [('NSE','NFO'),('B1','missing'),(DAY,'2026-12-21'),('124.5','nan'),(',8,',',0,'),('1SEC','1MIN'),('10:30','10:31')]:
        assert not b.receive(raw.replace(a,z),0,NOW)
    assert not b.receive([],0,NOW)
    assert not b.latest


def test_socket_is_separate_and_ordered(monkeypatch):
    import socketio
    from engineio import packet
    seen=[]
    client=socketio.Client(handle_sigint=False)
    original=type(client.eio)._receive_packet
    live.ordered(client)
    monkeypatch.setattr(client.eio,'_trigger_event',lambda *a,**kw:seen.append((a,kw)))
    client.eio._receive_packet(packet.Packet(packet.MESSAGE,'test'))
    assert seen==[(('message','test'),{'run_async':False})]
    assert type(client.eio)._receive_packet is original


def test_observer_subscribes_only_to_candle_rooms(monkeypatch):
    import socketio
    import threading
    stop=threading.Event()
    rooms,aliases=live.resolve(live.roster(),master(live.roster()))
    b=live.Basket(DAY,live.roster(),rooms,aliases)
    calls=[]
    class Fake:
        def __init__(self,**kw):
            self.eio=SimpleNamespace(_receive_packet=lambda _:None)
            self.connected=False
        def on(self,name,fn): calls.append(name)
        def connect(self,dest,**args):
            calls.append((dest,args['socketio_path']))
            self.connected=True
        def emit(self,event,data):
            calls.append((event,len(set(data))))
            stop.set()
        def disconnect(self): self.connected=False
    monkeypatch.setattr(socketio,'Client',Fake)
    monkeypatch.setattr('truststore.inject_into_ssl',lambda:None)
    live.listen(b,{},stop)
    assert calls==['1SEC',('https://breezeapi.icicidirect.com','ohlcvstream'),('join',50)]
    def fail(self,*args,**kwargs):
        stop.set()
        raise TimeoutError("sensitive broker diagnostic")
    stop.clear()
    monkeypatch.setattr(Fake,'connect',fail)
    live.listen(b,{},stop)
    assert b.status == "Candle connection timed out"
    assert not b.latest


def test_time_weighted_by_quantity_only_and_missing():
    assert av.blend((100,1),(200,3),(300,6))==250
    assert av.blend(None,(2,1)) is None
    assert av.blend((1,0)) is None
    assert av.prior_day('2026-12-21')=='2026-12-18'


def test_swing_is_causal_and_same_contract(tmp_path):
    bars={i:(101,99,100,20) for i in range(7)}
    bars[2]=(110,97,99,10)
    assert not av.swings(bars,4)
    piv=av.swings(bars,5)
    assert len(piv)==2 and piv[0]['known']=='09:20'
    assert piv[0]['line']==100.4
    del bars[3]
    assert not av.swings(bars,7)
    assert av.average(bars,0,6) is None
    path=tmp_path/'test.jsonl'
    path.write_text('{"b":0,"h":100,"l":97,"c":100,"v":2}\n{"b":1,"h":300,"l":300,"c":300,"v":2}\n{"b":')
    assert av.average(av.minutes(path,1),0,1)==(99.,2.)


def test_two_day_and_roll_guard(tmp_path):
    earlier='2026-12-18'
    yesterday='2026-12-21'
    key=DAY+'|25000|CE'
    prev={'asof':yesterday,'expiry':DAY,'avwap':{'25000|CE':[200,3,-1]}}
    old={'asof':earlier,'expiry':DAY,'avwap':{'25000|CE':[100,1,1]}}
    path=tmp_path/'fall_levels.json'
    path.write_text(json.dumps({'days':{yesterday:old},'next':prev}))
    a=av.Anchors(DAY,tmp_path,tmp_path)
    a.futures={a.older:(100,1),a.prev:(200,3)}
    def view(a,exp):
        return a.view(NOW,{key:(300,6)}, {},(300,6),DAY,exp)
    assert view(a,EXP)['options']['25000|CE']==[300,266.67,250]
    assert view(a,EXP)['future']['second']==250
    assert view(a,'2027-01-26')['future']['previous'] is None
    old['expiry']=EXP
    path.write_text(json.dumps({'days':{yesterday:old},'next':prev}))
    assert view(av.Anchors(DAY,tmp_path,tmp_path),EXP)['options']['25000|CE']==[300,266.67,None]


def test_next_week_persistence(tmp_path):
    rows=np.zeros(3,dtype=ROW_DTYPE)
    items=[dict(kind='opt',id=0,key='NIFTY|OPT|'+DAY+'|25000|CE',week=0,expiry=DAY),
           dict(kind='opt',id=1,key='NIFTY|OPT|'+EXP+'|25000|PE',week=1,expiry=EXP),
           dict(kind='fut',id=2,key='NIFTY|FUT',expiry=EXP)]
    now=NOW+5*3600+14*60+57
    rows['avg']=[100,52,25001]
    rows['ttq']=1000
    rows['recv_ns']=int(now*1e9)
    rows['ltt']=now
    original=rows.tobytes()
    a=av.Anchors(DAY,tmp_path,tmp_path)
    v=a.view(now,*av.observations(items,rows,now))
    assert v['options']['25000|CE'][0]==100 and v['future']['today']==25001
    assert rows.tobytes()==original
    assert av.observations(items,rows,now+6)[0]=={}
    b=av.Anchors('2026-12-23',tmp_path,tmp_path)
    assert b.closes[DAY][EXP+'|25000|PE']==(52,1000)
    assert b.futures[DAY]==(25001,1000)


def test_bad_registry_or_torn_snapshot(tmp_path,monkeypatch):
    p=tmp_path/'reg'
    p.write_text(json.dumps({'version':2,'items':[]}))
    monkeypatch.setattr(config,'INSTRUMENTS_JSON',str(p))
    a=av.Anchors(DAY,tmp_path,tmp_path)
    fake=SimpleNamespace(c=lambda name:1,last_torn=1,snapshot=lambda:[])
    assert a.sample(fake) is None
    fake.c=lambda name:2
    assert a.sample(fake) is None


def test_busy_rows_are_skipped_individually(tmp_path,monkeypatch):
    rows=np.zeros(3,dtype=ROW_DTYPE)
    rows['seq']=[3,2,1]
    rows['avg']=[101,102,25600]
    rows['ttq']=100
    rows['recv_ns']=int(NOW*1e9)
    rows['ltt']=NOW
    original=rows.tobytes()
    items=[dict(kind='opt',id=i,key=f'NIFTY|OPT|{DAY}|{strike}|CE',week=0,expiry=DAY)
           for i,strike in enumerate([25000,25050])]
    items.append(dict(kind='fut',id=2,key='NIFTY|FUT',expiry=EXP))
    p=tmp_path/'registry.json'
    p.write_text(json.dumps(dict(version=2,items=items)))
    monkeypatch.setattr(config,'INSTRUMENTS_JSON',str(p))
    monkeypatch.setattr(av.time,'time',lambda: NOW)
    a=av.Anchors(DAY,tmp_path,tmp_path)
    result=a.sample(SimpleNamespace(c=lambda name:2,rows=rows))
    assert result['future']['today'] is None
    assert result['options']=={'25050|CE':[102,None,None]}
    assert original==rows.tobytes()


def test_dashboard_read_only_and_per_port(tmp_path,monkeypatch):
    import asyncio
    from apex import gateway
    folder=tmp_path/'live'
    folder.mkdir()
    monkeypatch.setattr(config,'STATIC_DIR',str(tmp_path))
    for name in ('nifty_breadth.json','nifty_breadth_31485.json'):
        assert gateway.live_file(name).status_code==404
        (folder/name).write_text('{"resolved":50}')
        assert asyncio.run(gateway.lab_put(name,None)).status_code==404
        response=gateway.live_file(name)
        assert response.status_code==200
        assert response.headers['Cache-Control']=='no-store'
        assert json.loads(response.body)=={'resolved':50}
    assert gateway.live_file('../nifty_breadth.json').status_code==404
