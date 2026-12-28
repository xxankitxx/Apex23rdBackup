"""Times Engine.publish() on recorded data, old Python tree against new. Reuses research/ui30/rig/build_tape.py as it is
(no engine step, no books, private table, temporary APEX_DATA) with five text changes. Usage: pub_time.py TREE TAG FROM TO"""
import os, sys, pathlib
TREE, TAG, T0, T1 = sys.argv[1:5]
K6 = pathlib.Path(__file__).resolve().parent
RIG = K6.parents[1] / "rig" / "build_tape.py"
src = RIG.read_text("utf-8")
def rep(a, b, n=1):
    global src
    assert src.count(a) >= 1, a
    src = src.replace(a, b)
rep('ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))', f'ROOT = r"{TREE}"')
rep('REAL = os.path.join(ROOT, "data")', 'REAL = r"D:/ApexOptions/data"')
rep('os.environ["APEX_PORT"] = "8801"', 'os.environ["APEX_PORT"] = "9466"')
rep('ui30_t_', 'k6_t_'); rep('ui30_b_', 'k6_b_')
rep('os.path.join(ROOT, "apex", "static", "live", "nifty_breadth.json")', 'r"D:/ApexOptions/apex/static/live/nifty_breadth.json"')
rep('files = side(due, snap, one, state)', 'files = {}')
rep('eng.voice = em.Voice()', '''eng.voice = em.Voice()
    eng.commentary = em.Commentary(DAY, paper_dir=os.path.join(TMP, "paper"), log=lambda *a: LOGS.append(" ".join(map(str, a))))''')
rep('''    if one:
        safe("voice", lambda: eng.voice.view(eng, ctx))''', '''    if one:
        t0 = _pc(); safe("voice", lambda: eng.voice.view(eng, ctx)); t1 = _pc()
        safe("commentary", lambda: eng.commentary.update(ctx, eng)); t2 = _pc()
        STEP.append((t1 - t0, t2 - t1, bool(eng.books[cm.BOOK].pos)))''')
rep('''eng.blob = types.SimpleNamespace(write_state=lambda st, raw=None: got.append((st, raw)), last_state_oversize=False)''',
    '''eng.blob = _Tee(got)''')
rep('''        eng.publish()
''', '''        c0, t0 = time.process_time(), _pc()
        eng.publish()
        t1, c1 = _pc(), time.process_time()
        PUB.append((now, t1 - t0, c1 - c0, _Tee.n, bool(eng.books[cm.BOOK].pos), one))
''')
rep('''em.Engine.step = em.Engine.run_books = _never''', '''em.Engine.step = em.Engine.run_books = _never
_pc = time.perf_counter
LOGS, STEP, PUB, FAULTS = [], [], [], {}
def _count(self, name):
    import traceback
    k = name + " | " + traceback.format_exc().strip().splitlines()[-1]
    FAULTS[k] = FAULTS.get(k, 0) + 1
em.Engine._fault = _count
class _Tee:
    """The engine's own write_state into the private blob (so encoding and copying are timed), and a copy for the check."""
    n = 0
    def __init__(self, got): self.got = got
    def write_state(self, st, raw=None):
        blob.write_state(st, raw)
        _Tee.n = blob.HDR.unpack_from(blob.shm.buf, 0)[1]
        self.last_state_oversize = blob.last_state_oversize
        self.got.append((st, raw))''')
rep('''out = time.time(), os.path.join(HERE, "tape", NAME + ".jsonl.gz")''', '''out = time.time(), os.path.join(OUT, NAME + ".jsonl.gz")''')
rep('os.path.join(HERE, "tape", NAME + ".instruments.json")', 'os.path.join(OUT, NAME + ".instruments.json")')
OUT = os.environ["K6_OUT"]
sys.argv = [str(RIG), "pub_" + TAG, os.environ.get("K6_DAY", "2026-12-24"), T0, T1]
G = {"__name__": "k6", "__file__": str(RIG), "OUT": OUT}
SIZES = {}
exec(compile(src, str(RIG), "exec"), G)
import json, statistics as st
P, S = G["PUB"], G["STEP"]
def q(v, p): v = sorted(v); return round(v[min(len(v) - 1, int(p * len(v)))], 2) if v else None
for held in (False, True):
    for one in (True, False):
        r = [x for x in P if x[4] == held and x[5] == one]
        if r:
            ms = [1000 * x[1] for x in r]
            print(f"{TAG} {'held' if held else 'flat'} {'whole second' if one else 'half second '} n={len(r)} publish ms median {q(ms,.5)} p95 {q(ms,.95)} max {q(ms,1)} cpu-ms mean {1000*sum(x[2] for x in r)/len(r):.2f} bytes median {st.median(x[3] for x in r):.0f} max {max(x[3] for x in r)}")
for held in (False, True):
    r = [x for x in S if x[2] == held]
    if r: print(f"{TAG} {'held' if held else 'flat'} voice ms median {q([1000*x[0] for x in r],.5)} p95 {q([1000*x[0] for x in r],.95)} max {q([1000*x[0] for x in r],1)} | commentary ms median {q([1000*x[1] for x in r],.5)} p95 {q([1000*x[1] for x in r],.95)} max {q([1000*x[1] for x in r],1)} n={len(r)}")
print(TAG, "engine faults", G["FAULTS"], "| commentary log lines", len(G["LOGS"]), G["LOGS"][:3])
