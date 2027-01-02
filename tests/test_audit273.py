"""Doc 273. Verify evidence provenance without scheduling any performance jobs."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COMPARISONS = ('books269.cjs', 'flow269.cjs', 'research269.cjs', 'stocks269.cjs',
               'levels269.cjs', 'wire269.cjs', 'cache269.cjs')


def _node(script, *args):
    node = shutil.which("node")
    if not node:
        pytest.skip("node unavailable")
    return subprocess.run([node, "tests/"+script, *map(str, args)], cwd=ROOT,
                          capture_output=True, text=True, encoding="utf8", timeout=70)


@pytest.mark.parametrize("script", COMPARISONS)
def test_no_implicit_control(script):
    missing = _node(script)
    assert missing.returncode != 0 and "Doc 268 control" in missing.stderr, script
    same = _node(script, ROOT)
    assert same.returncode != 0 and "Doc 268 control" in same.stderr, script


@pytest.fixture(scope="module")
def reference(tmp_path_factory):
    from tests.control273 import reconstruct
    return reconstruct(tmp_path_factory.mktemp("generated-comparison"))


@pytest.mark.parametrize("script", COMPARISONS)
def test_against_verified_control(script, reference):
    result = _node(script, reference)
    assert result.returncode == 0, result.stderr[-2000:]
    assert json.loads(result.stdout)


def test_control_corruption_rejected(reference, tmp_path):
    altered = shutil.copytree(reference, tmp_path/"altered")
    target = altered/"apex/static/insight-levels.js"
    target.write_bytes(target.read_bytes()+b"\n")
    err = _node("levels269.cjs", altered)
    assert err.returncode != 0 and "Wrong source" in err.stderr


def _audit_modules(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/"research/audits"))
    import supplement268
    import verify269
    return supplement268, verify269


def test_historical_raw_timings_checked_before_current_sources(monkeypatch, tmp_path):
    _, verify = _audit_modules(monkeypatch)
    (tmp_path/"alt5.json").write_text('{"changed":true}', encoding="utf8")
    monkeypatch.setattr(verify, "OUT", tmp_path)
    monkeypatch.setattr(verify, "control", lambda: pytest.fail("Missing early raw timing integrity check"))
    with pytest.raises(ValueError, match="Evidence mismatch"):
        verify.report()


def test_historical_receipts_checked():
    from research.audits import seal273
    assert seal273.verify(ROOT/"docs/evidence269") == 148


def test_new_inventory_rejects_drift_or_replacement(tmp_path):
    from research.audits import seal273
    receipt = tmp_path/"test"
    manifest = tmp_path/"hashes.json"
    receipt.mkdir()
    a = receipt/"a.json"
    a.write_bytes(b'{"ms":1}\n')
    digest = seal273.capture(receipt, manifest, "fixture")
    with pytest.raises(FileExistsError):
        seal273.capture(receipt, manifest, "fixture")
    with pytest.raises(ValueError):
        seal273.capture(receipt, receipt/"invalid.json", "fixture")
    a.write_bytes(b'{"ms":1}\r\n')
    def check():
        return seal273.verify(receipt, manifest, digest, "fixture")
    assert check() == 1
    for data in (b'{"ms":2}\n', None):
        if data:
            a.write_bytes(data)
        else:
            a.unlink()
        with pytest.raises(ValueError, match="Evidence mismatch"):
            check()
    a.write_bytes(b'{"ms":1}\n')
    (receipt/"extra.json").write_bytes(b'{}')
    with pytest.raises(ValueError, match="Evidence mismatch"):
        check()
    manifest.write_bytes(b'{}')
    with pytest.raises(ValueError, match="Unrecognized"):
        check()


def test_observer_and_reader_agree_on_method(tmp_path):
    from apex.conductor import evolution_learning as learning
    node = shutil.which("node")
    if not node:
        pytest.skip("node unavailable")
    source = r"""
const fs=require('node:fs'),path=require('node:path'),dir=process.argv[1];
const fixture=name=>require('./tests/'+name+'.cjs');
const {rig,day}=fixture('observer187');
const {input,settings}=fixture('premium232');
const ctx=rig({disk:dir,env:{APEX_SR_PAPER:JSON.stringify(settings)}});
try{
  const {s,packet}=input(0);
  ctx.pipe.emit('line','anchors\t'+JSON.stringify(packet));
  ctx.send(2,0,s);
  const rows=fs.readFileSync(path.join(dir,'evolution-'+day+'.jsonl'),'utf8').trim().split('\n');
  console.log(JSON.parse(rows[0]).method);
}finally{ctx.stop();}
"""
    result = subprocess.check_output([node, "-e", source, str(tmp_path)], cwd=ROOT, timeout=20)
    assert result.decode().strip() == learning.method_id()


def test_worker_source_versioned_in_reader_and_auditor(monkeypatch, tmp_path):
    from apex.conductor import evolution_learning as learning
    audit, _ = _audit_modules(monkeypatch)
    old = learning.method_id()
    monkeypatch.setattr(learning, "__file__", str(tmp_path/"apex/conductor/evolution_learning.py"))
    directory = tmp_path/"apex"
    shutil.copytree(ROOT/"apex/static", directory/"static", ignore=shutil.ignore_patterns("*.ttf","*.woff*"))
    file = "session_evidence.cjs"
    worker = directory/file
    source = (ROOT/"apex"/file).read_bytes().replace(b"\r\n", b"\n")
    worker.write_bytes(source.replace(b"\n", b"\r\n"))
    assert learning.method_id() == old == audit.method(tmp_path)
    worker.write_bytes(source + b"\n// one observation-path change\n")
    assert learning.method_id() != old
    assert audit.method(tmp_path) == learning.method_id()
    assert audit.method(tmp_path, legacy=True) == audit.method(ROOT, legacy=True)
