"""Test page on 8817: one recorded publication at a time from my tape. ?i=N via /set?i=N picks the frame."""
import gzip,json,os,re,time,asyncio
from fastapi import FastAPI,WebSocket
from fastapi.responses import JSONResponse,FileResponse,Response
from fastapi.staticfiles import StaticFiles
import uvicorn
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(os.path.join(H,"..","..","..",".."))
F=[]
try:
    for l in gzip.open(H+"/tape/am.jsonl.gz","rt",encoding="utf-8"): F.append(json.loads(l))
except EOFError: pass
F=F[1:]
cur=[0]; app=FastAPI()
def st():
    f=F[cur[0]]; s=dict(f["s"]); s["reason"]="holding via "+str(s["pos"].get("src")) if s.get("pos") else "flat: no eligible trigger"; n=time.time(); s["conductor"]=dict(s["conductor"],parallel=s["conductor"].get("parallel") or [dict(book="conductor",label="Pair (live)",active=True,holding=bool(s.get("pos")),pending=False,trades=0,gross=0)]); s.update(mode="live",published_s=n,gateway_time_s=n+.05,engine_age_ms=60,feed_age_ms=60); return s
@app.get("/set")
def set_(i:int): cur[0]=i%len(F); return {"i":cur[0],"now":F[cur[0]]["s"].get("now"),"n":len(F)}
@app.get("/api/state")
def a(): return JSONResponse(st())
@app.get("/api/instruments")
def b(): return JSONResponse(json.load(open(R+"/data/instruments.json")))
@app.get("/static/live/{n}")
def c(n:str):
    k=re.sub(r"(_\d+)?\.json$","",n)
    if k=="money_map": return JSONResponse(json.load(open(R+"/apex/static/live/money_map.json")))
    d=F[cur[0]]["f"].get(k)
    if d is None: return JSONResponse({"ok":False},404)
    d=dict(d); d["made"]=time.time() if "made" in d else None; return JSONResponse(d)
@app.get("/")
def d(): return FileResponse(R+"/apex/static/index.html")
@app.websocket("/ws/state")
async def e(ws:WebSocket):
    await ws.accept()
    try:
        while True: await ws.send_text(json.dumps(st())); await asyncio.sleep(.5)
    except Exception: pass
app.mount("/static",StaticFiles(directory=R+"/apex/static"))
uvicorn.run(app,host="127.0.0.1",port=8817,log_level="warning")
