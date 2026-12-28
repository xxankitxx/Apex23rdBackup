"""Print package versions and the Engine.IO client methods the feed wrap relies on. Offline, read-only."""
import importlib.metadata as m, inspect, sys, os
print("python", sys.version.split()[0], "exe", sys.executable, "base", getattr(sys, "_base_executable", None))
for name in ("python-engineio", "python-socketio", "websocket-client", "breeze-connect", "psutil", "simple-websocket", "requests", "truststore"):
    try:
        print(f"  {name} {m.version(name)}")
    except Exception as e:
        print(f"  {name} MISSING ({type(e).__name__})")
import engineio, socketio
print("engineio file", engineio.__file__)
C = engineio.Client
for meth in ("_read_loop_websocket", "_receive_packet", "_trigger_event", "_connect_websocket", "start_background_task", "_write_loop", "_read_loop_polling"):
    f = C.__dict__.get(meth) or getattr(C, meth, None)
    owner = next((k.__name__ for k in C.__mro__ if meth in k.__dict__), None)
    print(f"  {meth}: defined on {owner}, signature {inspect.signature(f) if f else None}")
print("socketio.Client._engineio_client_class ->", socketio.Client()._engineio_client_class())
from breeze_connect import breeze_connect as bc
src = inspect.getsource(bc.SocketEventBreeze.__init__)
print("SDK SocketEventBreeze.__init__ creates:", [l.strip() for l in src.splitlines() if "socketio" in l or "sio" in l][:6])
s = bc.SocketEventBreeze.__dict__
print("SDK SocketEventBreeze methods:", sorted(k for k in s if not k.startswith("__")))
h = bc.SocketEventBreeze("/", None)
print("type(h.sio) =", type(h.sio).__module__ + "." + type(h.sio).__name__, "| type(h.sio.eio) =", type(h.sio.eio).__module__ + "." + type(h.sio.eio).__name__, "| is engineio.Client:", type(h.sio.eio) is engineio.Client)
