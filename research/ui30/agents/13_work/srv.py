"""Agent 13's own page server (8813): today's static files, a LIVE-shaped state made from the recorded trades of 24 Dec,
shaped by the rules of engine_main.publish. Nothing in apex/ is changed."""
import sys,os,json,time,datetime,asyncio
sys.path.insert(0,r"D:/ApexOptions")
from apex import preview_server as P
from apex.engine import paper
W=os.path.dirname(os.path.abspath(__file__))
IST=datetime.timezone(datetime.timedelta(hours=5,minutes=30))
D=json.load(open(r"D:/ApexOptions/data/paper/2026-12-24.json",encoding="utf8"))
C=(D.get("books") or D)["conductor"]; TR=C["trades"]
M={"m":"flat0","t0":time.time()}
DROP=("advisors","weather_trig","edge_trig","weather_hold")
OUT=[k for k in TR[0] if (k.startswith("exit") and k!="exit_plan") or k.endswith("_out") or k in("reason","pnl_pts","pnl_rs","ret_pct","net_rs","fees_rs","capital_after","t_out","time_out","hold_s","fill_exit","ret_pct_mid")]
CFG={ # mode: (trade idx, seconds after entry at start, price now, best so far)
 "held":(0,620,152.0,155.4),"heldloss":(2,120,146.6,154.2),"near":(2,215,139.6,154.2),"fresh":(0,8,135.9,136.4),"orb":(1,700,176.0,179.0),"orblock":(1,1200,180.0,186.4)}
def stats(n):
    b=paper.Book.__new__(paper.Book)
    raise NotImplementedError
def book(n):
    ts=TR[:n]; net=sum(t["net_rs"] for t in ts); w=sum(t["net_rs"]>0 for t in ts)
    b=dict(name="conductor",trades=n,wins=sum(t["pnl_pts"]>0 for t in ts),pnl_pts=round(sum(t["pnl_pts"] for t in ts),2),pnl_rs=round(sum(t["pnl_rs"] for t in ts)),capital=round(1e5+net),capital_exact=1e5+net,win_rate=None,open=False)
    if n: b["acct"]=dict(wins=w,losses=n-w,incomplete=0,net_rs=net,ref_rs=b["pnl_rs"],day_rs=round(net,2),estimated=True,adj_n=0,residual_rs=0,reconciled=True,rule_gain_cash_loss=0,rule_loss_cash_gain=0)
    return b
def rows(n,hold):
    b=book(n); g=b["capital_exact"]-1e5
    L=[("conductor","Pair (live)"),("conductor_y23","Yesterday's account"),("conductor_pf","Pair + profit floor"),("conductor_p4","Pair + Leader + Breakout"),("conductor_pp","Pair, Opening range on +20 % target")]
    return [dict(book=k,label=l,active=True,policy="pair",holding=hold,pending=False,trades=n,gross=round(g,2),true_fills=True,fills=dict(sweep=max(0,2*n-5) if n else 0,touch=min(5,2*n),ltp=0),depth_priced=n,basis="net_estimated",estimated=True,open_fill_in="touch" if hold else None,acct=b.get("acct"),accounting=None,activity={}) for k,l in L]
def build(_t=0):
    m=M["m"]; el=time.time()-M["t0"]; pos=None; n=0; base=TR[0]["t_in"]-400
    if m in CFG:
        i,s,px,best=CFG[m]; T=TR[i]; n=i; at=T["t_in"]+s+el
        import math; px=round(px+1.2*math.sin(el/3),2)
        p={k:v for k,v in T.items() if k not in DROP and k not in OUT and k not in("lock_armed","lock_armed_at","lock_floor","best_prem","peak_pts")}
        p.update(best_prem=best,peak_pts=best-p["entry"],mark_stale=False,last=px,pnl_pts=round(px-p["entry"],2),pnl_rs=round((px-p["entry"])*p["qty"]),
          g=dict(delta=T["delta_in"]-.03,theta_min=-.05,iv=T["iv_in"]+.1),fut_now=T["fut_in"]+T["dir"]*(px-T["entry"])/.55,spot_now=T["spot_in"]+T["dir"]*(px-T["entry"])/.55,
          hold_s=round(at-T["t_in"]),ret_pct=round(100*(px/T["entry"]-1),2),time_exit="15:00",d_star=12.0,lock_pct=0.0,lock_trail_pct=0.0,on_spot=True,hard_stop_pct=None)
        if T["src"]=="apex_edge": p.update(on_spot=False,stop_spot=None,target_spot=None,premium_stop_pct=10.0,premium_target_pct=20.0,d_star=None,max_hold_s=1800)
        else: p.update(hard_stop_pct=10.0,lock_pct=18.0,lock_trail_pct=10.0)
        if m=="orblock": p.update(lock_armed=True,lock_armed_at="10:17:51",lock_floor=167.76)
        held=at-T["t_in"]; g=100*((px-.2)/T["fill_entry"]-1)
        p["win_chance"]=dict(method="summit_net_v1",basis="pair",source="held estimate" if held>=60 else "entry reference",p=54 if held>=60 else 53,model_p=54,book_n=41,book_won=22,book_p=53.7,trades=98,days=33,last="2026-12-23",earlier=dict(n=918,won=353,first="2024-11-14",last="2026-10-16"),
          **(dict(paid=T["fill_entry"],bid=round(px-.2,2),gain_pct=round(g,2),held_s=held,age=.5,band=dict(lo=40,hi=60,n=36,won=19,days=21,happened=53,low=38,high=68)) if held>=60 else {}))
        if M.get("x")=="mark": p.update(mark_stale=True,win_chance=dict(method="summit_net_v1",basis="pair",p=None,p_show=None,source="unavailable",reason="Quote timing unavailable",book_n=41,book_won=22,trades=98,days=33,last="2026-12-23"))
        if M.get("x")=="pend": p["pending"]=dict(reason="STOP (premium -10.1 %)")
        if M.get("x")=="nofee": p.pop("buy_fee")
        pos=p
        spot,fut=p["spot_now"],p["fut_now"]
    else:
        at={"flat0":TR[0]["t_in"]-300,"pre":TR[0]["t_in"]-1500,"pending":TR[0]["t_in"]-1,"flat":TR[3]["t_out"]+600,"receiptwin":TR[0]["t_out"]+2,"receiptloss":TR[2]["t_out"]+2,"closed":TR[3]["t_out"]+13000}[m]+el
        n={"flat0":0,"pre":0,"pending":0,"flat":4,"receiptwin":1,"receiptloss":3,"closed":4}[m]; spot,fut=25418.0+el%3,25440.0+el%3
    now=datetime.datetime.fromtimestamp(at,IST)
    x=M.get("x"); bo=dict(on=False,gaps_today=0)
    if x in("mark","paused"): bo=dict(on=True,why="feed silent: no quote on any instrument for 4 s",resume_in=12,outages_today=138,exits_ok=False)
    h=dict(ce_live=.93,pe_live=.91,lag_s=.2,frozen=[],feed_sync=1,rec_state=1,rec_dropped=0,packet_errors=0,rec_backlog=0)
    if x=="battery": h.update(on_battery=38,lag_s=-2.4)
    if x=="frozen": h.update(frozen=["25250 CE","25300 CE","25400 PE","25500 PE"],ce_live=.45)
    atm=25400 if m not in("orb","orblock") else 25350
    par=dict(TR[0]); c=dict(policy="pair",features=[],members=[dict(book="apex_edge"),dict(book="spot_orb45")],reason=None,asof=None,refused_n=0,refused=[],fault=None,owner="apex_edge" if m=="pending" else None,src=(pos or {}).get("src"),
        inputs=dict(peers=["Bank Nifty","Fin Nifty","heavyweights"],tape=True,activity=None,turn_busy=False,turn_held_s=None,history_s=1300,required_s=1140,paused=bo["on"]),parallel=rows(n,bool(pos)),
        alignment=dict(src=pos["src"],rr=pos["rr"],key=pos["key"],t_in=pos["t_in"],trigger_t=pos["trigger_t"],source_instance=pos["src"],expected=["spot_orb45" if pos["src"]=="apex_edge" else "apex_edge"],rows=[dict(book=b,instance=b,state="neutral",rr=None,strike=None,pending=False) for b in ["spot_orb45" if pos["src"]=="apex_edge" else "apex_edge"]]) if pos else None)
    ts=[{k:v for k,v in t.items() if k not in DROP} for t in TR[:n]][::-1]
    ev=[]
    for t in TR[:n]+([TR[CFG[m][0]]] if m in CFG else []):
        ev.append(dict(t=t["time_in"],k="ENTRY",x=f"BUY {t['lots']} lots {int(t['strike'])} {t['rr']} @ {t['entry']} via {t['src']}"))
    for t in TR[:n]: ev.append(dict(t=t["time_out"],k="EXIT",x=paper.exit_line(t) if hasattr(paper,"exit_line") else f"SELL {t['lots']} lots {int(t['strike'])} {t['rr']} @ {t['exit']} = {t['pnl_pts']:+} pts · {t['reason']}"))
    ev.sort(key=lambda e:e["t"],reverse=True)
    s=dict(mode="live",now=now.strftime("%Y-%m-%d %H:%M:%S"),day="2026-12-24",phase="OPEN" if m not in("pre","closed") else {"pre":"PRE","closed":"CLOSED"}[m],published_s=at,gateway_time_s=at+.05,engine_age_ms=80,feed_age_ms=60,engine_ok_s=at,
        feed="LIVE" if x!="login" else "LOGIN",login_refused=x=="login",health=h,blackout=bo,w0="2026-12-29",w1="2027-01-05",atm=atm,atm_iv=10.1,iv5=-.12,vix=12.4,vix_prev=12.1,champion="conductor",conductor=c,
        heroes=[dict(id=100,rr="CE",strike=atm,delta=.51,iv=10.2),dict(id=101,rr="PE",strike=atm,delta=-.5,iv=10.1)],spot=round(spot,2),fut=round(fut,2),fut_ltp=round(fut,2),fut_prev=25390.0,spot_prev=25370.0,fut_hi=25520.0,fut_lo=25330.0,spot_range=dict(hi=25440,lo=25390,age=.3),
        entry_window="09:20-15:30",flatten_at="15:40",fo_close="15:45",expiry_close=None,lot_size=65,book=book(n),pos=pos,trades=ts,events=ev,params={},reason="flat: no eligible trigger",voice=None,forecast=None,regime={},variants=[],
        pos_pending=dict(key="NIFTY|OPT|2026-12-29|25500|PE",time="09:28:57",why=TR[0]["why"],book="apex_edge") if m=="pending" else None)
    return s
P.build_sample_state=build
def inst():
    it=[dict(id=0,key="NIFTY|SPOT"),dict(id=1,key="NIFTY|FUT")]
    for i,k in enumerate((25400,25350)):
        for j,rr in enumerate(("CE","PE")): it.append(dict(id=100+2*i+j,key=f"NIFTY|OPT|2026-12-29|{k}|{rr}"))
    for t in TR:
        if not any(q["id"]==t["id"] or q["key"]==t["key"] for q in it): it.append(dict(id=t["id"],key=t["key"]))
    return dict(version=1,items=it)
def mode(m:str,x:str=""): (M.update(x=x) if m==M["m"] else M.update(m=m,x=x,t0=time.time())); return M
from fastapi import WebSocket
async def ticks(ws:WebSocket):
    await ws.accept()
    try:
        while True:
            s=build(); r=[[0,s["spot"],None,None,0,0,0,0,220],[1,s["fut"],s["fut"]-.5,s["fut"]+.5,0,0,0,0,240]]
            for i,px in((100,118.4),(101,97.6),(102,140.2),(103,109.5)): r.append([i,px,px-.15,px+.15,650,650,0,0,300])
            if s["pos"] and not s["pos"]["mark_stale"]: l=s["pos"]["last"]; r.append([s["pos"]["id"],l,round(l-.2,2),round(l+.2,2),650,650,0,0,210])
            await ws.send_text(json.dumps(dict(v=1,r=r))); await asyncio.sleep(.5)
    except Exception: pass
A=P.app; keep=[r for r in A.router.routes if getattr(r,"path","") not in("/api/instruments","/ws/ticks")]
A.router.routes[:]=keep
A.add_api_route("/api/instruments",inst); A.add_api_route("/mode/{m}",mode); A.add_api_websocket_route("/ws/ticks",ticks)
rs=A.router.routes; rs[:0]=[rs.pop(),rs.pop(),rs.pop()]
if __name__=="__main__":
    json.dumps(build()); P.run_preview(8813)
