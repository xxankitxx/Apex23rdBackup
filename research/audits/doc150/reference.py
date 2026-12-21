"""Control-only full-engine pass on the unmodified Doc 149 snapshot without audit accounts."""
import os, sys, time
from pathlib import Path
import batch
from worker import ASOF, FIRST, write, sha

def run(day):
    folder=batch.BASE.parent
    code=folder/'doc149/code'
    batch.SEED=folder/'doc149/seed'
    p=folder/'doc150_control'/(day+'_'+str(time.time_ns()))
    batch.seed(day,p)
    for key in list(os.environ):
        if key.startswith("APEX_"):
            del os.environ[key]
    os.environ.update(APEX_FAST="1",APEX_DATA=str(p),APEX_RESEARCH=str(batch.ROOT/"data/research"),
        APEX_PORT="32874",APEX_POOL_ASOF=ASOF,APEX_SUMMIT_FROM=FIRST,APEX_RULE_TODAY="1",
        OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
    os.chdir(code)
    sys.path.insert(0,str(code))
    from apex import config,replay_batch as rb
    from apex.engine import summit
    expected=summit.rules_for('summit',ASOF)
    config.SUMMIT_RULES_OFF={"iv_line":FIRST}
    config.SUMMIT_RULES_ON={"rest_brk":FIRST}
    config.SUMMIT_LEVEL_ALL_FROM=FIRST
    assert summit.rules_for("summit",day)==expected
    assert not any(key.startswith(('trial_','audit_')) for key in config.VARIANTS)
    assert Path(config.__file__).resolve().parent==code/'apex'
    tape=batch.TICKS/(day+".jsonl.gz")
    rb.child(str(tape),str(p/'engine.json'))
    write(p/'complete.json',dict(day=day,code=sha(code/'apex/engine_main.py'),tape=sha(tape),
                                 paper=sha(p/'paper'/(day+'.json'))))

if __name__=='__main__':
    run(sys.argv[1])
