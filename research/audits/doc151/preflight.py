"""No tick data, no orders, no engine replay. Check the frozen study and historical targets."""
from pathlib import Path
import csv, json, os, subprocess, sys, tempfile
import run
import report151 as r
from worker import ASOF, FIRST, sha, write

def check():
    run.freeze()
    assert not run.closed(run.START-run.dt.timedelta(seconds=1))
    assert run.closed(run.START)
    assert not run.closed(run.START+run.dt.timedelta(hours=18))
    old,ref=r.benchmark()
    summary={}
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        run.score.OUT=root/"output"
        historical=run.score.data(run.BASE.parent/"doc150/coverage.json")
        assert len(historical["days"])==42
        for d in historical["days"]:
            path=root/d
            run.batch.seed(d,path)
            target=next((run.BASE.parent/'doc150').glob(d+"*/engine.json")).parent
            hashes={p.name:sha(p) for p in path.glob("*/*.json*")}
            assert hashes==run.score.data(target/'run.json')['seed'],d
        for z in old:
            z["tin"]=float(z["tin"])
        assert r.controls(old)[0]==0
        observed=[dict(t,account=r.E) for t in old if t['account']==r.C]
        pairs=[p for p in r.assess(ref,observed,set()) if p["account"]==r.E]
        assert len(pairs)==237 and all(x["entered"] for x in pairs)
        assert sum(x["runner"] and x["still_runner"] for x in pairs)==32
        assert sum(x["new_stall"] for x in pairs)==43
        chosen=next(t for t in observed if r.stalled(t))
        observed.remove(chosen)
        trigger=chosen["day"],r.E,chosen["source"],chosen["contract"],float(chosen["trigger_t"] or chosen["tin"])
        pairs=r.assess(ref,observed,{trigger})
        assert sum(p["direct_veto"] is True and not p["entered"] and p["non_mover"] for p in pairs)==1
        folder=root/ASOF
        run.batch.seed(ASOF,folder)
        profile=run.score.data(folder/'learning/noise_band.json')["days"][ASOF]
        assert profile["to"]=="2026-12-18"
        assert all(d<ASOF for d in run.score.data(folder/"summit/ranges.json"))
        env={k:v for k,v in os.environ.items() if not k.startswith("APEX_")}
        env.update(APEX_DATA=str(folder),APEX_FAST="1",APEX_SUMMIT_COMPARISON="entry",
                   APEX_POOL_ASOF=ASOF,APEX_SUMMIT_FROM=FIRST,APEX_RULE_TODAY="1",
                   APEX_RESEARCH=str(run.ROOT/"data/research"),PYTHONIOENCODING="utf8")
        command="""
import sys,os
from pathlib import Path
sys.path.append(sys.argv[1])
import worker
worker.install(Path(os.environ["APEX_DATA"]),worker.ASOF)
from apex import config
from apex.engine.summit_policy import ManagedSummit
from apex.engine import summit
for f in worker.TRIALS:
    s=ManagedSummit(worker.ASOF,list(config.VARIANTS),"trial_"+f,f,log_dir=None)
    assert tuple(x["book"] for x in s.members)==summit.BOOKS
    assert "trial_"+f in config.SUMMIT_AUXILIARY
    assert "trial_"+f not in summit.CROWD_BOOKS
print("Frozen four-account configuration loaded. No tapes opened.")
"""
        subprocess.run([sys.executable,"-B","-c",command,str(run.ROOT)],cwd=run.batch.CODE,env=env,check=True)
        summary.update(historical_seed_matches=42,archived_summit_trades=len(ref),
                       non_movers=sum(map(r.stalled,ref.values())),runners=sum(map(r.runner,ref.values())),
                       prior_profile_date=profile["to"],earliest_start=run.START.isoformat(),
                       snapshot=sha(run.BASE/"frozen.json"),new_replays_started=0)
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    check()
