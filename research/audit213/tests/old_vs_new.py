"""Audit 213 "tests": each pre-Saturday version of a changed node test, ALONE, against the code as it is now.
The mirror research/audit213/tests/old/ holds a copy of apex/ and tests/ as they are now; one old test file at a time
is laid over it, run, and the current file put back. Lists every old assertion that no longer holds."""
import pathlib, re, shutil, subprocess
R = pathlib.Path("D:/ApexOptions"); W = R / "research/audit213/tests"; O = W / "old"; OUT = W / "old_out"; OUT.mkdir(exist_ok=True)
rep = open(W / "old_vs_new.txt", "w", encoding="utf-8")
for line in open(W / "closest_index.txt", encoding="utf-8"):
    m = re.match(r"(tests/\S+): closest (\S+) ", line)
    if not m or m.group(1).endswith(".py"): continue
    rel, old = m.groups(); name = pathlib.PurePosixPath(rel).name
    if name == "forecast_headline_test.js": continue      # helper, needs a path
    for f in (R / "tests").rglob("*"):                     # put every current test file back first
        pass
    shutil.copyfile(R / rel, O / rel)
    # all current, then this one old
    shutil.copyfile(R / old, O / rel)
    r = subprocess.run(["node", rel], cwd=O, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    shutil.copyfile(R / rel, O / rel)                      # current version back
    full = r.stdout + r.stderr; (OUT / (name + ".alone.txt")).write_text(full, "utf-8")
    fails = [l.strip()[:260] for l in full.splitlines() if re.match(r"\s*(FAIL|not ok|✖)", l)]
    msg = [l.strip()[:300] for l in full.splitlines() if "AssertionError" in l or "did not match" in l or "Expected values" in l][:3]
    rep.write(f"{'PASS' if r.returncode == 0 else 'FAIL'} old {rel} (from {old.split('/tests/')[0]}): {len(fails)} failing case lines\n")
    for l in fails[:12]: rep.write("     " + l + "\n")
    if r.returncode and not fails:
        for l in msg: rep.write("     " + l + "\n")
rep.close(); print(open(W / "old_vs_new.txt", encoding="utf-8").read())
