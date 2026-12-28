"""GitHub refuses any file over 100 MB. This keeps such files in the repository as a .gz beside the original.

  py -3.13 research/audit213/final/big_files.py pack      before a commit: every un-ignored file over 95 MB gets a
                                                          .gz copy and its own line in .gitignore (the .gz is committed)
  py -3.13 research/audit213/final/big_files.py unpack    after a clone: restores each original from its .gz
Nothing is deleted. The originals stay on disk; only the compressed copy travels.
"""
import gzip, pathlib, shutil, subprocess, sys

R = pathlib.Path(__file__).resolve().parents[3]
LIMIT = 95 * 1024 * 1024
MARK = "# files over GitHub's 100 MB limit: committed as .gz (research/audit213/final/big_files.py)"


def listed():
    lines = (R / ".gitignore").read_text(encoding="utf-8").splitlines()
    return [x[1:] for x in lines[lines.index(MARK) + 1:] if x.startswith("/")] if MARK in lines else []


def pack():
    out = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "-co", "--exclude-standard"], cwd=R,
                         capture_output=True, check=True).stdout.decode("utf-8").splitlines()
    big = [p for p in out if (R / p).is_file() and (R / p).stat().st_size > LIMIT]
    have = listed()
    for p in sorted(set(big + have)):
        src, dst = R / p, R / (p + ".gz")
        if src.is_file() and (not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime):
            with open(src, "rb") as a, open(dst, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as b:
                shutil.copyfileobj(a, b, 1 << 20)
            print("packed", p)
    new = [p for p in big if p not in have]
    if new:
        text = (R / ".gitignore").read_bytes()
        nl = b"\r\n" if b"\r\n" in text else b"\n"
        add = ([] if MARK in text.decode("utf-8") else [MARK]) + ["/" + p for p in new]
        (R / ".gitignore").write_bytes(text.rstrip(b"\r\n") + nl + nl.join(x.encode("utf-8") for x in add) + nl)
    return new


def unpack():
    for p in listed():
        src, dst = R / (p + ".gz"), R / p
        if src.is_file() and not dst.exists():
            with gzip.open(src, "rb") as a, open(dst, "wb") as b:
                shutil.copyfileobj(a, b, 1 << 20)
            print("restored", p)


if __name__ == "__main__":
    {"pack": pack, "unpack": unpack}[sys.argv[1]]()
