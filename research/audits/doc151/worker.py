"""One isolated full engine pass, Summit, Plan + Pressure, Entry, Entry + Plan + Pressure."""
import hashlib, json, os, sys, time, types, traceback
from pathlib import Path

TRIALS = ("plan_pressure","entry","entry_plan_pressure")
TRACK = {"conductor", *("trial_"+k for k in TRIALS)}
ASOF = "2026-12-21"
FIRST = "2026-10-17"

def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def write(p,d):
    tmp = p.with_suffix(".writing")
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=1,default=str),"utf8")
    os.replace(tmp,p)


def install(run,day):
    from apex import config, engine_main
    from apex.engine import conductor as C, summit as S, paper
    assert Path(config.DATA_DIR).resolve()==run.resolve()
    assert config.REPLAY_STEP_S == .1 and config.FILL_NEXT_PRINT and config.START_CAPITAL==100000
    assert config.LOT_SIZE==65 and C.RULE_TODAY and S.FROM==FIRST
    expected=S.rules_for("summit",ASOF)
    assert "iv_line" not in expected and "rest_brk" in expected
    config.SUMMIT_RULES_OFF={"iv_line":FIRST}
    config.SUMMIT_RULES_ON={"rest_brk":FIRST}
    config.SUMMIT_LEVEL_ALL_FROM=FIRST
    assert S.rules_for("summit",day)==expected
    assert config.SUMMIT_ENTRY_COMPARISON and config.SUMMIT_ENTRY_ENABLED and not config.SUMMIT_FEATURES
    assert "edge_clock" not in config.VARIANTS
    assert tuple(config.SUMMIT_TRIALS)==TRIALS
    assert not config.validate(),config.validate()
    from apex.engine.summit_policy import ManagedSummit
    gates=open(run/"gates.jsonl","w",encoding="utf8",buffering=1)
    original=paper.buyer_edge_gate
    def monitored(book,ctx,opt):
        reason=original(book,ctx,opt)
        if book.name in ("apex_edge","edge_clock"):
            gates.write(json.dumps(dict(book=book.name,t=ctx["now_s"],contract=opt["key"],
                variance=(ctx.get("edge") or {}).get("v_min30"),gamma=opt.get("gamma"),theta=opt.get("theta_min"),
                verdict=reason or "pass"),default=float)+"\n")
        return reason
    paper.buyer_edge_gate=monitored
    start=engine_main.Engine._start_day
    def begin(self,d):
        start(self,d)
        assert d==day and self.conductor.policy=="summit" and not getattr(self.conductor,"summit_fault",None)
        assert self.summit_entry is not None
        assert tuple(x["book"] for x in self.conductor.members)==S.BOOKS
        assert type(self.conductor) is C.AdaptiveConductor
        assert len(S.CROWD_BOOKS)==115 and not set(S.CROWD_BOOKS)&{"edge_clock","summit_turn"}
        for name in TRACK-{"conductor"}:
            sc=self.shadow_conductors[name]
            assert isinstance(sc,ManagedSummit) and sc.features==set(name[6:].split("_"))
            # Display notes carry the account name. Check all other member fields and guard order.
            def policy(c):
                return [{k:v for k,v in m.items() if k!="note"} for m in c.members], c.guards
            assert policy(sc)==policy(self.conductor)
        write(run/"started.json",dict(day=d,champion=self.champion,summit=self.conductor.members,
            rules=expected,exits=S.exit_rules_for("summit",d),guards=self.conductor.guards,comparisons=TRIALS,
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
                bid=o.get("bid"),ask=o.get("ask"),age=o.get("age"),levels=levels,
                quote_ns=int(snap["recv_ns"][j]),depth_ns=int(snap["depth_ns"][j]),
                depth_age=round(ctx["now_s"]-int(snap["depth_ns"][j])/1e9,7) if snap["depth_ns"][j] else None),default=float)+"\n")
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
    # The shared driver supplies the original comparison switch. Select only our four accounts.
    os.environ["APEX_SUMMIT_COMPARISON"]="entry"
    from apex import replay_batch as rb
    state=install(run,day)
    meta=dict(day=day,status="running",started=time.time(),runner=sha(Path(__file__)),tape=str(tape),
              parts={Path(f).name:sha(Path(f)) for f in rb.tape_parts(str(tape))},
              seed={f.name:sha(f) for f in run.glob("*/*.json*")})
    write(run/"run.json",meta)
    try:
        rb.child(str(tape),str(run/"engine.json"))
        j=json.loads((run/"engine.json").read_bytes())
        assert j["day"]==day and (run/"started.json").exists() and TRACK<=set(j["books"])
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
