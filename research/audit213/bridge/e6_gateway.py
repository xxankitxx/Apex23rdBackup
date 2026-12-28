"""Audit 213 / bridge. The /shadow-24 route with missing, half-written and hostile pointers.
Calls the route function directly (as ChatGPT's check_bridge does). No server, port 9487, private folder."""
import os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
data = HERE / "run" / "doc210" / "e6"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"))
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
from apex import config
from apex.gateway import live_shadow_comparison as route
root = Path(config.DATA_DIR) / "shadow24_9487"
day = config.now_ist().date().isoformat()
tok = "0123456789abcdef0123456789abcdef"
secret = data / "outside.html"; secret.parent.mkdir(parents=True, exist_ok=True); secret.write_text("<h1>OUTSIDE FILE</h1>")
def case(label, prepare, env=None):
    import shutil
    if root.exists(): shutil.rmtree(root)
    for k in ("APEX_SHADOW24", "APEX_SHADOW24_AFTER"): os.environ.pop(k, None)
    os.environ.update(env or {})
    try:
        prepare()
        r = route()
        body = r.body
        kind = "UNAVAILABLE page" if b"comparison is unavailable" in body else ("OUTSIDE FILE SERVED" if b"OUTSIDE FILE" in body else f"served {len(body)} bytes: {body[:60]!r}")
        print(f"  {label:62s} -> {r.status_code} {kind}")
    except BaseException as exc:
        print(f"  {label:62s} -> RAISED {type(exc).__name__}: {exc}")
def ptr(text, html=b"<html><!-- live-refresh --><table></table></html>", where=None):
    def go():
        root.mkdir(parents=True, exist_ok=True)
        (root / "current.txt").write_bytes(text if isinstance(text, bytes) else text.encode("ascii"))
        if where is not None:
            p = root / where; p.mkdir(parents=True, exist_ok=True)
            if html is not None: (p / "comparison.html").write_bytes(html)
    return go
print("gateway /shadow-24, folder", root)
case("no shadow24 folder at all", lambda: None)
case("folder, no current.txt", lambda: root.mkdir(parents=True))
case("current.txt empty (half written)", ptr(""))
case("current.txt = today/token, report not written yet", ptr(f"{day}/{tok}"))
case("current.txt = today/token, folder there, no html", ptr(f"{day}/{tok}", html=None, where=f"{day}/{tok}"))
case("current.txt = today/token, html there", ptr(f"{day}/{tok}", where=f"{day}/{tok}"))
case("html is empty (0 bytes)", ptr(f"{day}/{tok}", html=b"", where=f"{day}/{tok}"))
case("pointer with a trailing newline", ptr(f"{day}/{tok}\n", where=f"{day}/{tok}"))
case("pointer ../../outside (path escape)", ptr("../../outside"))
case("pointer today/../../outside", ptr(f"{day}/../../outside"))
case("pointer absolute path", ptr(str(secret).replace("\\", "/")))
case("pointer yesterday's date", ptr(f"2026-12-24/{tok}", where=f"2026-12-24/{tok}"))
case("pointer upper-case token", ptr(f"{day}/{tok.upper()}", where=f"{day}/{tok.upper()}"))
case("pointer non-ASCII bytes", ptr(b"\xff\xfe\x00garbage"))
case("pointer 1 MiB of junk", ptr(b"a" * (1 << 20)))
case("current.txt is a directory", lambda: (root / "current.txt").mkdir(parents=True))
case("comparison.html is a directory", lambda: (ptr(f"{day}/{tok}", html=None, where=f"{day}/{tok}")(), (root / day / tok / "comparison.html").mkdir()))
case("APEX_SHADOW24=0 (switched off), good report on disk", ptr(f"{day}/{tok}", where=f"{day}/{tok}"), {"APEX_SHADOW24": "0"})
case("APEX_SHADOW24_AFTER later than the pointer (old launch)", ptr(f"{day}/{tok}", where=f"{day}/{tok}"), {"APEX_SHADOW24_AFTER": str(time.time() + 60)})
case("APEX_SHADOW24_AFTER not a number", ptr(f"{day}/{tok}", where=f"{day}/{tok}"), {"APEX_SHADOW24_AFTER": "abc"})
case("APEX_SHADOW24_AFTER = nan", ptr(f"{day}/{tok}", where=f"{day}/{tok}"), {"APEX_SHADOW24_AFTER": "nan"})
r = route(); print("  headers:", dict(r.headers))
import shutil; shutil.rmtree(root, ignore_errors=True)
