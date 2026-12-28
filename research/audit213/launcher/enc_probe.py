"""Audit 213 (launcher): text-mode open()/read_text()/write_text() calls WITHOUT an encoding in the code a live start
runs. ApexOptions.cmd sets PYTHONUTF8=1 (default text encoding UTF-8); `py -3.13 run_apex.py live` does not (cp1252)."""
import ast, os, sys
ROOT = r"D:\ApexOptions"
files = [os.path.join(ROOT, "run_apex.py")]
for base in ("apex", os.path.join("research", "audits", "doc210")):
    for dp, dn, fn in os.walk(os.path.join(ROOT, base)):
        dn[:] = [d for d in dn if d != "__pycache__"]
        files += [os.path.join(dp, f) for f in fn if f.endswith(".py")]
hits = []
for p in files:
    src = open(p, encoding="utf-8-sig").read()
    lines = src.splitlines()
    for node in ast.walk(ast.parse(src)):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
        kw = {k.arg for k in node.keywords}
        if "encoding" in kw:
            continue
        if name == "open" and (isinstance(f, ast.Name) or (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ("io", "codecs"))):
            mode = None
            if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant):
                mode = node.args[1].value
            for k in node.keywords:
                if k.arg == "mode" and isinstance(k.value, ast.Constant):
                    mode = k.value.value
            if len(node.args) >= 2 and not isinstance(node.args[1], ast.Constant):
                mode = "?"
            if mode is None:
                mode = "r"
            if isinstance(mode, str) and "b" in mode:
                continue
            if len(node.args) >= 4:          # encoding given positionally
                continue
            hits.append((os.path.relpath(p, ROOT).replace(os.sep, "/"), node.lineno, f"open mode {mode!r}", lines[node.lineno - 1].strip()[:150]))
        elif name in ("read_text", "write_text") and isinstance(f, ast.Attribute):
            if name == "read_text" and node.args:
                continue
            if name == "write_text" and len(node.args) >= 2:
                continue
            hits.append((os.path.relpath(p, ROOT).replace(os.sep, "/"), node.lineno, name, lines[node.lineno - 1].strip()[:150]))
print("files", len(files), "calls without an encoding:", len(hits))
for h in sorted(hits):
    print(f"{h[0]}:{h[1]}  [{h[2]}]  {h[3]}")
