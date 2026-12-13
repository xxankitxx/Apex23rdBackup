import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["APEX_DATA"] = os.path.join(HERE, "d"); os.environ["APEX_PORT"] = "8792"
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from apex import gateway
from starlette.testclient import TestClient
c = TestClient(gateway.app, base_url="http://127.0.0.1:8792")
for u in ("/", "/static/style.css", "/static/twins.css", "/static/app.js", "/static/commentary.js", "/static/voice.js", "/static/panels.js", "/static/held.js", "/favicon.ico",
          "/static/live/trade_card_8792.json", "/static/live/money_map_8792.json", "/static/live/agree_8792.json", "/static/live/premium_hold_8792.json",
          "/static/live/indicators_8792.json", "/static/live/shadow_books_8792.json", "/static/live/forecast_lab.json", "/static/live/forecast_lab_8792.json",
          "/static/live/money_map.json", "/static/live/trade_card.json", "/static/sounds/premium_chime.mp3"):
    r = c.get(u)
    print(u, r.status_code, len(r.content), "cache:", r.headers.get("cache-control"), "etag" if r.headers.get("etag") else "")
r = c.get("/static/panels.js"); e = r.headers["etag"]
r2 = c.get("/static/panels.js", headers={"If-None-Match": e}); print("conditional reload of panels.js:", r2.status_code, r2.headers.get("cache-control"))
