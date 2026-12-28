"""Agent 15's page: the 24 Dec trades on port 8815, words of every panel made by the engine's own functions, remarks from the tape.
Reuses agent 03's page shim (read only). Nothing in apex/ changes."""
import sys,os,json,re,time,datetime,types
sys.path.insert(0,r"D:/ApexOptions"); os.chdir(r"D:/ApexOptions")
F=r"D:/ApexOptions/research/ui30/agents/15_work/base_srv.py"
src=open(F,encoding="utf-8").read().replace("P.run_preview(8803)","")
G={"__file__":F,"__name__":"rig"}; exec(compile(src,F,"exec"),G)
P=G["P"]; P._make_samples=lambda *a,**k:None; base=P.build_sample_state
from apex import config
from apex.engine import voice as V, decision_commentary as DC, conditions as CN
day="2026-12-24"; L=lambda f:[json.loads(x) for x in open(f"data/paper/{f}_{day}.jsonl",encoding="utf-8")]
CM=L("commentary"); RD=[x for x in L("readings") if x.get("held")]; CD=L("conductor"); PA=[x for x in CD if x.get("event")=="path"]
TR={"a":("09:28:57",25500,"PE",11,136.15,135.70),"c":("11:06:54",25400,"PE",13,154.05,154.06)}
NAME={"hw":"heavyweights","breadth":"breadth","bank":"Bank Nifty","nifty":"Nifty","avg":"average price"}
SEL={"w":"a","off":240,"t0":time.time()}
def build(t):
    s=base(t)
    if not s.get("pos"): return s
    tin,k,rr,lots,ent,paid=TR[SEL["w"]]
    e=next(x for x in CD if x.get("event")=="entry" and x["time"]==tin); now=e["t"]+SEL["off"]+(time.time()-SEL["t0"])%50
    pa=min((x for x in PA if x["key"]==e["key"]),key=lambda x:abs(x["t"]-now)); bid=pa["bid"]
    p=s["pos"]; dt=datetime.datetime.fromtimestamp(now,G["IST"])
    m=[int(v) for v in re.findall(r"(?:stop|target) (\d+)",e["why"])]
    pb=[float(v) for v in re.findall(r"impulse ([\d.]+) -> ([\d.]+)",e["why"])[0]]
    p.update(key=e["key"],strike=k,rr=rr,dir=-1,lots=lots,qty=lots*65,entry=ent,fill_entry=paid,bid=bid,last=pa["last"],t_in=e["t"],time_in=tin,hold_s=now-e["t"],
        pnl_pts=round(pa["last"]-ent,2),pnl_rs=round((pa["last"]-ent)*lots*65),ret_pct=pa["ret_pct"],best_prem=pa["best_prem"],peak_pts=pa["best_prem"]-ent,
        pb=dict(origin=pb[0],ext_px=pb[1],rng=abs(pb[0]-pb[1])),stop_spot=pb[0],why=e["why"],pending=None,exit_plan="source",true_fill=True)
    o=dict(bid=bid,ask=round(bid+.35,2),age=.3,delta=-.55,key=e["key"])
    ctx=dict(now_s=now,now_dt=dt.replace(tzinfo=None),by_key={e["key"]:o},fut_age=.2,spot_age=.2,blackout={},expiry=None,w0="2026-12-29",day=day)
    v=V.Voice.__new__(V.Voice); v._level_pk=None; v._level=(None,None,0.0)
    h=v._hold(ctx,p,now)
    r=min((x for x in RD if abs(x["held"]["t_in"]-e["t"])<2),key=lambda x:abs(x["ts"]-now)); c=[d for _,d in r["held"]["conditions"]]
    st="FAVOUR" if sum(c)>=3 else "AGAINST" if sum(c)<=-3 else "MIXED"
    h["cond"]=dict(score=sum(c),state=st,readings=[dict(key=a,name=NAME[a],dir=d,text="") for a,d in r["held"]["conditions"]],first={},record=CN.record(st) if st!="MIXED" else None)
    n=r["now"]; from_side=n["side"]
    vv=dict(v=1,time=dt.strftime("%H:%M:%S"),mode="HOLDING",hold=h,capital=100000,day=dict(trades=0,won=0,pnl_rs=0),recent=[],
        now=dict(score=n["score"],side=from_side,expiry=False,readings=[dict(name=a,dir=d,text="") for a,d in n["readings"]],record=None,buy=None))
    DC.pair_commentary(vv,None,ctx,types.SimpleNamespace(pos=p,trades=[]),types.SimpleNamespace(policy="pair"),now)
    tid=round(e["t"]); mine=[x for x in CM if x.get("trade_id")==tid and x["t"]<=now]
    items=[x for x in mine if x.get("text") and x["kind"]!="review"][::-1][:40]; ver=[x for x in mine if x["kind"]=="verdict"][-1]
    s.update(voice=vv,commentary=dict(trade_id=tid,verdict=dict(level=ver["level"],state=ver["level"],score=ver["score"],reason=ver["reason"],since=ver["time"]),items=items,review=None,
        entry_card=dict(grade=None,lines=[x for x in mine if x["kind"]=="entry_card"][0]["lines"]),review_card=None,n_today=len(items),eval_ms=3.1),
        now=dt.strftime("%Y-%m-%d %H:%M:%S"),published_s=now,gateway_time_s=now+.05,engine_ok_s=now)
    wc=dict(p["win_chance"]); wc.update(r["held"]["win_chance"]); p["win_chance"]=wc; s["pos"]=p; s["conductor"]["src"]="apex_edge"
    G["CUR"].update(at=now,p=p,held=True)
    return s
P.build_sample_state=build
def sel(w:str,off:int): SEL.update(w=w,off=off,t0=time.time()); return SEL
P.app.add_api_route("/sel/{w}/{off}",sel); rs=P.app.router.routes; rs[:0]=[rs.pop()]
CC={}; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); ol=G["live"]
def live2(name:str):
    from fastapi.responses import JSONResponse
    if name.startswith("side_watch"): return side()
    c=G["CUR"].get("p")
    if name.startswith("trade_card") and c:
        import card24
        e=next(x for x in CD if x.get("event")=="entry" and x["key"]==c["key"]); k=(e["t"],int(c["hold_s"]//10))
        if CC.get("k")!=k: CC.update(k=k,d=card24.card(e,e["t"]+c["hold_s"],c["hold_s"]))
        return JSONResponse(dict(CC["d"],made=int(G["CUR"]["at"]/5)*5.0))
    r=ol(name)
    try: d=json.loads(r.body)
    except Exception: return r
    c=G["CUR"].get("p")
    if name.startswith(("trade_card","agree")) and c: d["trade"].update(strike=c["strike"],time_in=c["time_in"],entry=c["entry"]); return JSONResponse(d)
    return r
def side():
    d=json.load(open("apex/static/live/side_watch.json",encoding="utf-8")); d["made"]=time.time()
    w=min(RD,key=lambda x:abs(x["ts"]-G["CUR"].get("at",0)))["watch"]; d.update(calls=w["CE"],puts=w["PE"]); return d
P.app.add_api_route("/static/live/{name}",live2); rs=P.app.router.routes; rs[:0]=[rs.pop()]
if __name__=="__main__":
    if len(sys.argv)>1:
        SEL.update(w=sys.argv[1],off=int(sys.argv[2])); s=build(60); sys.stdout.reconfigure(encoding="utf-8")
        h=s["voice"]["hold"]; print(s["voice"]["headline"],"|",s["voice"]["commentary"]); print(json.dumps({k:h[k] for k in ("level","nearest","exits","ret_pct","acct_ret_pct","bid","cond","record")},ensure_ascii=False,indent=0)); print(s["commentary"]["verdict"])
    else: P.run_preview(8815)
