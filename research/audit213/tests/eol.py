"""Line endings of the shipped files changed since Sat 26 Dec, now and in the K2 copy of 26 Dec 00:20 and git HEAD."""
import pathlib, subprocess
R = pathlib.Path(__file__).resolve().parents[3]
K = R / "research/ui30/break/K2/root"
def eol(b):
    crlf = b.count(b"\r\n"); lf = b.count(b"\n") - crlf
    return f"CRLF {crlf:5d} LF {lf:5d}"
import glob
names = [l.strip() for l in open(R / "research/audit213/tests/shipped_changed.txt") if l.strip()]
names += [p.replace("\\", "/") for p in glob.glob("apex/static/*.js", root_dir=R) if p.replace("\\", "/") not in names]
tracked = set(subprocess.run(["git", "ls-files"], cwd=R, capture_output=True, text=True).stdout.split("\n"))
for n in names:
    p = R / n
    if not p.exists(): continue
    now = eol(p.read_bytes()); k = eol((K / n).read_bytes()) if (K / n).exists() else "-"
    h = eol(subprocess.run(["git", "show", "HEAD:" + n], cwd=R, capture_output=True).stdout) if n in tracked else "untracked"
    flag = "  <-- MIXED" if ("CRLF     0" not in now and "LF     0" not in now) else ""
    chg = "  <-- CHANGED since 26 Dec 00:20" if k != "-" and (("CRLF     0" in k) != ("CRLF     0" in now)) else ""
    print(f"{n:40s} now {now} | K2 {k} | HEAD {h}{flag}{chg}")
