"""Verifier engine_v: private data folder and port, set before any apex import."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PORT = "19567"


def private(tag="doc210"):
    for name in list(os.environ):
        if name.startswith("APEX_"):
            del os.environ[name]
    data = os.path.join(HERE, "wdata", tag, "measurement")
    os.makedirs(data, exist_ok=True)
    os.environ.update(APEX_DATA=data, APEX_RESEARCH=os.path.join(data, "research"),
                      APEX_PORT=PORT, APEX_FAST="1", APEX_SUMMIT_LIVE="entry_plan_pressure")
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    return data
