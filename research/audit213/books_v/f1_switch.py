"""books_v F1: how the Shadow 24 switch reads today, and how it would read with the proposed three replacements.
Evaluates the very text of the three source lines. Starts nothing."""
import os, sys
from pathlib import Path
ROOT = Path(r"D:\ApexOptions"); HERE = Path(__file__).resolve().parent
for k in [k for k in os.environ if k.startswith("APEX_")]: del os.environ[k]
os.environ.update(APEX_PORT="9521", APEX_DATA=str(HERE / "tmp" / "doc210" / "sw"))
sys.path.insert(0, str(ROOT))
from apex import config
print("python", sys.version.split()[0], "|", sys.executable, "| config.PAPER_ONLY =", config.PAPER_ONLY)
E = ('apex/engine_main.py', 'os.environ.get("APEX_SHADOW24", "1") != "0"', 'os.environ.get("APEX_SHADOW24") == "1"', "engine starts the companion")
R = ('run_apex.py', 'os.environ.get("APEX_SHADOW24", "1") == "0"', 'os.environ.get("APEX_SHADOW24") != "1"', "preflight says it is off")
G = ('apex/gateway.py', 'os.environ.get("APEX_SHADOW24") == "0"', 'os.environ.get("APEX_SHADOW24") != "1"', "page says unavailable")
for path, old, new, what in (E, R, G):
    text = (ROOT / path).read_text(encoding="utf-8")
    print(f"{path}: the old text occurs {text.count(old)} time(s), the new text {text.count(new)} time(s); line "
          f"{[i + 1 for i, l in enumerate(text.splitlines()) if old in l]}")
    for value in (None, "0", "1", ""):
        os.environ.pop("APEX_SHADOW24", None)
        if value is not None: os.environ["APEX_SHADOW24"] = value
        print(f"    APEX_SHADOW24={'unset' if value is None else repr(value):6} -> {what}: today {eval(old)!s:5} | with the fix {eval(new)}")
os.environ.pop("APEX_SHADOW24", None)
mode = "live"
print("today, nothing set, live mode: the gate of engine_main.main() is",
      bool(mode == "live" and config.PAPER_ONLY and os.environ.get("APEX_SHADOW24", "1") != "0"))
import importlib.util
print("bridge importable here:", importlib.util.find_spec("research.audits.doc210.live_bridge") is not None,
      "| orjson:", importlib.util.find_spec("orjson") is not None)
