"""Audit 213 (launcher): the dashboard's transport stack on this interpreter: FastAPI + uvicorn(ws="wsproto") as
apex/gateway.py:461 starts it, a websocket and a static file served on my own port 9483, read back by a client.
A tiny stand-in app, not the gateway: no shared memory, no data folder."""
import json, os, sys, threading, time, urllib.request
import fastapi, starlette, uvicorn, wsproto, websocket
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
PORT = 9483
app = FastAPI()
@app.get("/")
def index():
    return HTMLResponse("<html>ok</html>")
@app.websocket("/ws")
async def ws(sock: WebSocket):
    await sock.accept()
    for i in range(200):
        await sock.send_text(json.dumps({"i": i, "pad": "x" * 2000}))
    msg = await sock.receive_text()
    await sock.send_bytes(msg.encode() * 3)
    await sock.close()
server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning", ws="wsproto", ws_ping_interval=20))
th = threading.Thread(target=server.run, daemon=True); th.start()
t0 = time.time()
while not server.started and time.time() - t0 < 15:
    time.sleep(0.05)
res = {"started": server.started}
try:
    res["http"] = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=5).read().decode()
    c = websocket.create_connection(f"ws://127.0.0.1:{PORT}/ws", timeout=5)
    got = [json.loads(c.recv())["i"] for _ in range(200)]
    c.send("ping")
    res["ws_in_order"] = got == list(range(200))
    res["ws_binary_back"] = c.recv() == b"pingpingping"
    c.close()
except Exception as e:
    res["error"] = f"{type(e).__name__}: {e}"
server.should_exit = True
th.join(timeout=10)
res["stopped"] = not th.is_alive()
print(sys.executable)
print("fastapi", fastapi.__version__, "starlette", starlette.__version__, "uvicorn", uvicorn.__version__, "wsproto", wsproto.__version__, "|", res)
