"""The new /shadow-24 route, called as a plain function on my own folder (no server, no port opened)."""
import os, sys
ROOT = "D:/ApexOptions"
sys.path.insert(0, ROOT)
os.environ.update(APEX_PORT="9481", APEX_DATA=ROOT + "/research/audit213/engine/wdata")
os.environ.pop("APEX_SHADOW24", None); os.environ.pop("APEX_SHADOW24_AFTER", None)
from apex import gateway
r = gateway.live_shadow_comparison()
print("1 today's report present ->", r.status_code, len(r.body), "bytes, refresh script:", b"/static/shadow24.js" in r.body,
      "| placeholder left:", b"<!-- live-refresh -->" in r.body)
os.environ["APEX_SHADOW24"] = "0"
r = gateway.live_shadow_comparison()
print("2 switched off ->", r.status_code, r.body.decode())
os.environ.pop("APEX_SHADOW24")
os.environ["APEX_SHADOW24_AFTER"] = "9999999999"
r = gateway.live_shadow_comparison()
print("3 report older than this launch ->", r.status_code, r.body.decode()[:60])
os.environ["APEX_SHADOW24_AFTER"] = "not-a-number"
r = gateway.live_shadow_comparison()
print("4 bad env value ->", r.status_code, r.body.decode()[:60])
