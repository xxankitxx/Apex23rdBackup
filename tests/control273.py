"""Build only the six Doc 268 JavaScript controls from the immutable 269 patch."""
import hashlib
import json
from pathlib import Path
import subprocess
from research.audits.seal273 import frozen_files, verify

ROOT = Path(__file__).resolve().parents[1]


def reconstruct(tmpdir):
    folder = Path(tmpdir).resolve() / "frozen268"
    folder.mkdir()

    receipt = ROOT / "docs/evidence269"
    verify(receipt)
    files = json.loads((receipt/"source.json").read_bytes())
    blobs = frozen_files(files, ROOT)
    for name, hashes in files.items():
        assert name.startswith("apex/") and ".." not in name
        data = blobs[name]
        assert hashlib.sha256(data).hexdigest() == hashes["after"], name
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    subprocess.run(["git", "apply", "--no-index", "--whitespace=nowarn", "-"],
                   cwd=folder, input=(receipt/"restore-control.patch").read_bytes().replace(b"\r\n", b"\n"),
                   check=True, timeout=20)
    for name, hashes in files.items():
        text = (folder / name).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(text).hexdigest() == hashes["before"], name
    return folder
