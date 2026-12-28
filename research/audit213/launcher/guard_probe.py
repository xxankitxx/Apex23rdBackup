"""Audit 213 (launcher): the paper-only request guard (apex/interlock.py) on this interpreter's `requests`,
as tests/test_install.py checks it. No network: Session.request is replaced by a stub first."""
import sys
sys.path.insert(0, r"D:\ApexOptions")
import requests
from apex import interlock
requests.Session.request = lambda self, method, url, **kw: kw["timeout"]
ok = interlock.patch_requests(timeout=15)
s = requests.Session()
a, b = s.get("https://example.invalid/quotes"), s.get("https://example.invalid/quotes", timeout=60)
try:
    s.post("https://example.invalid/order")
    blocked = False
except interlock.PaperOnlyError:
    blocked = True
import engineio, socketio, websocket
from engineio import packet
c = engineio.Client
print(sys.executable)
print("requests", requests.__version__, "| guard installed", ok, "| default timeout", a, "| explicit timeout kept", b, "| order-like POST blocked", blocked)
print("engineio", engineio.__version__ if hasattr(engineio, "__version__") else "?", "| _receive_packet", hasattr(c, "_receive_packet"),
      "| _read_loop_websocket", hasattr(c, "_read_loop_websocket"), "| _trigger_event", hasattr(c, "_trigger_event"), "| packet.MESSAGE", hasattr(packet, "MESSAGE"))
import inspect
print("_trigger_event signature:", inspect.signature(c._trigger_event))
