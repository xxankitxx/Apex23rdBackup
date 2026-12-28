"""E6: the /shadow-24 route's own source text, run on stand-ins and a folder of mine. apex.gateway is not imported."""
import os
import re
import types
from datetime import datetime
from pathlib import Path

import _env

data = Path(_env.private("route"))
src = open(os.path.join(_env.ROOT, "apex", "gateway.py"), encoding="utf-8").read()
code = src[src.index('@app.get("/shadow-24")'):src.index('@app.get("/api/build")')]
ns = dict(os=os, re=re, app=types.SimpleNamespace(get=lambda path: (lambda f: f)),
          Response=lambda page, media_type, headers: page,
          config=types.SimpleNamespace(PORT=19567, DATA_DIR=str(data), now_ist=datetime.now))
exec(code, ns)
route = ns["live_shadow_comparison"]

os.environ.pop("APEX_SHADOW24", None)
print("1 switch unset, no report  ->", route())
os.environ["APEX_SHADOW24"] = "0"
print("2 APEX_SHADOW24=0          ->", route())
root = data / "shadow24_19567"
token = "0" * 32
day = datetime.now().date().isoformat()
(root / day / token).mkdir(parents=True, exist_ok=True)
(root / day / token / "comparison.html").write_bytes(b"<p>REPORT</p><!-- live-refresh -->")
(root / "current.txt").write_text(day + "/" + token, encoding="ascii")
print("3 APEX_SHADOW24=0, a report on disk ->", route()[:60])
os.environ.pop("APEX_SHADOW24", None)
print("4 switch unset, a report on disk    ->", route()[:90])
