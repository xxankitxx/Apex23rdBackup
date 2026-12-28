"""Audit 213 / books: the new lines in Engine._fault call name.startswith(...). Is every name handed to _safe/_fault text?"""
import ast, sys
src = open(r"D:\ApexOptions\apex\engine_main.py", encoding="utf-8").read(); t = ast.parse(src); kinds = {}
for n in ast.walk(t):
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("_safe", "_fault") and n.args:
        a = n.args[0]
        k = "text" if isinstance(a, ast.Constant) and isinstance(a.value, str) else "f-string" if isinstance(a, ast.JoinedStr) else \
            "text + text" if isinstance(a, ast.BinOp) else "name:" + ast.unparse(a)
        kinds.setdefault(k, []).append(n.lineno)
for k, v in sorted(kinds.items()): print(f"{k}: {len(v)} calls" + ("" if k in ("text", "f-string") else f" at lines {v[:12]}"))
