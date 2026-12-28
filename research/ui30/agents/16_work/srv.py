import sys,os,json,time
R=r"D:\ApexOptions"; sys.path.insert(0,R); W=os.path.dirname(os.path.abspath(__file__))
from apex import preview_server as P
from fastapi.responses import JSONResponse
from starlette.routing import Route
import uvicorn
CUR={"lab":None,"ind":"real"}
async def lab(req):
    n=CUR["lab"]
    if n=="stop": return JSONResponse(json.load(open(f"{R}/apex/static/live/forecast_lab.json")))
    if not n: return JSONResponse({"ok":False},status_code=404)
    p=json.load(open(f"{W}/pay/{n}.json")); p["t"]=time.time(); return JSONResponse(p,headers={"Cache-Control":"no-store"})
async def ind(req):
    v=json.load(open(f"{R}/apex/static/live/indicators.json")); v["made"]=time.time(); return JSONResponse(v)
async def setx(req):
    CUR.update(req.query_params); return JSONResponse(CUR)
P.app.router.routes[0:0]=[Route("/static/live/forecast_lab_8816.json",lab),Route("/static/live/indicators_8816.json",ind),Route("/set",setx)]
uvicorn.run(P.app,host="127.0.0.1",port=8816,log_level="warning")
