"""Own page server for the name measurements: serves apex/static and one state chosen by POST /set. Port 8806."""
import sys, json, asyncio, os
sys.dont_write_bytecode = True
sys.path.insert(0, "D:/ApexOptions")
os.environ["APEX_SUMMIT_LIVE"] = "entry_plan_pressure"; os.environ["APEX_PORT"] = "8806"
from fastapi import FastAPI, Response, WebSocket, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import uvicorn
from apex import config, preview_server as P
app = FastAPI(); CUR = {"sc": "flat", "book": "apex_edge"}
def state():
    s = P.build_sample_state(120.0); b = CUR["book"]; sc = CUR["sc"]
    from apex.engine import voice as V
    s["champion"] = "conductor"; s["params"] = {"conductor": True}
    pol = [dict(book=n, label=config.PAIR_LABELS.get(n, n), active=True, holding=False, pending=False, trades=0, gross=0.0, capital_change=0.0) for n in config.PAIR_PANEL]
    s["conductor"] = {"inputs": None, "features": [], "policy": "pair", "fault": None, "members": [{"book": x} for x in config.PAIR_BOOKS],
        "reason": "flat: no eligible trigger", "parallel": pol, "alignment": None, "refused_n": 1,
        "refused": [{"time": "10:31:00", "book": b, "side": "CE", "strike": 23550, "why": f"busy (via {b})"}], "owner": None, "src": None}
    s["pos"]["src"] = b; s["pos"]["conviction"] = None
    pos = s["pos"]; s["trades"] = []
    v = s["voice"]; v["hold"] = None
    if sc == "held":
        s["conductor"]["src"] = b; pol[0]["holding"] = True
        s["events"] = [{"t": "10:15:00", "k": "ENTRY", "x": f"BUY 25 lots NIFTY 23550 CE (2026-11-26) @ 142.50 · signal · via {b}"}]
        v.update(mode="HOLDING", headline=f"I hold 23550 CE from {b}.", lines=[], hold={"rr": "CE", "strike": 23550, "lots": 25, "entry": 142.5, "bid": 150.0, "ret_pct": 5.0, "peak_pct": 6.0, "since": "10:15:00", "src": b, "from": V.book_words(b), "held_s": 120, "exits": [], "level": "HOLD"})
    else:
        s["pos"] = None; s["events"] = []
        v.update(mode="WAITING", headline="I am flat.", lines=[], books=[{"book": b, "ready": True, "veto": None, "text": "ready"}])
        if sc == "pending":
            s["pos_pending"] = {"key": "NIFTY|OPT|2026-11-26|23550|CE", "time": "10:14:59", "why": "x", "book": b}; s["conductor"]["owner"] = b
        if sc == "sold":
            s["trades"] = [dict(time_in="10:15:00", time_out="10:17:00", rr="CE", strike=23550, lots=25, qty=625, entry=142.5, exit=150.0, pnl_pts=7.5, pnl_rs=4687.5, ret_pct=5.2, hold_s=120, reason="TARGET", capital_after=104687.5, src=b)]
            s["events"] = [{"t": "10:17:00", "k": "EXIT", "x": f"CE 23550 25 lots · 142.50 → 150.00 = +7.50 pts / ₹+4,687 · TARGET · via {b}"}]
    s["variants"] = [{"name": n, "pnl_rs": 100.0, "pnl_pts": 1.0, "open": False} for n in (b, "conductor", "conductor_pp")]
    return s
@app.post("/set")
async def st(r: Request): CUR.update(await r.json()); return CUR
@app.get("/")
def idx(): return Response(open(config.STATIC_DIR + "/index.html", encoding="utf8").read(), media_type="text/html")
@app.get("/static/live/{n}")
def live(n): return JSONResponse({"ok": False}, status_code=404)
@app.get("/api/state")
def a(): return state()
@app.get("/api/instruments")
def b(): return P.get_instruments()
app.mount("/static", StaticFiles(directory=config.STATIC_DIR))
@app.websocket("/ws/state")
async def w(ws: WebSocket):
    await ws.accept()
    try:
        while True: await ws.send_text(json.dumps(state())); await asyncio.sleep(.3)
    except Exception: pass
@app.websocket("/ws/ticks")
async def w2(ws: WebSocket):
    await ws.accept()
    try:
        while True: await asyncio.sleep(1)
    except Exception: pass
uvicorn.run(app, host="127.0.0.1", port=8806, log_level="warning")
