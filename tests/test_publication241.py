"""Private publication channels only. All inputs are generated."""
import json
import os
import sys
import subprocess
import threading
import uuid
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from apex import publication as impl
from apex.evidence_recorder import Recorder
from apex.table import StateBlob, dumps_part
from tests.test172_feed import EPOCH, drain, packets, stream


def test_large_fractional_wire_equivalence():
    import math
    import random
    import struct
    from apex.engine_main import _display_quantity, fnum
    rng=random.Random(241)
    def bits():
        for _ in range(12000):
            yield struct.unpack("<d",rng.getrandbits(64).to_bytes(8,"little"))[0]
    def halves():
        for i in range(-1000,1001):
            yield from (i+.5,math.nextafter(i+.5,-math.inf),math.nextafter(i+.5,math.inf))
    for values in (bits(),halves(),[-0.,0.,math.nan,math.inf,-math.inf,2**52-.5,2**52+.5]):
        for x in values:
            expect=fnum(x,0)
            got=_display_quantity(x)
            if expect is None:
                assert got is None
            else:
                assert type(got) is float and struct.pack("<d",got)==struct.pack("<d",expect)


@pytest.fixture
def channel():
    name="isolated241"+uuid.uuid4().hex
    wait=impl.CommitWait(name)
    blob=impl.LiveStateBlob(name=name,create=True)
    reader=StateBlob(name=name)
    try:
        yield wait,blob,reader
    finally:
        wait.close()
        reader.close()
        blob.close()
        blob.unlink()


native=pytest.mark.skipif(os.name!="nt" or sys.maxsize<2**32,reason="64-bit Windows event")


@native
def test_survives_real_publisher_process_exit_and_restart():
    name="isolated241"+uuid.uuid4().hex
    reader=StateBlob(name=name,create=True)
    ready=impl.CommitWait(name)
    try:
        for i in range(2):
            code=("import sys; from apex.publication import LiveStateBlob; "
                  "w=LiveStateBlob(name=sys.argv[1]); w.write_state({'value':int(sys.argv[2])}); w.close()")
            subprocess.run([sys.executable,"-B","-c",code,name,str(i)],check=True,timeout=20)
            assert ready.wait(0)
            seq,b=reader.read()
            assert seq==2*i+2 and json.loads(b)==dict(value=i)
            assert not ready.wait(0)
    finally:
        ready.close()
        reader.close()
        reader.unlink()


@native
def test_zero_send_result_keeps_the_publication_and_disables_future_signals(channel):
    ready,w,r=channel
    w._signal=Mock(return_value=0)
    w.write_state(dict(value=1))
    w.write_state(dict(value=2))
    assert w._signal.call_count==1 and w._wake is None
    assert not ready.wait(0)
    assert r.read()==(4,b'{"value":2}')


@native
def test_no_tab_even_commit_only_and_separate_names(channel,monkeypatch):
    wait,blob,reader=channel
    assert wait._handle and blob._wake and not wait.wait(0)
    wrong=impl.CommitWait("separate241"+uuid.uuid4().hex)
    try:
        for i in range(100):
            msg=dict(i=i,number=float("inf"),cash="₹",value=-0.)
            raw={"suffix":dumps_part(dict(k=2,c="श"))}
            blob.write_state(msg,raw)
            assert wait.wait(0) and not wrong.wait(0)
            wait.clear()
            assert not wait.wait(0)
            assert reader.read()==(2*i+2,dumps_part(dict(msg,suffix=json.loads(raw["suffix"]))).encode())
        monkeypatch.setattr(impl.config,"STATE_BYTES",80)
        blob.write_state(dict(oversized="X"*1024))
        assert blob.last_state_oversize and not wait.wait(0) and reader.read()==(200,None)
        with pytest.raises(TypeError):blob.write_state(dict(invalid=object()))
        assert not wait.wait(0)
    finally:
        wrong.close()


@native
def test_wake_sticks_during_send_and_no_software_hint_required(channel):
    wait,blob,reader=channel
    r=Recorder(Mock())
    r._ready=wait
    r.readings=False
    proc=Mock()
    proc.poll.return_value=None
    backup=SimpleNamespace(helper=None,next_check=float("inf"),pending=None)
    blob.write_state(dict(i=1))
    def flush():
        if r.sent==0:
            blob.write_state(dict(i=2))
        elif r.sent==1:
            blob.write_state(dict(i=3))
        else:r.done.set()
    proc.stdin.flush.side_effect=flush
    # Stop on the first missing wake instead of relying on a timing assertion.
    real=wait.wait
    def check(delay):
        if r.done.is_set():return False
        assert real(0)
        return True
    wait.wait=check
    r._poll_while_running(proc,reader,backup)
    assert [c.args[0] for c in proc.stdin.write.call_args_list]==[
        b'2\t{"i":1}\n',b'4\t{"i":2}\n',b'6\t{"i":3}\n']
    r.stop()
    assert wait._handle is None


@native
def test_failure_after_write_never_invalidates_or_duplicates_commit(channel,monkeypatch):
    import _winapi
    wait,blob,reader=channel
    with monkeypatch.context() as m:
        m.setattr(blob,"_signal",Mock(side_effect=OSError("failed")))
        blob.write_state(dict(i=1))
        assert blob._wake is None and reader.read()==(2,b'{"i":1}')
    blob.write_state(dict(i=2))
    wait.set()
    assert wait.wait(.05) and reader.read()==(4,b'{"i":2}')
    wait.clear()
    with monkeypatch.context() as m:
        m.setattr(_winapi,"WaitForSingleObject",Mock(side_effect=OSError("failed")))
        assert wait.wait(.05) and wait._handle is None
    assert not wait.wait(0)
    wait.set()
    assert wait.wait(0)
    wait.clear()
    assert reader.read()==(4,None)


def test_unsupported_platform_start_stop_and_timed_fallback(monkeypatch):
    monkeypatch.setattr(impl,"_open",lambda name:None)
    wake=impl.CommitWait("unused")
    assert not wake.wait(.001)
    wake.set()
    assert wake.wait(0)
    wake.clear()
    assert not wake.wait(0)
    wake.close()
    wake.close()


def test_consumer_shutdown_releases_handle_on_start_failure(monkeypatch):
    wait=impl.CommitWait("isolated241"+uuid.uuid4().hex)
    r=Recorder(Mock())
    monkeypatch.setattr(impl,"CommitWait",lambda:wait)
    monkeypatch.setattr(r.guard,"start",Mock(side_effect=RuntimeError()))
    with pytest.raises(RuntimeError):r.start()
    assert wait._handle is None and r.done.is_set()


def test_recorder_stop_wakes_a_blocked_reader(monkeypatch):
    wait=impl.CommitWait("isolated241"+uuid.uuid4().hex)
    monkeypatch.setattr(impl,"CommitWait",lambda:wait)
    go=threading.Event()
    def run():
        go.set()
        wait.wait(3)
    r=Recorder(Mock())
    r.thread=threading.Thread(target=run)
    r.start()
    assert go.wait(2)
    r.stop()
    assert wait._handle is None and not r.thread.is_alive() and not r.guard.is_alive()


@native
def test_latest_only_stall_keeps_feed_order_with_real_signal(stream,channel,monkeypatch):
    feed,receive,clock=stream
    wait,writer,reader=channel
    expected=[]
    for i,packet in enumerate(packets(512)):
        clock.now=(EPOCH+i//3)*10**9+i
        expected.append(dict(k="p",t=clock.now,d=packet))
        receive(packet)
        if i%3==2:
            writer.write_state(dict(sample=i//3))
    assert wait.wait(0) and not wait.wait(0)
    assert reader.read()==(1024,b'{"sample":511}')
    feed._record_health()
    assert feed.t.c("msgs")==feed.t.c("gseq")==len(expected)==1536
    assert feed.t.c("rec_dropped")==feed.t.c("packet_errors")==0
    assert drain(feed.rec,monkeypatch)[1:-1]==expected
