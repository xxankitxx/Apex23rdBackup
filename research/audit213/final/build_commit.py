"""Build the commit for the ApexOptionsLatest repository (remote `latest`), 28 Dec 2026.

That repository holds a curated standalone snapshot with a history of its own (three commits of 26 Dec),
so each new state goes ON TOP of its main as one new commit: nothing is overwritten and no force is needed.
The tree is built in a temporary index, so the working tree, the real index and the local branches stay as they are.

  py -3.13 research/audit213/final/build_commit.py            dry run: builds the tree, prints what it holds
  py -3.13 research/audit213/final/build_commit.py --write MSGFILE   also creates the commit object, prints its id
The push itself is a separate command:  git push latest <commit>:refs/heads/main

Scope (the same as the snapshot of 26 Dec, plus what is new since):
  1. every file the snapshot holds, refreshed from disk (removed if it is gone from disk);
  2. new files that neither the project's .gitignore nor the snapshot's own ignore block leaves out, under
     apex/ (not its graph cache), tests/, docs/ and research/audits/ (made after the snapshot), the root (made after
     the snapshot), research/summit16dec/, the two page generators, and of research/audit213/ only the reports and the
     final proof (not the agents' work copies);
  3. secrets/, from 28 Dec. The snapshot was set up on 26 Dec to keep it out, so the first push of 28 Dec left it out
     and the owner was asked. The owner's answer (28 Dec, 07:50): "Add it". The owner's standing rule that secrets/
     goes with every commit therefore holds for this repository too. Its contents are never read or printed here;
  4. the snapshot's own .gitignore, with its /secrets/ line taken out once (line endings kept), and the snapshot's own
     README (final/README_snapshot.md), because the working README describes the backup repository."""
import os, pathlib, subprocess, sys, time

R = pathlib.Path(__file__).resolve().parents[3]
IDX = R / ".git" / "index.latest_build"
BASE = "latest/main"
CUT = time.mktime((2026, 12, 26, 13, 56, 0, 0, 0, -1))            # the snapshot's last push, IST
SNAP_PRE = ("data/evidence/", "data/ticks/", "data/paper/", "data/forecast_lab/collect/", "data/forecast_lab/brains/",
            "data/sim/", "data/recovered/", "graphify-out/", "output/", "tmp/")
ALWAYS = ("research/ui30/build/B6_work/mk.py", "research/ui30/build/B6_work/css.py",
          "research/conductor/overnight_credit.py", "research/spreads31dec/night.py", "research/spreads31dec/price.py",
          "research/box1jan/count_leads.py", "research/box1jan/load.py", "research/box1jan/when.py",
          "research/box1jan/noise.py", "research/box1jan/leads.py", "research/box1jan/test.py",
          "research/box1jan/expiry.py", "research/box1jan/greek.py",
          "research/fewest30dec/opening.py", "research/fewest30dec/count.py",
          "research/fewest30dec/conditions.py", "research/loss30/count_checks.py",
          "research/books25dec/px_extract.py")  # Offline checks and their test imports. No datasets.
README = R / "research/audit213/final/README_snapshot.md"


def git(*a, real=False, inp=None, binary=False):
    env = dict(os.environ) if real else dict(os.environ, GIT_INDEX_FILE=str(IDX))
    env["MSYS_NO_PATHCONV"] = "1"
    r = subprocess.run(["git", "-c", "core.quotepath=false", *a], cwd=R, env=env, input=inp, capture_output=True)
    if r.returncode:
        sys.exit(f"git {' '.join(a[:3])} failed: {r.stderr.decode('utf-8', 'replace')[:600]}")
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def snap_ignored(p):
    b = p.rsplit("/", 1)[-1]
    return (p.startswith(SNAP_PRE) or p == "data/token_cache.json" or "/node_modules/" in "/" + p
            or b.endswith((".pid", ".log", ".pem", ".pfx")) or b.startswith(".env."))


def in_scope(p, new):
    if p.startswith("secrets/") or p in ALWAYS:
        return True
    if p.startswith("apex/"):
        return not p.startswith("apex/graphify-out/")
    if p.startswith(("tests/", "research/summit16dec/")):
        return True
    if p.startswith("research/audit213/"):
        rest = p[len("research/audit213/"):]
        return ("/" not in rest and rest.endswith(".md")) or (rest.startswith("final/") and "/fails/" not in rest
                                                              and not rest.endswith(("would_commit.txt", "latest_files.txt", "README_snapshot.md")))
    if p.startswith(("docs/", "research/audits/")) or "/" not in p:
        return new
    return False


def snapshot_ignore():
    """The snapshot's own ignore list without its /secrets/ line (owner, 28 Dec: "Add it"). None once that is done."""
    raw = git("show", BASE + ":.gitignore", binary=True)
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    lines = raw.split(nl)
    if not any(x.strip() == b"/secrets/" for x in lines):
        return None
    out = []
    for x in lines:
        if x.strip() == b"/secrets/":
            continue
        if x.startswith(b"# Standalone snapshot."):
            out.append(b"# Standalone snapshot. Captures, local runtime output, token caches and key files stay private.")
            out.append(b'# 28 Dec (owner: "Add it"): the secrets folder is tracked here too, as in the backup repository.')
            continue
        out.append(x)
    return nl.join(out)


def main():
    write = len(sys.argv) > 2 and sys.argv[1] == "--write"
    if IDX.exists():
        IDX.unlink()
    git("read-tree", BASE)
    held = set(x for x in git("ls-files", "-z").split("\0") if x)
    cand = set(x for x in (git("ls-files", "-z", real=True) + git("ls-files", "-z", "--others", "--exclude-standard", real=True)).split("\0") if x)
    add, gone = [], []
    for p in sorted(held):
        (add if (R / p).is_file() else gone).append(p)
    fresh = []
    for p in sorted(cand - held):
        f = R / p
        if not f.is_file() or (snap_ignored(p) and not p.startswith("secrets/")):
            continue
        if in_scope(p, f.stat().st_mtime > CUT):
            if f.stat().st_size > 95e6:
                print(f"LEFT OUT, over GitHub's file limit: {p} {f.stat().st_size/1e6:.0f} MB")
                continue
            fresh.append(p)
    if gone:
        git("update-index", "--force-remove", "-z", "--stdin", inp=("\0".join(gone) + "\0").encode("utf-8"))
    own = (".gitignore", "README.md")                                      # the snapshot's own versions of these stand
    paths = [p for p in add + fresh if p not in own]
    git("update-index", "--add", "-z", "--stdin", inp=("\0".join(paths) + "\0").encode("utf-8"))
    for name, data in ((".gitignore", snapshot_ignore()), ("README.md", README.read_bytes().replace(b"\r\n", b"\n"))):
        if data is not None:
            blob = git("hash-object", "-w", "--stdin", inp=data).strip()
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{name}")
    tree = git("write-tree").strip()
    stat = git("diff-tree", "-r", "--name-status", "--no-renames", BASE, tree).splitlines()
    kinds = {"A": [], "M": [], "D": []}
    for x in stat:
        k, p = x.split("\t", 1)
        kinds.setdefault(k[0], []).append(p)
    sizes = {}
    for line in git("ls-tree", "-r", "-l", tree).splitlines():
        a, p = line.split("\t", 1)
        sizes[p] = int(a.split()[-1])
    print(f"tree {tree}: {len(sizes)} files, {sum(sizes.values())/1e6:,.0f} MB")
    print(f"against {BASE}: added {len(kinds['A'])}, changed {len(kinds['M'])}, removed {len(kinds['D'])}")
    top = {}
    for p in kinds["A"]:
        parts = p.split("/")
        k = "/".join(parts[:3]) if parts[0] == "research" and len(parts) > 3 else "/".join(parts[:2]) if len(parts) > 2 else parts[0] if len(parts) > 1 else "(root)"
        top[k] = top.get(k, 0) + 1
    print("added, by folder: " + "; ".join(f"{k} {n}" for k, n in sorted(top.items(), key=lambda x: -x[1])))
    print("changed: " + " ".join(kinds["M"]))
    if kinds["D"]:
        print("removed: " + " ".join(kinds["D"][:40]))
    big = sorted(((s, p) for p, s in sizes.items() if p in set(kinds["A"]) | set(kinds["M"])), reverse=True)[:8]
    print("largest added or changed: " + "; ".join(f"{p} {s/1e6:.1f} MB" for s, p in big))
    if write:
        env = dict(os.environ, MSYS_NO_PATHCONV="1")
        mail = subprocess.run(["git", "config", "--get", "user.email"], cwd=R, capture_output=True, text=True).stdout.strip()
        for k in ("AUTHOR", "COMMITTER"):
            env[f"GIT_{k}_NAME"] = "xxankitxx"
            env[f"GIT_{k}_EMAIL"] = mail
        r = subprocess.run(["git", "commit-tree", tree, "-p", BASE, "-F", sys.argv[2]], cwd=R, env=env, capture_output=True, text=True)
        if r.returncode:
            sys.exit("commit-tree failed: " + r.stderr[:400])
        print("commit " + r.stdout.strip())
    IDX.unlink()


main()
