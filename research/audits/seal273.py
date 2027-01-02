"""Verify the committed Doc 269 receipts without running a worker.

The 148 SHA-256 hashes were derived from Git blob bytes at 359cefda, not
from working files. This detects later drift, not errors at capture time.
For future completed text studies call capture(folder, new_path, origin)
once, store its returned digest independently, then use verify(...).
"""
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
COMMIT = "359cefdaac46e8f8b1e3c60db345cd0fae92dc3a"
MIRROR = "86776924cbfb6f5b775cb70e947d00a2ea210ec3"
RECEIPTS = ROOT / "docs/evidence273/receipts269.json"
DIGEST = "b9b6dc11a92680b15b4a3edf2037f82fccf8bdbbf5c3feeeb86510bdbdc6ecd6"


def _bytes(file):
    # Git checked these text blobs in with LF. Normalize checkout CRLF only.
    return file.read_bytes().replace(b"\r\n", b"\n")


def frozen_files(paths, repository=ROOT):
    """Read 269 sources offline, including on clones of the public mirror.

    Both commits have the same evidence269 tree. Application blobs can have
    checkout-specific CRLF, so callers must verify the LF-normalized source
    digests before accepting them. Never fall back to HEAD or mix revisions.
    """
    paths = sorted(set(paths))
    for key in paths:
        if (not key.startswith(("apex/", "docs/evidence269/")) or ".." in key
                or any(c in key for c in "\r\n\\:")):
            raise ValueError("Unexpected control path")
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")
    for rev in (COMMIT, MIRROR):
        query = "".join(f"{rev}:{name}\n" for name in paths).encode()
        output = BytesIO(subprocess.check_output(["git", "cat-file", "--batch"], input=query,
                                                 cwd=repository, env=env, timeout=30))
        files = {}
        for name in paths:
            header = output.readline().rstrip(b"\n")
            if header.endswith(b" missing"):
                break
            _, kind, size = header.split()
            data = output.read(int(size))
            if kind != b"blob" or output.read(1) != b"\n":
                raise ValueError(f"Invalid Git blob for {name}")
            files[name] = data.replace(b"\r\n", b"\n")
        else:
            return files
    raise ValueError("Missing frozen Doc 269 sources. Need commit 359cefda or 86776924 in local history.")


def _inventory(root):
    if not root.is_dir() or root.is_symlink() or os.path.isjunction(root):
        raise ValueError("Evidence mismatch in root directory")
    result = {}
    for child in root.iterdir():
        if child.is_symlink() or os.path.isjunction(child):
            raise ValueError(f"Evidence mismatch at linked path {child.name}")
        if child.is_dir():
            for name, value in _inventory(child).items():
                result[child.name+"/"+name] = value
        elif child.is_file():
            result[child.name] = sha256(_bytes(child)).hexdigest()
        else:
            raise ValueError(f"Evidence mismatch at {child.name}")
    return result


def capture(folder, destination, origin):
    """One-shot inventory of finished, private UTF-8 text receipts."""
    folder, destination = Path(folder), Path(destination)
    if destination.resolve().is_relative_to(folder.resolve()):
        raise ValueError("Keep the independent inventory outside the receipt folder")
    files = _inventory(folder)
    if not files or not origin:
        raise ValueError("Need receipts and a source identifier")
    obj = dict(algorithm="SHA-256", normalization="CRLF to LF", origin=origin, files=files)
    body = (json.dumps(obj, sort_keys=True, indent=1)+"\n").encode()
    with destination.open("xb") as f:
        f.write(body)
    return sha256(body).hexdigest()


def verify(folder, manifest=RECEIPTS, digest=DIGEST, origin=COMMIT):
    body = _bytes(Path(manifest))
    if sha256(body).hexdigest() != digest:
        raise ValueError("Unrecognized evidence inventory")
    expected = json.loads(body)
    if (expected["origin"] != origin or expected["algorithm"] != "SHA-256"
            or expected["normalization"] != "CRLF to LF"):
        raise ValueError("Wrong evidence source or format")
    files = expected["files"]
    actual = _inventory(Path(folder))
    differences = [f for f in sorted(files.keys() | actual.keys()) if files.get(f) != actual.get(f)]
    if differences:
        raise ValueError("Evidence mismatch in " + ", ".join(differences[:10]))
    return len(files)


if __name__ == "__main__":
    print("Verified", verify(ROOT/"docs/evidence269"), "receipts against", COMMIT)
