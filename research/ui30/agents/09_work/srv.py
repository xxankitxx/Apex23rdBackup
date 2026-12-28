"""Own copy of the preview on 8809 with a LIVE-shaped state built from the recorded trade of 24 Dec 09:28 (25500 put,
Pullback, 715 units) and its recorded six-row readings. Lower panels without a source stay as they are. Nothing in apex/ is changed."""
import sys,os,json,time,datetime,copy
sys.path.insert(0,r"D:/ApexOptions")
from apex import preview_server as P
from fastapi import Response
W=os.path.dirname(os.path.abspath(__file__)); STATIC=P.STATIC_DIR
REC=json.load(open(os.path.join(W,"rec.json"),encoding="utf-8"))
T0=REC[0]["at"]; START=time.time(); MODE={"m":"held"}
IST=datetime.timezone(datetime.timedelta(hours=5,minutes=30))
base=P.build_sample_state; frozen={}
def sample(t):
    s=base(t)
    if "conv" not in frozen: frozen["conv"]=s["pos"]["conviction"]
    return s
def acc(book,label,hold,gross,n,w):
    return dict(book=book,label=label,active=True,holding=hold,pending=False,trades=n,gross=gross,capital_change=gross,true_fills=True,
        fills=dict(sweep=2*n,touch=0,ltp=0),depth_priced=n,depth_net=gross,funded_net=gross,basis="net_order_book",estimated=False,
        open_fill_in="sweep" if hold else None,acct=dict(wins=w,losses=n-w,incomplete=0,ref_rs=gross+900.0,rule_gain_cash_loss=0,rule_loss_cash_gain=0),activity={},policy="pair")
def build(_t):
    el=(time.time()-START)%600; at=T0+el
    s=sample(el+25); r=min(REC,key=lambda x:abs(x["at"]-at))
    held=MODE["m"] in ("held","orb")
    now=datetime.datetime.fromtimestamp(at,IST)
    bid=(r.get("heldExit") or {}).get("bidSweep") or 140.1
    P0=r["trade"]; key=P0[0]
    p=s["pos"]
    for k in ("rules",): p.pop(k,None)
    paid,rule,qty=136.15,136.0,715
    p.update(key=key,src="apex_edge",source_instance="apex_edge",strike=25500,rr="PE",dir=-1,expiry="2026-12-29",lots=11,qty=qty,slices=1,entry=rule,entry_bid=135.7,entry_ask=136.0,
        last=bid,t_in=P0[1],trigger_t=P0[2],time_in="09:28:57",spot_in=25418.0,why="pullback",pnl_pts=round(bid-rule,2),pnl_rs=round((bid-rule)*qty),
        ret_pct=round((bid/rule-1)*100,2),hold_s=int(at-P0[1]),peak_pts=r.get("peak",bid)-rule,best_prem=r.get("peak",bid),true_fill=True,fill_entry=paid,fill_in="sweep",
        buy_fee=71.4,exit_plan="source",on_spot=False,stop_spot=None,target_spot=None,premium_stop_pct=10.0,premium_target_pct=20.0,d_star=None,stop_pts=None,max_hold_s=1800,time_exit="15:00",id=25500,fill_in_why=None,spot_now=25418-(bid-rule)*2)
    p["win_chance"]=dict(method="summit_net_v1",basis="pair",source="held estimate",p=54,p_show=54,model_p=54,book_n=41,book_won=22,book_p=53.7,trades=98,days=33,first="2026-11-09",last="2026-12-23",
        earlier=dict(n=918,won=353,first="2024-11-14",last="2026-10-16"),paid=paid,bid=bid,gain_pct=round((bid/paid-1)*100,2),held_s=at-P0[1],age=.5,band=dict(lo=40,hi=60,n=36,won=19,days=21,happened=53,low=38,high=68))
    if MODE["m"]=="orb":
        p.update(src="spot_orb45",source_instance="spot_orb45",premium_stop_pct=None,premium_target_pct=None,stop_spot=25452.0,target_spot=25350.0,on_spot=True,d_star=12.0,hard_stop_pct=10.0,max_hold_s=None,why="ORB",ep_type="ORB")
    ks=[25300,25350,25400,25450,25500]
    her=[]
    for i,k in enumerate(ks):
        for j,rr in enumerate(("CE","PE")):
            m=max(8,(25418-k)*(1 if rr=="CE" else -1)*.6+100)
            if k==25500 and rr=="PE": m=bid+.2
            her.append(dict(id=k if rr=="PE" else k+1,key=f"NIFTY|OPT|2026-12-29|{k}|{rr}",rr=rr,strike=k,bid=round(m-.2,2),ask=round(m+.2,2),ltp=round(m,2),age_s=.4,bqty=1300,aqty=1200,depth=2600,sb=210000,ss=180000,sbo=900,sso=800,delta=.5 if rr=="CE" else -.5,iv=13.9,vol_s=4200,oi_chg=1.2,run_up=0,lead=0))
    c=dict(policy="pair",features=[],members=[dict(book="apex_edge"),dict(book="spot_orb45")],reason=None,asof=None,refused_n=0,refused=[],owner=None,src="apex_edge" if held else None,fault=None,
        inputs=dict(peers=["Bank Nifty","Fin Nifty","heavyweights"],tape=True,activity=None,turn_busy=False,turn_held_s=None,history_s=1300,required_s=1140,paused=False),
        parallel=[acc("conductor","Pair (live)",held,1200.5,2,1),acc("conductor_y23","Yesterday's account",held,-812.2,1,0),acc("conductor_pf","Pair + profit floor",held,310.0,2,1),acc("conductor_p4","Pair + Leader + Breakout",False,-1520.4,3,1),acc("conductor_pp","Pair, Opening range on +20 % target",held,1200.5,2,1)],
        alignment=dict(src="apex_edge",rr="PE",key=key,t_in=P0[1],trigger_t=P0[2],source_instance="apex_edge",expected=["spot_orb45"],rows=[dict(book="spot_orb45",instance="spot_orb45",state="neutral",rr=None,strike=None,pending=False)]) if held else None)
    for t in s["trades"]: t["src"]={"spot_orb45":"spot_orb45"}.get(t.get("src"),"apex_edge"); t.pop("conviction",None)
    v=s["voice"]
    if held and v.get("mode")!="HOLDING":
        v=copy.deepcopy(frozen.get("hold") or v)
    if v.get("mode")=="HOLDING":
        frozen["hold"]=copy.deepcopy(v); h=v["hold"]; h.update(rr="PE",strike=25500,lots=11,entry=rule,bid=bid,src="apex_edge",since="09:28:57",ret_pct=p["ret_pct"])
    if not held and v.get("mode")=="HOLDING": v=dict(v,mode="WAITING",hold=None,headline="I am flat. Waiting for a pullback or an opening-range break.",lines=[])
    s.update(mode="live",now=now.strftime("%Y-%m-%d %H:%M:%S"),phase="OPEN",published_s=at,gateway_time_s=at+.05,engine_age_ms=80,feed_age_ms=60,engine_ok_s=at,feed="LIVE",
        health=dict(lag_s=.2),w0="2026-12-29",w1="2027-01-05",atm=25400,reconnects=0,champion="conductor",conductor=c,heroes=her,spot=25418-(bid-rule)*2,fut=25440-(bid-rule)*2,fut_prev=25390,
        fut_hi=25510.0,fut_lo=25380.0,spot_prev=25370,expiry_close=None,fo_close="15:45",flatten_at="15:40",entry_window="09:20-15:30",blackout=dict(on=False,gaps_today=0),voice=v,
        pos=p if held else None,forecast=dict(ok=True,ready=True,rows=[dict(strike=25500,side="PE",tag="held" if held else "exe",ask=bid,up=.31,down=.24,flat=.45,up60=.1,down60=.1,edge=.02,above_line=False)],horizon_s=300,short_s=60,barrier_pct=5.0,missing=[],signals=0),
        book=dict(capital=101200.5,capital_exact=101200.5,trades=2,wins=1,pnl_rs=1200.5,pnl_pts=3.1,acct=dict(wins=1,losses=1)))
    if MODE["m"]=="orb":
        c["alignment"].update(src="spot_orb45",source_instance="spot_orb45",expected=["apex_edge"],rows=[dict(book="apex_edge",instance="apex_edge",state="for",rr="PE",strike=25500,pending=False)]); c["src"]="spot_orb45"
    NOWAT["t"]=at
    if held:
        it=[x for x in CM if x.get("text") and x.get("t",0)<=at][-14:]; vd=[x for x in CM if x.get("kind")=="verdict" and x.get("t",0)<=at]; ec=[x for x in CM if x.get("kind")=="entry_card"]
        s["commentary"]=dict(trade_id=1798084738,verdict=dict(vd[-1],state=vd[-1]["level"]) if vd else None,items=it,review=None,entry_card=ec[0] if ec else None,review_card=None,n_today=2,eval_ms=1)
    s["_rig"]=dict(detail=r["detail"],reading=r["reading"],at=at)
    if MODE["m"]=="nolive": s["mode"]="PAPER"
    return s
P.build_sample_state=build
SHIM="""
;(()=>{const M=window.ApexEvidence,own=M.create;window.ApexEvidence={...M,create(...a){const c=own(...a),n=c.next;return {...c,next(s,...b){const f=n(s,...b),g=s&&s._rig;if(!g||!f.current)return f;
const fix=x=>{const rows=x.rows.map((r,i)=>{const d=g.detail[i];return {...r,quality:d[1],value:d[2],points:d[3],overlap:d[4]||0,reason:d[1]?'':r.reason,detail:r.detail||'Recorded reading.'};});
const [net,cov,score,grade]=g.reading;let p=0,m=0;for(const r of rows){p+=Math.max(0,r.points);m+=Math.max(0,-r.points);}
return {...x,rows,net,coverage:cov,score,grade,p,n:m,lo:net-(100-cov),hi:net+(100-cov),conflict:p+m?2*Math.min(p,m)/(p+m):null,essential:true,at:s.published_s,clock:s.now.slice(11)};};
return {...f,current:fix(f.current)};}};}};})();
"""
def shim():
    return Response(open(os.path.join(STATIC,"insight-model.js"),encoding="utf-8").read()+SHIM,media_type="application/javascript")
CM=[json.loads(l) for l in open(r"D:/ApexOptions/data/paper/commentary_2026-12-24.jsonl",encoding="utf-8")]
CM=[x for x in CM if x.get("trade_id")==1798084738]
NOWAT={"t":T0}
import pickle,threading
PK=os.path.join(W,"samples.pkl")
if os.path.exists(PK): P._SAMPLES.update(pickle.load(open(PK,"rb"))); P._SAMPLES["_done"]=True
def live2(name:str):
    import re
    from fastapi.responses import JSONResponse
    n=re.sub(r"_\d+\.json$",".json",name)
    f=os.path.join(STATIC,"live","trade_card_32982.json" if n=="trade_card.json" else "agree_8796.json" if n=="agree.json" else n)
    try: d=json.load(open(f,encoding="utf-8"))
    except Exception: return JSONResponse({"ok":False},status_code=404)
    at=NOWAT["t"]; hm=datetime.datetime.fromtimestamp(at,IST).strftime("%H:%M")
    if n=="side_watch.json": d.update(made=at,t=hm,missed=0)
    if n in("indicators.json","shadow_books.json","premium_hold.json","money_map.json") and d.get("ok",True): d.update(made=at,day="2026-12-24")
    tr=REC[0]["trade"]
    if n in("agree.json","trade_card.json") and isinstance(d.get("trade"),dict):
        src="spot_orb45" if MODE["m"]=="orb" else "apex_edge"
        d.update(made=at,day="2026-12-24",held=True,ok=True); d["trade"].update(key=tr[0],name=tr[0],t_in=tr[1],rr="PE",side="PE",strike=25500,book=src,open=True)
    return JSONResponse(d,headers={"Cache-Control":"no-store"})
def mode(m:str): MODE["m"]=m; return MODE
P.app.add_api_route("/mode/{m}",mode); P.app.add_api_route("/static/insight-model.js",shim); P.app.add_api_route("/static/live/{name}",live2)
rs=P.app.router.routes; rs[:0]=[rs.pop(),rs.pop(),rs.pop()]
P.run_preview(8809)
