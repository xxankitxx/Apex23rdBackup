"""One label for the installed system (docs/179 F-15).

A hash of every code file the running system is made of (apex/**/*.py, .js, .cjs, .html, .css and
run_apex.py), with the time of the newest of them. Read once, when the process that asks starts. The
"171.1" strings elsewhere are a protocol version between the gateway and the page; they do not change
when a file changes and identify nothing.
"""
import hashlib
import os
from datetime import datetime

from . import config

KINDS = (".py", ".js", ".cjs", ".html", ".css")
_CACHE = None


def _files(root):
    for folder, _, names in sorted(os.walk(root)):
        if "__pycache__" in folder:
            continue
        for name in sorted(names):
            if name.endswith(KINDS):
                yield os.path.join(folder, name)


def stamp():
    """{"id": 8 hex, "newest": "22 Dec 22:51", "files": n, "label": "3fa9c2d1 · 22 Dec 22:51"}; cached."""
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    root = os.path.dirname(os.path.abspath(__file__))
    paths = list(_files(root))
    launcher = os.path.join(os.path.dirname(root), "run_apex.py")
    if os.path.isfile(launcher):
        paths.append(launcher)
    digest, newest, count = hashlib.sha256(), 0.0, 0
    for path in paths:
        try:
            with open(path, "rb") as f:
                body = f.read()
            newest = max(newest, os.path.getmtime(path))
        except OSError:
            continue
        # line endings differ between a clone and the working folder; the label must not
        digest.update(os.path.relpath(path, os.path.dirname(root)).replace("\\", "/").encode() + b"\0"
                      + body.replace(b"\r\n", b"\n") + b"\0")
        count += 1
    when = datetime.fromtimestamp(newest, config.IST).strftime("%d %b %H:%M") if newest else "unknown"
    ident = digest.hexdigest()[:8]
    _CACHE = dict(id=ident, newest=when, files=count, label=f"{ident} · {when}")
    return _CACHE
