f='D:/ApexOptions/research/ui30/agents/09_work/srv.py'; t=open(f,encoding='utf8').read()
t=t.replace("""def mode(m:str)""","""CM=[json.loads(l) for l in open(r"D:/ApexOptions/data/paper/commentary_2026-12-24.jsonl",encoding="utf-8")]
CM=[x for x in CM if x.get("trade_id")==1798084738]
NOWAT={"t":T0}
import pickle,threading
PK=os.path.join(W,"samples.pkl")
if os.path.exists(PK): P._SAMPLES.update(pickle.load(open(PK,"rb"))); P._SAMPLES["_done"]=True
def live2(name:str):
    import re
    from fastapi.responses import JSONResponse
    n=re.sub(r"_\\d+\\.json$",".json",name); r=P.live_sample(name)
    if P._SAMPLES.get("_done") and not os.path.exists(PK): pickle.dump({k:v for k,v in P._SAMPLES.items()},open(PK,"wb"))
    try: d=json.loads(r.body)
    except Exception: return r
    at=NOWAT["t"]; hm=datetime.datetime.fromtimestamp(at,IST).strftime("%H:%M")
    if n=="side_watch.json": d.update(made=at,t=hm,missed=0)
    if n in("indicators.json","shadow_books.json","premium_hold.json","money_map.json") and d.get("ok",True): d.update(made=at,day="2026-12-24")
    tr=REC[0]["trade"]
    if n in("agree.json","trade_card.json") and isinstance(d.get("trade"),dict):
        src="spot_orb45" if MODE["m"]=="orb" else "apex_edge"
        d.update(made=at,day="2026-12-24",held=True,ok=True); d["trade"].update(key=tr[0],name=tr[0],t_in=tr[1],rr="PE",side="PE",strike=25500,book=src,open=True)
    return JSONResponse(d,headers={"Cache-Control":"no-store"})
def mode(m:str)""")
t=t.replace('P.app.add_api_route("/static/insight-model.js",shim)','P.app.add_api_route("/static/insight-model.js",shim); P.app.add_api_route("/static/live/{name}",live2)')
t=t.replace("rs[:0]=[rs.pop(),rs.pop()]","rs[:0]=[rs.pop(),rs.pop(),rs.pop()]")
t=t.replace('    s["_rig"]=','''    NOWAT["t"]=at
    if held:
        it=[x for x in CM if x.get("text") and x.get("t",0)<=at][-14:]; vd=[x for x in CM if x.get("kind")=="verdict" and x.get("t",0)<=at]; ec=[x for x in CM if x.get("kind")=="entry_card"]
        s["commentary"]=dict(trade_id=1798084738,verdict=dict(vd[-1],state=vd[-1]["level"]) if vd else None,items=it,review=None,entry_card=ec[0] if ec else None,review_card=None,n_today=2,eval_ms=1)
    s["_rig"]=''',1)
open(f,'w',encoding='utf8').write(t)
