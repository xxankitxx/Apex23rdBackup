"""Read-only quote extraction for the fresh Doc 205 native trades.

Usage: py -3.13 -B -X utf8 -u research/audits/doc205/shadow_frames.py LANE COUNT
LANE is zero based. Each stream is JSON lines compressed with gzip, ordered by
(integer nanoseconds, key). Only a matching final manifest certifies a stream.
"""
from pathlib import Path
import hashlib
import importlib.util
import os
import sys
import tempfile
import time

import orjson
import psutil

HERE = Path(__file__).resolve().parent
B = HERE.parents[2] / 'data/replay/batch/doc205'
OUT = B / 'shadow_frames'
READER = HERE.parent / 'doc203/frames.py'
SECOND = 1_000_000_000
STEP = SECOND // 10
OFFSETS = sorted({5, 10, 15, 20, 25, 30, 45, 90, 150, 180, 210, 240, 270, 360, 420, 480, 540}
                 | {s + delay for s in (60, 120, 300, 600) for delay in range(6)})
VERSION = 1


def read(path):
    for attempt in range(80):
        try:
            return orjson.loads(path.read_bytes())
        except (PermissionError, FileNotFoundError):
            if attempt == 79:
                raise
            time.sleep(0.075)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ns(t):
    # 100 ms steps are integers in replay_fast. At 2026 epoch times a float
    # scaled directly by 1e9 can land up to 128 ns either side of the step.
    i = round(t * 10)
    require(abs(t - i / 10) < 1e-6, f'off the native replay clock {t}')
    return i * STEP


def schedule(books):
    targets = set()
    count = no_trigger = 0
    for book in books.values():
        for t in book['trades']:
            if t.get('adjustment') or not (t.get('key') or '').startswith('NIFTY|OPT|'):
                continue
            k = t['key']
            start, stop = ns(t['t_in']), ns(t['t_out'])
            require(0 < start <= stop, 'invalid native trade clocks')
            count += 1
            targets.update(((start, k), (stop, k)))
            if t.get('trigger_t'):
                trigger = ns(t['trigger_t'])
                require(trigger <= start, 'trigger later than entry')
                targets.update((trigger - s * SECOND, k) for s in (0, 30, 60))
            else:
                no_trigger += 1
            for s in OFFSETS:
                when = start + s * SECOND
                if when > stop:
                    break
                targets.add((when, k))
    return sorted(targets, reverse=True), count, no_trigger


def scan_module():
    # Load a private, unregistered copy. The only entry point used for tape
    # reading is day(). No old campaign folders, launchers or timers are run.
    spec = importlib.util.spec_from_file_location('_shadow_reader', READER)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    reader.B = B
    return reader


def verify(meta, tape):
    for k in ('day', 'packets', 'first', 'last', 'backwards', 'widest', 'gapsOver5s'):
        require(meta[k] == tape[k], f'{tape["day"]} {k} mismatch')
    require(len(meta['parts']) == len(tape['parts']), 'part count mismatch')
    for part, expected in zip(meta['parts'], tape['parts'], strict=True):
        for k in ('part', 'sha256', 'packets', 'damage'):
            require(part.get(k) == expected.get(k), f'{expected["part"]} {k} mismatch')


def paths(day):
    return OUT / (day + '.frames.gz'), OUT / (day + '.json')


def source(day, rid):
    require(rid.startswith(day + '_') and Path(rid).name == rid, 'invalid native run id')
    run = B / 'sessions' / rid
    return run, run / 'paper' / (day + '.json')


def complete(day, rid, tape):
    out, manifest = paths(day)
    if not (manifest.is_file() and out.is_file()):
        return False
    meta = read(manifest)
    if meta.get('version') != VERSION or meta['run'] != rid:
        return False
    verify(meta, tape)
    require(meta['inputs']['paper'] == sha(source(day, rid)[1]), f'{day} paper changed')
    require(meta['framesSHA256'] == sha(out), f'{day} frame stream changed')
    return True


def process(reader, day, rid, tape, completed, announce):
    run, paper = source(day, rid)
    finished = read(run / 'finished.json')
    require(finished['day'] == day and finished['packets'] == tape['packets'], 'unfinished day')
    start = read(run / 'started.json')
    raw = paper.read_bytes()
    inputs = dict(paper=hashlib.sha256(raw).hexdigest(), reader=sha(READER), extractor=sha(Path(__file__)))
    db = orjson.loads(raw)
    del raw
    require(len(db) == 171 and set(db) == set(start['books']), f'{day} native books changed')
    todo, count, no_trigger = schedule(db)
    del db
    samples = len(todo)
    # The old parser consumes its list in reverse and emits every sample
    # strictly before the *next* record (equal-time packets are included).
    # Its old order export is unused and stays in a disposable directory.
    reader.extract = lambda d: (todo, [], inputs)
    out, manifest = paths(day)
    with tempfile.TemporaryDirectory(dir=OUT, prefix=day + '_') as work:
        reader.F = Path(work)
        announce(completed, f'{day} · {count:,} native trades · {samples:,} quote times')
        reader.day(day, completed, announce)
        stream = reader.F / out.name
        meta = read(reader.F / manifest.name)
        verify(meta, tape)
        require(read(B / 'current.json')['done'].get(day) == rid, 'native attempt changed')
        require(meta['inputs']['paper'] == sha(paper), 'native paper file changed during scan')
        meta.update(run=rid, version=VERSION, books=171, orders=count, missingTrigger=no_trigger,
                    samples=samples, stepNs=STEP, offsetsSeconds=OFFSETS, framesSHA256=sha(stream))
        manifest.unlink(missing_ok=True)
        os.replace(stream, out)
        reader.atomic(manifest, meta)
    print(day, count, 'trades,', samples, 'samples,', meta['packets'], 'packets', flush=True)


def main():
    lane, n = map(int, sys.argv[1:])
    require(0 <= lane < n, 'expected zero-based LANE and positive COUNT')
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    reader = scan_module()
    OUT.mkdir(exist_ok=True)
    tapes = read(B / 'tapes.json')
    dates = sorted(d for d, inv in read(B / 'inventory.json').items() if inv['eligible'])
    require(len(dates) == 46 and set(dates) == set(tapes), 'unexpected date inventory')
    dates = dates[lane::n]
    saved = {}

    def announce(num, text):
        if 'CODEX_ACTIVITY_FILE' in os.environ:
            reader.atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),
                          dict(stage=text, completed=num, total=len(dates)))

    while True:
        if (B / 'stop').exists():
            return 55
        state = read(B / 'current.json')
        done = state['done']
        saved = {d: rid for d, rid in saved.items() if done.get(d) == rid}
        waiting = [d for d in dates if d not in saved]
        if not waiting:
            announce(len(saved), 'Frame hashes and packet manifests verified')
            return 0
        d = next((k for k in waiting if k in done), None)
        if d:
            announce(len(saved), f'{d} · verifying native book ledger')
            if not complete(d, done[d], tapes[d]):
                process(reader, d, done[d], tapes[d], len(saved), announce)
            saved[d] = done[d]
            continue
        if not state.get('running') and not state.get('pending'):
            print('Missing completed native runs', waiting, flush=True)
            announce(len(saved), f'{len(waiting)} dates missing at queue end')
            return 1
        announce(len(saved), f'Waiting for {len(waiting)} native dates')
        time.sleep(8)


if __name__ == '__main__':
    raise SystemExit(main())
