"""Offline four-account timing, profiler and output fingerprint. No broker or recorded feed."""
import argparse, cProfile, collections, hashlib, json, math, os, pstats, sys, tempfile, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
clock=time.perf_counter_ns


def run(out, count, profile):
    import numpy as np
    from apex import config
    from tests import test_wp2 as fixture
    from apex.engine import learning, paper, summit, indpanel
    assert Path(config.DATA_DIR).resolve()!=ROOT/"data" and config.SUMMIT_LIVE_PARALLEL
    os.environ["APEX_DATA"]=config.DATA_DIR
    indpanel.LIVE_DIR=str(Path(config.DATA_DIR)/"ui")
    Path(indpanel.LIVE_DIR).mkdir()
    config.FILL_NEXT_PRINT=True
    state=learning.load_state()
    state["champion"]="conductor"
    learning.load_state=lambda:state
    fixture.EXP="2026-12-22"
    fixture.STRIKES=tuple(range(24750,25800,50))
    rig=fixture.Rig("perf153","2026-12-21")
    eng=rig.eng
    times=collections.defaultdict(list)
    digest=hashlib.sha256()
    def fingerprint(x):
        digest.update(json.dumps(x,sort_keys=True,default=str,separators=(",",":")).encode())
    def summary(xs):
        return {k:round(float(v),4) for k,v in zip(("p50","p95","p99","mean","max"),
                [*np.percentile(xs,(50,95,99)),np.mean(xs),max(xs)])}
    try:
        rig.warm(25240.)
        key=f"NIFTY|OPT|{fixture.EXP}|25200|CE"
        names=config.SUMMIT_LIVE_BOOKS
        src=eng.books[summit.BRK]
        paper.request_entry(src,eng.ctx,eng.ctx["by_key"][key],"NOISE brk")
        eng._conductor_step(eng.ctx)
        for name in names[1:]:
            eng.shadow_conductors[name].step(eng.books[name],eng.books,eng.ctx)
        rig.step(25241.,20)
        assert all(eng.books[k].pos for k in names)
        assert paper.save_flush()
        prof=cProfile.Profile() if profile else None
        if prof: prof.enable()
        for j in range(count):
            rig.now+=.1
            rig.write(25241.+2*math.sin(j/33)+.25*math.sin(j/3))
            r=rig.t.rows
            used=len(eng.items)
            r["depth_ns"][:used]=int((rig.now-.1)*1e9)
            for i in range(5):
                for k in ("aq","bq","ao","bo"):
                    r[k][:used,i]=(j+i)%17+3
                r["apx"][:used,i]=r["ask"][:used]+i*.05
                r["bpx"][:used,i]=r["bid"][:used]-i*.05
            eng._ph={}
            start=clock()
            eng.step()
            stepped=clock()
            if j%5==0:
                eng.publish()
            end=clock()
            times["step"].append((stepped-start)/1e6)
            times["cycle"].append((end-start)/1e6)
            if j%5==0:
                times["publish"].append((end-stepped)/1e6)
                data=json.loads(eng.blob.read()[1])
                fingerprint([data.get("conductor"),data.get("pos",{}).get("win_chance") if data.get("pos") else None])
            for k,v in eng._ph.items():
                if k.startswith("step:"):
                    times[k].append(v*1000)
        if prof:
            prof.disable()
            with out.with_suffix(".profile.txt").open("w",encoding="utf8") as stream:
                pstats.Stats(prof,stream=stream).strip_dirs().sort_stats("tottime").print_stats(35).sort_stats("cumulative").print_stats(42)
        assert not eng._err_t,eng._err_t
        assert paper.save_flush()
        for k in names:
            b=eng.books[k]
            fingerprint((k,b.capital,b.pos,b.trades))
        result=dict(steps=count,rows=len(eng.items),books=len(eng.books),publications=len(times["publish"]),
                    digest=digest.hexdigest(),timing_ms={k:summary(v) for k,v in times.items()})
        out.write_text(json.dumps(result,indent=2),"utf8")
        print(result["digest"],result["timing_ms"]["cycle"])
    finally:
        for obj in ("eplog","watch","ideas","ledger","missed"):
            close=getattr(getattr(eng,obj,None),"close",None)
            if close: close()
        rig.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    parser.add_argument("--steps",type=int,default=700)
    parser.add_argument("--profile",action="store_true")
    a=parser.parse_args()
    for key in list(os.environ):
        if key.startswith("APEX_"): del os.environ[key]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.environ.update(APEX_DATA=folder,APEX_RESEARCH=folder,APEX_SUMMIT_DIR=folder,APEX_PORT="32676",
                          PYTEST_CURRENT_TEST="offline performance",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
        import run_apex
        run_apex.live_policy_defaults(os.environ)
        run(a.out,a.steps,a.profile)
