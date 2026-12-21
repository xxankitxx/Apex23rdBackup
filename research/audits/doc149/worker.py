"""One isolated full engine pass, three requested accounts and predefined research controls."""
import hashlib, json, os, sys, time, types, traceback
from pathlib import Path

PAIR = ("apex_edge","spot_orb45")
TRIO = PAIR + ("rev_fbreak",)
POOLS = {"audit_pair":PAIR, "audit_trio":TRIO,
         "audit_reclaim":TRIO+("reclaim",), "audit_confirm":TRIO+("confirmed",),
         "audit_with_leader":PAIR+("ts_c20_9y",)}
TRACK = set(POOLS)|{"conductor","reclaim","confirmed"}
ASOF = "2026-12-18"
FIRST = "2026-10-17"

def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def write(p,d):
    tmp = p.with_suffix(".writing")
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=1,default=str),"utf8")
    os.replace(tmp,p)


def install(run,day):
    import numpy as np
    from apex import config, engine_main
    from apex.engine import conductor as C, summit as S, paper
    from apex.engine.council import rev_fbreak
    assert Path(config.DATA_DIR).resolve()==run.resolve()
    assert config.REPLAY_STEP_S == .1 and config.FILL_NEXT_PRINT and config.START_CAPITAL==100000
    assert config.LOT_SIZE==65 and C.RULE_TODAY and S.FROM==FIRST
    expected=S.rules_for("summit",ASOF)
    assert "iv_line" not in expected and "rest_brk" in expected
    config.SUMMIT_RULES_OFF={"iv_line":FIRST}
    config.SUMMIT_RULES_ON={"rest_brk":FIRST}
    config.SUMMIT_LEVEL_ALL_FROM=FIRST
    assert S.rules_for("summit",day)==expected
    # Strictly causal observation. An old range breach that fails quickly may cause trapped traders to unwind.
    class Reclaim(rev_fbreak.Strategy):
        confirm=False
        SL,TP,HOLD=.10,.20,1800
        p={"sl":SL,"hold":HOLD}
        def on_second(self,i,D,pos):
            if self.day!=D.day:
                self.day=D.day
                self.armed=None
                self.last_exit=-10000
                self.used=set()
            if pos is not None:
                self.armed=None
                if i>=D.i_at(15,20):
                    return ("SELL","flatten")
                return self._exit(i,D,pos)
            if i<900 or not D.fwd_fresh[i]:
                return
            f=float(D.fwd[i])
            if self.armed:
                sg,level,at,scale,ext=self.armed
                ext=max(ext,sg*(f-level))
                self.armed=(sg,level,at,scale,ext)
                if i-at>180:
                    self.armed=None
                    return
                if sg*(f-level)>-.5*scale:
                    return
                self.armed=None
                side="PE" if sg==1 else "CE"
                k=self._pick(i,D,side)
                if k is None:
                    return
                if self.confirm:
                    # Verify one side's premium is actually falling while the other can be sold above its old ask.
                    a=D.col.get((int(k),side))
                    b=D.col.get((int(k),"CE" if side=="PE" else "PE"))
                    if a is None or b is None or not D.fwd_fresh[i-15]:
                        return
                    for j in (a,b):
                        for r in (i-15,i):
                            if not (0<=D.age[r,j]<=2 and 0<D.bid[r,j]<=D.ask[r,j]):
                                return
                    if not (D.bid[i,a]>D.ask[i-15,a] and D.ask[i,b]<D.bid[i-15,b]):
                        return
                    if not sg*(D.fut[i]-D.fut[i-15])<0:
                        return
                return ("BUY",k,side,f"reclaim {level:.1f} excursion {ext:.1f} in {i-at}s scale {scale:.1f} confirm {self.confirm}")
            if i%5 or i>=D.i_at(15,20):
                return
            fresh=D.fwd_fresh[i-900:i]
            if np.count_nonzero(fresh)<810:
                return
            old=D.fwd[i-900:i][fresh]
            z=D.fwd[i-900:i:15]
            diff=np.diff(z)
            diff=diff[np.isfinite(diff)]
            if len(diff)<48:
                return
            scale=max(3.,float(np.median(abs(diff)))*1.4826)
            for sg,level in ((1,float(old.max())),(-1,float(old.min()))):
                key=(sg,round(level/5))
                if sg*(f-level)>=.5*scale and key not in self.used:
                    self.armed=(sg,level,i,scale,sg*(f-level))
                    self.used.add(key)
                    break
    class Confirmed(Reclaim):
        confirm=True
    for b,cls in (("reclaim",Reclaim),("confirmed",Confirmed)):
        m=types.ModuleType("apex.engine.council."+b)
        m.Strategy=cls
        sys.modules[m.__name__]=m
        config.VARIANTS[b]=dict(config.VARIANTS["rev_fbreak"],council=b)
    for b in POOLS:
        p=dict(config.VARIANTS["conductor_four"],shadow_policy="four",regime_mode=False)
        config.VARIANTS[b]=p
    start=engine_main.Engine._start_day
    def begin(self,d):
        start(self,d)
        assert d==day and self.conductor.policy=="summit" and not getattr(self.conductor,"summit_fault",None)
        assert tuple(x["book"] for x in self.conductor.members)==S.BOOKS
        for name,books in POOLS.items():
            sc=C.Conductor(d,list(self.books),name=name)
            sc.members=[dict(book=b,rule=None,tier=1,standing="full") for b in books]
            sc.guards=[]
            assert not sc.regime_mode and all(b in self.books for b in books)
            self.shadow_conductors[name]=sc
        write(run/"started.json",dict(day=d,champion=self.champion,summit=self.conductor.members,
            rules=expected,exits=S.exit_rules_for("summit",d),guards=self.conductor.guards,comparisons=POOLS,
            previous_ranges=S.prev_ranges(S.folder(),d),crowd_missing=[b for b in S.CROWD_BOOKS if b not in self.books]))
    engine_main.Engine._start_day=begin
    # Preserve order book depth at actual simulated arrival, with age and quotes for audit.
    depth=open(run/"depth.jsonl","w",encoding="utf8",buffering=1)
    def capture(book,t,ctx,kind):
        try:
            o=ctx["by_key"][t["key"]]
            snap=ctx["_m"].snap
            j=o["id"]
            p,q=("apx","aq") if kind=="buy" else ("bpx","bq")
            levels=[[float(a),int(b)] for a,b in zip(snap[p][j],snap[q][j]) if a>0 and b>0]
            depth.write(json.dumps(dict(book=book,kind=kind,t=ctx["now_s"],tin=t["t_in"],key=t["key"],
                bid=o.get("bid"),ask=o.get("ask"),age=o.get("age"),levels=levels),default=float)+"\n")
        except Exception as e:
            depth.write(json.dumps(dict(book=book,kind=kind,tin=t["t_in"],error=repr(e)))+"\n")
    open_=C.Conductor._open
    def buy(self,cb,spos,ctx,own):
        t=open_(self,cb,spos,ctx,own)
        if t and cb.name in TRACK:
            capture(cb.name,t,ctx,"buy")
        return t
    C.Conductor._open=buy
    close_=paper.close_trade
    def sell(book,ctx,*args,**kw):
        t=close_(book,ctx,*args,**kw)
        if t and book.name in TRACK:
            capture(book.name,t,ctx,"sell")
        return t
    paper.close_trade=sell
    open_p=paper.open_trade
    def source_buy(book,ctx,*args,**kw):
        t=open_p(book,ctx,*args,**kw)
        if t and book.name in ("reclaim","confirmed"):
            capture(book.name,t,ctx,"buy")
        return t
    paper.open_trade=source_buy
    tick=engine_main.Engine.tick
    state={"steps":0}
    def observed(self,*a,**kw):
        value=tick(self,*a,**kw)
        state["steps"]+=1
        if state["steps"]%2500==0 or state["steps"]==25:
            write(run/"pulse.json",dict(steps=state["steps"],market=str(self.now_dt),wall=time.time(),
                accounts={k:[len(v.trades),v.capital] for k,v in self.books.items() if k in TRACK}))
        return value
    engine_main.Engine.tick=observed
    return state


def main():
    run=Path(sys.argv[1]).resolve()
    day=sys.argv[2]
    tape=Path(sys.argv[3]).resolve()
    sys.path.insert(0,str(Path(__file__).parent))
    sys.path.append(str(tape.parents[2]))
    assert Path(os.environ["APEX_DATA"]).resolve()==run and run.name.startswith(day)
    from apex import replay_batch as rb
    state=install(run,day)
    meta=dict(day=day,status="running",started=time.time(),runner=sha(Path(__file__)),tape=str(tape),
              parts={Path(f).name:sha(Path(f)) for f in rb.tape_parts(str(tape))},
              seed={f.name:sha(f) for f in run.glob("*/*.json*")})
    write(run/"run.json",meta)
    try:
        rb.child(str(tape),str(run/"engine.json"))
        j=json.loads((run/"engine.json").read_bytes())
        assert j["day"]==day and (run/"started.json").exists() and set(POOLS)<=set(j["books"])
        assert j["ran_with"]["champion"]=="conductor"
        data=json.loads((run/"paper"/(day+".json")).read_bytes())
        meta["results"]={k:dict(orders=len(data[k]["trades"]),balance=data[k]["capital"],open=bool(data[k]["pos"])) for k in sorted(TRACK)}
        meta["status"]="complete"
    except BaseException:
        meta.update(status="error",error=traceback.format_exc())
        raise
    finally:
        meta.update(ended=time.time(),steps=state["steps"])
        write(run/"run.json",meta)


if __name__=="__main__":
    main()
