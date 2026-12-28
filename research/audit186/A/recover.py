# Recover every Write/Edit Claude made to the two 184 account test files from the session transcript (read-only),
# rebuild the file as Claude left it, and compare its sha256 prefix with docs/185's "Received" column.
import json, sys, hashlib, glob, os
base = r"C:\Users\Ankit Madhogaria\.claude\projects\D--ApexOptions"
files = glob.glob(base + r"\*.jsonl") + glob.glob(base + r"\*\**\*.jsonl", recursive=True)
targets = {"ideas184_accounts.cjs": [], "test_ideas184_accounts.py": []}
for f in files:
    with open(f, encoding="utf-8", errors="replace") as fh:
        for ln, line in enumerate(fh):
            if "ideas184_accounts" not in line:
                continue
            try:
                d = json.loads(line)
            except Exception:
                continue
            msg = d.get("message") or {}
            c = msg.get("content")
            if not isinstance(c, list):
                continue
            for part in c:
                if part.get("type") == "tool_use" and part.get("name") in ("Write", "Edit"):
                    inp = part.get("input") or {}
                    fp = (inp.get("file_path") or "").replace("\\", "/")
                    for k in targets:
                        if fp.endswith("tests/" + k):
                            targets[k].append((d.get("timestamp"), os.path.basename(f), part["name"], inp))
for k, ops in targets.items():
    ops.sort(key=lambda x: x[0] or "")
    print(k, "ops:", [(o[0], o[2]) for o in ops])
    text = None
    for ts, f, name, inp in ops:
        if name == "Write":
            text = inp["content"]
        elif text is not None:
            old, new = inp["old_string"], inp["new_string"]
            if old not in text:
                print("   !! edit old_string not found at", ts)
                continue
            text = text.replace(old, new) if inp.get("replace_all") else text.replace(old, new, 1)
    if text is not None:
        for nl in ("\n", "\r\n"):
            b = text.replace("\r\n", "\n").replace("\n", nl).encode("utf-8")
            print("   sha", repr(nl), hashlib.sha256(b).hexdigest()[:12], len(b))
        open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "recovered_" + k), "w", encoding="utf-8", newline="\n").write(text.replace("\r\n", "\n"))
