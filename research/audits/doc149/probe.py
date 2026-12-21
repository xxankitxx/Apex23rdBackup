"""Separate 18 December diagnostic, with extra logging. Never used as a scoring input."""
import os,sys,time,datetime as dt,json
from pathlib import Path
from batch import seed, BASE,CODE,TICKS,ASOF,FIRST,sha
day="2026-12-18"
def main():
    p=BASE/'trace'/f'{day}_{time.time_ns()}'
    seed(day,p)
    for key in list(os.environ):
        if key.startswith('APEX_'):
            del os.environ[key]
    os.environ.update(APEX_FAST="1",APEX_DATA=str(p),APEX_RESEARCH=str(TICKS.parent/'research'),
            APEX_PORT="32148",APEX_POOL_ASOF=ASOF,APEX_SUMMIT_FROM=FIRST,APEX_RULE_TODAY="1",
            OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
    os.chdir(CODE)
    sys.path.insert(0,str(CODE))
    import worker
    assert sha(Path(worker.__file__))==sha(CODE/"worker.py")
    from apex import engine_main
    choose=engine_main.Engine._entry_choice
    log=(p/'choice.jsonl').open('w',encoding='utf-8',buffering=1)
    last={}
    def observe(self,b,ctx,gates):
        res=choose(self,b,ctx,gates)
        if b.name in ("apex_edge","spot_pb45"):
            fire,opt,why,msg=res
            now=ctx['now_s']
            t=str(self.now_dt)[11:19]
            if fire or ('12:25:04'<=t<='12:25:16' or '11:35:23'<=t<='11:35:33') and last.get(b.name)!=t:
                log.write(json.dumps(dict(book=b.name,t=now,time=t,spot=ctx.get('spot'),setup=b.ctl.get('pb_done'),
                        ratio=b.ctl.get('gt_ratio'),variance=(ctx.get('edge') or {}).get('v_min30'),fire=fire,
                        option=(opt or {}).get('key'),why=why,rejection=msg if not opt else None),default=str)+'\n')
                last[b.name]=t
        return res
    engine_main.Engine._entry_choice=observe
    gate=engine_main.paper.buyer_edge_gate
    def observe_gate(b,ctx,opt):
        v=gate(b,ctx,opt)
        if b.name=='apex_edge':
            log.write(json.dumps(dict(book=b.name,t=ctx['now_s'],gamma=opt.get('gamma'),theta_min=opt.get('theta_min'),
                    strike=opt.get('key'),variance=(ctx.get('edge') or {}).get('v_min30'),rejection=v),default=str)+'\n')
        return v
    engine_main.paper.buyer_edge_gate=observe_gate
    sys.argv=[str(CODE/'worker.py'),str(p),day,str(TICKS/(day+'.jsonl.gz'))]
    worker.main()
    log.close()
    main=next(BASE.glob(day+"*/engine.json")).parent
    assert (main/"depth.jsonl").read_bytes()==(p/"depth.jsonl").read_bytes()
    print('Matched full depth trace',sha(p/"depth.jsonl"))

if __name__=="__main__":
    main()
