"""No live shared memory or socket. Isolate failed, duplicate and racing hints."""
import ast
import json
from pathlib import Path
import re
from types import SimpleNamespace
import threading
from unittest.mock import Mock

from apex.evidence_recorder import Recorder
from apex.table import StateBlob
from tests.test172_feed import EPOCH, drain, packets, stream


def gateway(reader, observer):
    tree = ast.parse((Path(__file__).parents[1]/'apex/gateway.py').read_text(encoding='utf-8-sig'))
    tree.body = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name=='latest_state'
                 or isinstance(node, ast.Assign) and getattr(node.targets[0],'id',None)=='_OK_RE']
    ns = dict(B=reader, OBSERVER=observer, LAST_STATE=b'{}', LAST_OK=None, re=re)
    exec(compile(tree, 'gateway.py', 'exec'), ns)
    return ns['latest_state']


def test_only_a_changed_state_wakes_and_bad_observer_cannot_break_the_dashboard():
    r = Recorder(Mock())
    r._ready = threading.Event()
    source = Mock()
    a, b = b'{"engine_ok_s":12}', b'{"engine_ok_s":14}'
    source.read.side_effect = [(1,None),(2,a),(2,None),(4,b),(6,a)]
    read = gateway(source, r)
    assert read()==b'{}' and not r._ready.is_set()
    assert read()==a and r._ready.is_set()
    r._ready.clear()
    assert read()==a and not r._ready.is_set()
    r._read_sequence=4
    assert read()==b and not r._ready.is_set()
    r.notify_state=Mock(side_effect=RuntimeError)
    assert read()==a
    r.stop()
    assert r._ready.is_set() and r.done.is_set()


def test_notification_while_sending_and_repeated_or_lost_notifications():
    r=Recorder(Mock())
    r._ready=threading.Event()
    r.readings=False
    proc=Mock()
    proc.poll.return_value=None
    b=SimpleNamespace(helper=None,next_check=float('inf'),pending=b'first')
    waits=[]
    def wait(delay):
        waits.append((r._ready.is_set(),delay))
        if len(waits)==5:
            r.done.set()
        return r._ready.is_set()
    r._ready.wait=wait
    r.notify_state(2)
    def sent():
        if r.sent==0:
            r.notify_state(4)
            r.notify_state(4)
    proc.stdin.flush.side_effect=sent
    reader=Mock()
    reader.read.side_effect=[(2,b'a'),(4,b'b'),(5,None),(6,b'c')]
    r._poll_while_running(proc,reader,b)
    assert [v for v,_ in waits]==[True,True,False,False,False]
    assert all(0<=d<=.2 for _,d in waits)
    assert [c.args[0] for c in proc.stdin.write.call_args_list]==[
        b'anchors\tfirst\n',b'2\ta\n',b'4\tb\n',b'6\tc\n']
    assert r.sent==3 and reader.read.call_count==4


def test_reader_and_browser_are_independent_during_stall_recovery_and_restart():
    r=Recorder(Mock())
    r._ready=threading.Event()
    r.readings=False
    proc=Mock()
    proc.poll.return_value=None
    backup=SimpleNamespace(helper=None,next_check=float('inf'),pending=None)
    browser,reader=Mock(),Mock()
    read=gateway(browser,r)
    for seq in [*range(2,4098,2),2,4]:
        packet=b'{"engine_ok_s":123,"seq":'+str(seq).encode()+b'}'
        browser.read.return_value=reader.read.return_value=(seq,packet)
        if seq%6:
            assert read()==packet and r._ready.is_set()
        r._ready.clear()
        r._poll(proc,reader,backup)
        assert read()==packet and not r._ready.is_set()
    assert r.sent==2050
    assert [int(c.args[0].split(b'\t')[0]) for c in proc.stdin.write.call_args_list]==[*range(2,4098,2),2,4]


def test_feed_and_dashboard_keep_advancing_while_observer_flush_is_stalled(stream, monkeypatch):
    # Deliberately leave the observer in its first flush for 512 state writes.
    # The state blob is latest-only. The raw feed must retain every packet.
    feed, receive, clock=stream
    r=Recorder(Mock())
    r._ready=threading.Event()
    r.readings=False
    writer,browser,side=[StateBlob.__new__(StateBlob) for _ in range(3)]
    writer.shm=browser.shm=side.shm=SimpleNamespace(buf=bytearray(4096))
    browser._seq=side._seq=0
    read=gateway(browser,r)
    writer.write_state(dict(engine_ok_s=EPOCH,spot=99))
    assert json.loads(read())['spot']==99
    proc=Mock()
    proc.poll.return_value=None
    expected=[]
    def blocked():
        if r.sent:
            r.done.set()
            return
        for i,raw in enumerate(packets(512)):
            clock.now=(EPOCH+i//3)*10**9+i
            expected.append(dict(k='p',t=clock.now,d=raw))
            receive(raw)
            if i%3==2:
                spot,fut=feed.t.snapshot()
                writer.write_state(dict(engine_ok_s=EPOCH+i//3,spot=spot['ltp'],future=fut['ltp']))
                s=json.loads(read())
                assert s['spot']==100+i//3 and s['future']==110+i//3
        assert r._ready.is_set()
    proc.stdin.flush.side_effect=blocked
    backup=SimpleNamespace(helper=None,next_check=float('inf'),pending=None)
    r._poll_while_running(proc,side,backup)
    assert [int(c.args[0].split(b'\t')[0]) for c in proc.stdin.write.call_args_list]==[2,1026]
    feed._record_health()
    assert feed.t.c('msgs')==feed.t.c('gseq')==len(expected)==1536
    assert feed.t.c('rec_dropped')==feed.t.c('packet_errors')==0
    assert drain(feed.rec,monkeypatch)[1:-1]==expected
