"""Dry run only. Never start an engine, open a tape or write a real result."""
from datetime import timedelta
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import time
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

import psutil
import afterclose as ac
import run


class TestAfterClose(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)/"doc151"
        self.base.mkdir()
        self.logs=[]
        self.r=NS(BASE=self.base,IST=run.IST,HERE=run.HERE,closed=run.closed,
                  batch=NS(log=self.logs.append),write=run.write)
        self.fleet=ac.Fleet(self.r)
        self.fleet.cap=6
        self.t=0
        self.verified=[]

    def sleep(self,secs):
        self.t+=secs
        time.sleep(.01)

    def drive(self,trials,days,verify=None):
        def check(r,b,d,p):
            self.verified.append(d)
        return ac.drive(self.r,trials,days,fleet=self.fleet,clock=lambda:self.t,
                        now=lambda:run.START+timedelta(seconds=self.t),
                        read_free=lambda:10000,read_cpu=lambda:30,sleep=self.sleep,
                        verify=verify or check)

    def test_limits(self):
        self.assertEqual(ac.capacity(12,16),6)
        self.assertEqual(ac.capacity(4,8),2)
        self.assertEqual(ac.admission(6,5,2000,6500,62,30),"ready")
        self.assertEqual(ac.admission(6,6,3000,10000,5,100),"at concurrency limit")
        self.assertEqual(ac.admission(6,5,1000,6500,62,30),"memory reserve")
        self.assertEqual(ac.admission(6,2,600,7300,90,30),"CPU reserve")
        self.assertEqual(ac.admission(6,0,0,7300,90,30),"CPU reserve")
        self.assertEqual(ac.admission(6,0,0,7300,40,29),"staggering starts")
        self.assertFalse(run.closed(run.START-timedelta(seconds=1)))
        self.assertTrue(run.closed(run.START))
        self.assertFalse(run.closed(run.START+timedelta(hours=12)))
        self.assertTrue(ac.operating_hours(run.START+timedelta(hours=16)))
        self.assertFalse(ac.operating_hours(run.START+timedelta(hours=15)))

    def test_guard_owns_only_replay_handles(self):
        hits=[]
        for i in (1,2,3):
            p=NS(pid=i,poll=lambda:None,terminate=lambda i=i:hits.append(i))
            self.fleet.children[i]=(p,self.base)
        def mem(pid):
            return NS(memory_info=lambda:NS(rss=500*ac.MIB))
        with patch.object(ac.psutil,"Process",mem):
            self.fleet.sample(run.START,2200)
            self.fleet.sample(run.START,2200)
            self.assertEqual(hits,[3])
            self.fleet.sample(run.START+timedelta(hours=16),5000)
            self.assertEqual(hits,[3,2,1])

    def test_retry_and_pause(self):
        attempts=[]
        def fail_once(day,spawn):
            attempts.append(day)
            if len(attempts)==1:
                self.fleet.stopped[day]="low memory"
                raise RuntimeError("interrupted")
            return "path"
        self.assertTrue(self.drive(NS(engine=fail_once),["a"]))
        self.assertEqual(attempts,["a","a"])
        self.assertEqual(self.verified,["a"])
        (self.base/"pause").touch()
        self.assertFalse(self.drive(NS(engine=fail_once),["b"]))
        self.assertEqual(attempts,["a","a"])

    def test_error_ends_without_scoring(self):
        def fail(day,spawn):
            raise RuntimeError("failed parity")
        with self.assertRaisesRegex(RuntimeError,"failed parity"):
            self.drive(NS(engine=fail),["a","b"])
        self.assertFalse(self.verified)

    def test_frozen_launch_all_dates(self):
        # Real day selection, directories, seeds, batch.py launcher, worker argv and
        # manifest validation. Replace only the OS process and packet/report layer.
        bridge=run.experiments()
        prior=run.BASE.parent/"doc150"
        coverage=run.score.data(prior/"coverage.json")
        days=[run.ASOF]+coverage["days"]
        self.assertEqual(len(set(days)),43)
        run.write(self.base/"coverage.json",dict(coverage,days=days))
        other=self.base.parent/"doc156"
        other.mkdir()
        original=self.base/"2026-12-18_earlier"
        original.mkdir()
        run.write(original/"run.json",{"status":"complete"})
        hashes={d:run.score.data(next(prior.glob(d+"_*/run.json")))["seed"] for d in days[1:]}
        recorded={}
        gate=threading.Barrier(6,timeout=45)
        verified=[]
        lock=threading.Lock()
        class Child:
            def __init__(child,argv,**kw):
                d=argv[4]
                child.day=d
                child.path=Path(argv[3])
                self.assertEqual(kw["creationflags"],subprocess.IDLE_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW)
                self.assertEqual(Path(kw["cwd"]),run.batch.CODE)
                self.assertEqual(Path(argv[5]),run.batch.TICKS/(d+".jsonl.gz"))
                self.assertEqual(child.path.parent,other if d=="2026-12-18" else self.base)
                self.assertEqual(kw["env"]["APEX_DATA"],str(child.path))
                self.assertNotIn(d,recorded)
                recorded[d]=(kw["env"]["APEX_PORT"],str(child.path))
                child.pid=len(recorded)
                child.finished=False
            def poll(child):
                return 0 if child.finished else None
            def wait(child):
                if child.pid<=6:
                    gate.wait()
                if child.day in hashes:
                    self.assertEqual({p.name:run.sha(p) for p in child.path.glob("*/*.json*")},hashes[child.day])
                else:
                    self.assertEqual(run.score.data(child.path/"learning/noise_band.json")["days"][run.ASOF]["to"],"2026-12-18")
                run.write(child.path/"run.json",{"status":"complete"})
                run.write(child.path/"d156.json",dict(files=bridge.signatures()))
                child.finished=True
                return 0
        def verify(r,b,d,p):
            self.assertTrue(lock.acquire(False))
            try:
                self.assertEqual(p,b.completed(d))
                time.sleep(.005)
                verified.append(d)
            finally:
                lock.release()
        fake=NS(Popen=Child,IDLE_PRIORITY_CLASS=subprocess.IDLE_PRIORITY_CLASS,
                CREATE_NO_WINDOW=subprocess.CREATE_NO_WINDOW)
        with (patch.object(run,"BASE",self.base),patch.object(run.score,"BASE",self.base),
              patch.object(bridge,"BASE",other),patch.object(run.batch,"log",self.logs.append),
              patch.object(ac,"datetime",NS(now=lambda tz:run.START)),
              patch.object(ac,"subprocess",fake),
              patch.object(ac.psutil,"Process",lambda pid:NS(memory_info=lambda:NS(rss=300*ac.MIB)))):
            self.assertTrue(self.drive(bridge,days,verify))
        self.assertCountEqual(verified,days)
        self.assertEqual(len({v[0] for v in recorded.values()}),43)
        self.assertEqual(len({v[1] for v in recorded.values()}),43)
        self.assertTrue(any("active=6" in msg for msg in self.logs))
        self.assertEqual(run.score.data(self.base/"afterclose_health.json")["state"],"drained")


if __name__=="__main__":
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    unittest.main(verbosity=2)
