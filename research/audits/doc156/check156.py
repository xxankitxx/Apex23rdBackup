"""No tape or socket. Exercise frozen research plumbing, real control functions and edge cases."""
import datetime as dt
import json
import os
from pathlib import Path
import sys
import subprocess
import tempfile
from types import SimpleNamespace as NS
from unittest.mock import patch

import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DAY = "2026-12-21"
EXAMPLES = HERE.parent/"doc155/first_three"
T = 1797827380
K = "NIFTY|OPT|2026-12-22|25600|CE"
M = K[:-2]+"PE"


def context(t,px=100,ask=None,n=5000):
    ask=ask or px+.2
    snap = dict(recv_ns=[t*10**9],depth_ns=[t*10**9],aqty=[n],bqty=[n],
                bid=[25600],ask=[25601],apx=[[ask,ask+1]],aq=[[n,65]],
                bpx=[[px,px-1]],bq=[[n,65]])
    return dict(now_s=t,now_dt=dt.datetime.fromtimestamp(t),entry_snap=snap,
                _m=NS(snap=snap),entry_fid=0,fut_age=0,fut=25600,spot=25600,domino={},
                by_key={K:dict(id=0,bid=px,ask=ask,age=0,rr="CE",strike=25600,ltp=px),
                        M:dict(id=1,bid=95,ask=96,age=0,rr="PE")},
                summit_peers=dict(bank=-1,fin=-1,basket=-1,coverage=.8))


def check(folder):
    for k in list(os.environ):
        if k.startswith("APEX_"):
            os.environ.pop(k)
    os.environ.update(APEX_DATA=str(folder),APEX_FAST="1",APEX_SUMMIT_COMPARISON="entry",
        APEX_POOL_ASOF=DAY,APEX_RULE_TODAY="1",APEX_SUMMIT_FROM="2026-10-17",
        APEX_RESEARCH=str(ROOT/"data/research"),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
    import worker156 as W
    sys.path.append(str(ROOT))
    W.worker.install(folder,DAY)
    from apex import config
    from apex.engine import conductor as C, paper, summit as S
    from apex.engine.summit_entry import Frame
    from policy import (Candidate, confirmation, peer_count, quote, reentry_ok, vulnerable, VARIANTS)
    books={k:paper.Book(k,p,DAY) for k,p in config.VARIANTS.items()}
    primary=C.live_conductor(DAY,list(books))
    eng=NS(books=books,conductor=primary)
    s=W.Study()
    s.start(eng,DAY)
    ctx=context(T)
    s.step(eng,ctx)
    assert len(s.accounts)==len(VARIANTS) and not any(k.startswith("d156_") for k in books)
    assert books[S.ORB].p["lock_pct"]==18 and books[S.ORB].p["lock_trail_pct"]==10
    assert quote(ctx,K,975,True)["px"]==100.2
    assert quote(ctx,K,975)["remaining"]==4025
    z=context(T,n=65)
    assert quote(z,K,130)["px"]==99.5 and "issue" in quote(z,K,195)
    z["entry_snap"]["bpx"][0][1]=101
    assert "issue" in quote(z,K,130)
    z["entry_snap"]["depth_ns"][0]=(T-6)*10**9
    assert "stale" in quote(z,K,130)["issue"]
    assert "issue" in quote(dict(ctx,risk_only=True),K,65)
    assert "issue" in quote(dict(ctx,blackout={"on":True}),K,65)
    assert peer_count(dict(ctx,summit_peers=dict(bank=1,fin=None,basket=1,coverage=.69)),1)==(1,0)
    e=json.loads((EXAMPLES/"reentry.json").read_bytes())["events"]
    pe=e["conductor_m"][0]
    confirmed=e["conductor"][1]["reading"]
    assert reentry_ok(dict(now_s=pe["t"]),pe,confirmed)
    assert not reentry_ok(dict(now_s=pe["t"]+1),pe,confirmed)
    assert not reentry_ok(dict(now_s=pe["t"]),pe,dict(confirmed,backing=1))
    assert not reentry_ok(dict(now_s=pe["t"]),pe,dict(confirmed,**{"15":dict(confirmed["15"],cover=.01)}))
    weak=json.loads((EXAMPLES/"decisions.json").read_bytes())["trades"][1]
    assert " pb " in weak["why"] and vulnerable(weak["entry_model"])
    assert not vulnerable(confirmed)
    frames={T-lag:Frame(T-lag,25590,{K:(95,96,12),M:(101,102,12)}) for lag in (15,60)}
    ctx.update(entry_tape=NS(frames=frames),summit_peers=dict(bank=1,fin=1))
    pe=dict(t=T,key=K,why="COUNCIL NOISE BREAK up")
    assert reentry_ok(ctx,pe,confirmation(ctx,K))
    c,b=s.accounts["reentry"]
    denial=e["conductor"][0]["why"]
    with patch.object(C.AdaptiveConductor,"_summit_admit",return_value=denial):
        with patch.object(S,"refuse",return_value="second rule") as veto:
            assert c._summit_admit(dict(book=S.BRK),pe,b,books,ctx)==denial
            assert "cheaper" not in veto.call_args.args[6]
            veto.return_value=None
            assert c._summit_admit(dict(book=S.BRK),pe,b,books,ctx) is None
            assert c._summit_admit(dict(book=S.ORB),pe,b,books,ctx)==denial
    frames.pop(T-60)
    assert confirmation(ctx,K) is None

    def opened(label,src):
        c,b=s.accounts[label]
        b=paper.Book(b.name,b.p,DAY)
        if src==S.LEAD:
            c.bounces[K,T]=weak["entry_model"]
        source=dict(t_in=T,dir=1,key=K,entry=100,entry_ask=100,entry_bid=99,
                    rr="CE",id=0,fut_in=25600,spot_in=25600,best=25600,expiry="2026-12-22",
                    orb={"stop":25500},why=weak["why"] if src==S.LEAD else "synthetic")
        p=c._open(b,source,context(T,99,100),dict(book=src,t=T))
        assert p and p["qty"]==975 and "study156" not in source
        return c,b
    c,b=opened("reentry",S.BRK)
    assert b.pos["exception156"]
    c,b=opened("lock",S.ORB)
    orig=b.p
    with patch.object(paper,"check_exit",side_effect=lambda book,ctx: (None if book.p["lock_pct"]==0 else 1)):
        c._follow(b,books,context(T+1))
    assert b.p is orig and books[S.ORB].p["lock_pct"]==18
    def tick(i,px):
        return c._own_exit(b,books,context(T+i,px),b.pos["src"])
    tick(1,117.95)
    assert not b.pos["study156"].get("armed")
    tick(2,118)
    tick(3,120)
    tick(4,108)
    assert b.pos["study156"]["signal"]==T+4
    stale=context(T+5,110)
    stale["by_key"][K]["age"]=.1
    assert not c._own_exit(b,books,stale,S.ORB)
    assert tick(6,106)[1]["exit"]==106
    assert b.capital==105850
    c,b=opened("bounce",S.LEAD)
    tick(15,99)
    assert not tick(30,98)
    assert tick(31,97)[1]["reason"]=="D156 bounce"
    c,b=opened("combined",S.LEAD)
    tick(15,101)
    tick(30,97)
    assert b.pos["study156"]["disabled"] and not b.trades
    c,b=opened("lock_bounce",S.LEAD)
    tick(17,96)
    assert b.pos["study156"]["disabled"]
    assert W.snapshot(context(T),"test",b.pos,"buy")["levels"][0][1]==5000
    # Real paper engine exits still pre-empt the independent bid lock.
    c,b=opened("lock_reentry",S.ORB)
    c.step(b,books,context(T+1,89))
    assert b.pos["pending"]["reason"].startswith("STOP (premium")
    c.step(b,books,context(T+2,88))
    assert b.trades[-1]["exit"]==88 and not b.pos
    c,b=opened("lock_bounce",S.ORB)
    c.step(b,books,dict(context(T+1,101),spot=25499))
    assert "opening range" in b.pos["pending"]["reason"]
    c.step(b,books,context(T+2,100))
    assert b.trades[-1]["reason"].startswith("STOP")
    c,b=opened("combined",S.ORB)
    for i,px in enumerate([120,108,107],1):
        c.step(b,books,context(T+i,px))
    assert b.trades[-1]["reason"]=="D156 lock" and b.trades[-1]["exit"]==107
    # Drive the full observer group. The reference must stay with the source
    # while L takes an earlier exit. No private account can close the source.
    batch=W.Study()
    batch.start(eng,DAY)
    src=books[S.ORB]
    src.pos=dict(t_in=T,trigger_t=T-1,dir=1,key=K,entry=100,entry_ask=100,entry_bid=99,
                 rr="CE",id=0,fut_in=25600,spot_in=25600,best=25600,expiry="2026-12-22",
                 orb={"stop":25500},why="synthetic",qty=975,lots=15,time_in="09:59:40")
    for b in [batch.primary]+[v[1] for v in batch.accounts.values()]:
        b.ctl["owner"]=dict(book=S.ORB,t=T-1,key=K)
    for i,px in enumerate([99,120,108,107,103]):
        z=context(T+i,px,100 if not i else None)
        if i==4:
            assert src.pos and batch.primary.pos and not batch.accounts["combined"][1].pos
            paper.close_trade(src,z,px,"test source",z["by_key"][K])
        primary.step(batch.primary,books,z)
        batch.step(eng,z)
    W.worker.write(folder/"run.json",dict(parts={}))
    result=batch.result(folder,DAY)
    assert len(batch.evidence)==20 and len(result["accounts"])==10
    for label,book in result["accounts"].items():
        assert book["trades"][0]["exit"]==(107 if "L" in VARIANTS[label] else 103)
    W.worker.write(folder/"d156.json",result)
    assert len(json.loads((folder/"d156.json").read_bytes())["accounts"])==10
    print("PASS: frozen configuration, all account types, depth, delays, veto scope, captured triggers, ORB and rebound exits.")


if __name__=="__main__":
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    if len(sys.argv)==3 and sys.argv[1]=="--child":
        check(Path(sys.argv[2]))
    else:
        # The frozen installer keeps JSONL descriptors open until child exit.
        with tempfile.TemporaryDirectory(prefix="check156-") as p:
            child=subprocess.run([sys.executable,"-B",__file__,"--child",p],capture_output=True,text=True,
                                 creationflags=subprocess.IDLE_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW)
            print(child.stdout,child.stderr)
            child.check_returncode()
