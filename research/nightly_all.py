"""One nightly runner for ApexOptions (12 Nov 2026; docs/53). Called by research/forecast_lab/nightly_today.py.

  - One run at a time: an OS lock on data/nightly.lock (the OS frees it if the process dies).
  - Refuses 09:00-15:45 on trading days unless --force, and a catch-up stops before the next day once that time is
    reached (the remaining days go to missed_days for the next run).
  - Never collides with a replay or the live Forecast Lab: while a replay manifest says "running" (and its folder
    changed in the last 45 minutes) or data/forecast_lab/live.lock is held, it waits, checking every 5 minutes, up
    to --max-wait-min (default 240); then it records "skipped: replay running". The same check runs before each step.
  - One thread, below-normal priority, a time limit on every step; it logs a planned end time from the last run.
  - Steps, in order, for each day to catch up (research/forecast_lab/nightly_today.missing_days), each skipped when
    its script is absent:
      1 lab             research/forecast_lab/nightly.py <day>          (the Forecast Lab nightly, rule PR-003)
      2 hazard          research/predict/nightly_hazard.py <day>
      3 label_parity    research/predict/label_parity.py <day>          (needs data/paper/forecasts_<day>.jsonl)
        lab_parity      research/forecast_lab/decision_card.py --parity <day>
      4 standard        research/conductor/standard_nightly.py <day>
      5 reprice         research/forecast_lab/reprice_study.py <day>
        straddle_clock  research/forecast_lab/straddle_clock.py <day>
      6 replay_parity   research/conductor/parity.py <day>              (only with the owner's standing OK)
    A failed lab step stops the catch-up (the days must be learned in order); the next run starts from that day.
  - A run that dies half way (the laptop is shut) leaves its unreached steps in pending_steps; the next run does those
    steps, and only those, for that day before its own. A night with nothing to do (a holiday) or refused in market
    hours keeps the last real run's day and steps in the status file and only says when it looked ("checked").
  - Writes data/nightly_status.json {day, steps, missed_days, end_t, ...}; the Forecast Lab header shows it.
The owner's standing OK lives in data/nightly_owner_ok.json, e.g. {"online_walks": true, "replay_parity": true}.

  py -3.13 research/nightly_all.py [--force] [--max-wait-min N] [--day YYYY-MM-DD]"""
import glob, json, os, subprocess, sys, time
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, 'forecast_lab'))
DATA = os.environ.get('APEX_DATA') or os.path.join(ROOT, 'data')
IST = timezone(timedelta(hours=5, minutes=30))
LOCK_AT = 1 << 20
POLL_S = 300
REPLAY_FRESH_S = 45 * 60
MARKET = ('09:00', '15:45')
NOT_REACHED = dict(status='pending', why='the run stopped before this step')
DEFAULT_SECS = dict(lab=900, hazard=1200, label_parity=300, lab_parity=300, standard=900, reprice=600,
                    straddle_clock=300, prob_record=120, win_chance=120, noise_band=120, fall_levels=60, side_now=180, conditions=180, avwap=240, replay_parity=3600)

# name, script (repo-relative), extra args before the day, time limit (s), files that must exist ({day}), owner OK key
STEPS = (
    ('lab', 'research/forecast_lab/nightly.py', (), 3 * 3600, (), None),
    ('hazard', 'research/predict/nightly_hazard.py', (), 3600, (), None),
    ('label_parity', 'research/predict/label_parity.py', (), 1800, ('data/paper/forecasts_{day}.jsonl', 'data/paper/outcomes_{day}.jsonl'), None),
    ('lab_parity', 'research/forecast_lab/decision_card.py', ('--parity',), 1800, (), None),
    ('standard', 'research/conductor/standard_nightly.py', (), 3600, (), None),
    ('reprice', 'research/forecast_lab/reprice_study.py', ('--out', 'data/forecast_lab/reprice_days/{day}.json', '--days'), 1800, (), None),
    ('straddle_clock', 'research/forecast_lab/straddle_clock.py', ('--out', 'data/forecast_lab/straddle_days/{day}.json', '--days'), 1800, (), None),
    ('prob_record', 'research/conductor/prob_record.py', (), 900, (), None),
    ('win_chance', 'research/conductor/win_chance.py', (), 900, (), None),    # 12 Dec: the held trade's win chance and its walk-forward proof (docs/130)
    ('noise_band', 'research/conductor/noise_band.py', (), 900, (), None),   # 2 Dec: tomorrow's band for the noise_brk shadow
    ('side_now', 'research/conductor/side_now.py', (), 900, (), None),       # 2 Dec: the counted record of the "which side now" card
    ('conditions', 'research/conductor/conditions.py', (), 900, (), None),   # 3 Dec: the counted record of the held trade's conditions line
    ('avwap', 'research/conductor/avwap.py', (), 900, (), None),   # 5 Dec: the future's minute bars and the AVWAP card's counted record
    ('opt_extract', 'research/itm5dec/extract.py', (), 900, (), None),        # 6 Dec: the day's option ticks (OI, traded and resting quantities) for the indicator study
    ('overnight_credit', 'research/conductor/overnight_credit.py', (), 600, (), None),  # 31 Dec: the one overnight rule of docs/248, on paper (needs opt_extract)
    ('leads_1jan', 'research/box1jan/count_leads.py', (), 600, (), None),  # 1 Jan: the two leads on when the live books fail, counted on new days only
    ('fall_levels', 'research/conductor/fall_levels.py', (), 900, ('research/itm5dec/out/opt_{day}.npz',), None),  # 16 Dec: tomorrow's fall tops for the mem_brk shadow (needs opt_extract)
    ('indicators', 'research/indicators/study.py', (), 1800, (), None),       # 6 Dec: the counted record beside every indicator turn and setup on the dashboard
    ('spot_extract', 'research/reprice7dec/extract_spot.py', (), 900, (), None),     # 7 Dec: the index print per second
    ('premium_hold', 'research/reprice7dec/study.py', (), 1800, (), None),          # ... and the premium-held-up record
    ('premium_pcr', 'research/reprice7dec/pcr.py', (), 900, (), None),                # ... with the put-call ratio beside it
    ('premium_sat', 'research/reprice7dec/sat.py', (), 900, (), None),                # ... and the same event while the index sits
    ('premium_grid', 'research/reprice7dec/grid_build.py', (), 1200, (), None),       # ... every candidate minute with its context
    ('premium_prob', 'research/reprice7dec/prob_fit.py', (), 1200, (), None),         # ... and the checked win-chance model for the cards
    ('replay_parity', 'research/conductor/parity.py', (), 3 * 3600, (), 'replay_parity'),
)


def now_ist():
    return datetime.now(IST)


def say(msg):
    print(now_ist().strftime('%H:%M:%S ') + str(msg), flush=True)


def write_json(path, obj):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    tmp = f'{path}.tmp{os.getpid()}'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def read_json(path):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as e:
        say(f'WARNING: {path} unreadable ({type(e).__name__}); treated as missing')
        return None


# ── locks ───────────────────────────────────────────────────────────────────────────────────────────────────────
def _lock_byte(fd, take):
    os.lseek(fd, LOCK_AT, os.SEEK_SET)
    if sys.platform == 'win32':
        import msvcrt
        msvcrt.locking(fd, msvcrt.LK_NBLCK if take else msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(fd, (fcntl.LOCK_EX | fcntl.LOCK_NB) if take else fcntl.LOCK_UN)


class Lock:
    """An OS lock held for the life of the process; a dead process leaves no stale lock."""

    def __init__(self, path):
        self.path, self.fd = path, None

    def acquire(self):
        os.makedirs(os.path.dirname(self.path) or '.', exist_ok=True)
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            _lock_byte(fd, True)
        except OSError:
            os.close(fd)
            return False
        os.lseek(fd, 0, os.SEEK_SET)
        os.ftruncate(fd, 0)
        os.write(fd, json.dumps(dict(pid=os.getpid(), started=now_ist().strftime('%Y-%m-%d %H:%M:%S'))).encode())
        self.fd = fd
        return True

    def release(self):
        if self.fd is None:
            return
        try:
            _lock_byte(self.fd, False)
        except OSError as e:
            say(f'lock release: {e}')
        os.close(self.fd)
        self.fd = None


def lock_held(path):
    """Is another process holding this OS lock? (probe: take and release at once)."""
    if not os.path.exists(path):
        return False
    try:
        fd = os.open(path, os.O_RDWR)
    except OSError:
        return False
    try:
        _lock_byte(fd, True)
    except OSError:
        os.close(fd)
        return True
    try:
        _lock_byte(fd, False)
    except OSError as e:
        say(f'probe release of {path}: {e}')
    os.close(fd)
    return False


# ── what else is running ────────────────────────────────────────────────────────────────────────────────────────
def running_replays(batch=None, now=None, fresh_s=REPLAY_FRESH_S):
    """Replay runs whose manifest says running and whose folder changed recently (a crashed run's stale manifest
    is ignored and named)."""
    batch = batch or os.path.join(ROOT, 'data', 'replay', 'batch')
    now = time.time() if now is None else now
    live, stale = [], []
    manifests = glob.glob(os.path.join(batch, '*', 'manifest.json'))
    for name in ('doc150', 'doc151', 'doc156'):
        manifests.extend(glob.glob(os.path.join(batch, name, '*_*', 'run.json')))
    for mp in manifests:
        m = read_json(mp)
        if not isinstance(m, dict) or m.get('status') != 'running':
            continue
        run = os.path.dirname(mp)
        newest = 0.0
        for p in [mp] + [q for pat in ('*.out', '*.json', os.path.join('logs', '*'), os.path.join('paper', '*'),
                                       os.path.join('learning', '*')) for q in glob.glob(os.path.join(run, pat))]:
            try:
                newest = max(newest, os.path.getmtime(p))
            except OSError:
                pass
        (live if now - newest <= fresh_s else stale).append(os.path.basename(run))
    return sorted(live), sorted(stale)


def busy(data=None, batch=None, now=None):
    """Why the machine is not free for the nightly, or None."""
    if lock_held(os.path.join(data or DATA, 'summit_comparison.lock')):
        return 'replay running: Summit comparison or verification'
    live, _ = running_replays(batch, now)
    if live:
        return 'replay running: ' + ', '.join(live)
    if lock_held(os.path.join(data or DATA, 'forecast_lab', 'live.lock')):
        return 'the live Forecast Lab is running'
    return None


def wait_quiet(check, max_wait_s, poll_s=POLL_S, sleep=time.sleep, clock=time.time):
    """(ok, why): waits while check() names a reason, up to max_wait_s."""
    t0 = clock()
    why = check()
    while why:
        if clock() - t0 + poll_s > max_wait_s:
            return False, why
        say(f'waiting: {why}; next check in {poll_s // 60} min')
        sleep(poll_s)
        why = check()
    return True, None


def is_trading_day(d):
    try:
        sys.path.insert(0, ROOT)
        from apex import config as C
        return C.is_trading_day(d)
    except Exception as e:                         # reported: then weekdays count as trading days (the safe side)
        say(f'WARNING: holiday calendar not read ({type(e).__name__}: {e}); weekdays treated as trading days')
        return d.weekday() < 5


def market_hours(now):
    return is_trading_day(now.date()) and MARKET[0] <= now.strftime('%H:%M') < MARKET[1]


def below_normal():
    if sys.platform != 'win32':
        try:
            os.nice(5)
        except OSError as e:
            say(f'priority unchanged: {e}')
        return
    try:
        import ctypes
        k = ctypes.windll.kernel32
        if not k.SetPriorityClass(ctypes.c_void_p(-1), 0x4000):  # 64-bit Windows pseudo-handle
            say('priority unchanged: SetPriorityClass refused')
    except (OSError, AttributeError) as e:
        say(f'priority unchanged: {e}')


# ── the run ─────────────────────────────────────────────────────────────────────────────────────────────────────
def planned_secs(prev, names, n_days):
    hist = ((prev or {}).get('history') or {}) if isinstance(prev, dict) else {}
    return sum(float(hist.get(n, DEFAULT_SECS.get(n, 600))) for n in names) * max(n_days, 1)


def run_step(name, script, extra, day, limit, root=ROOT, env=None, runner=subprocess.run):
    path = os.path.join(root, script)
    t0 = time.time()
    try:
        r = runner([sys.executable, path, *(s.format(day=day) for s in extra), day], cwd=root, env=env, timeout=limit)
    except subprocess.TimeoutExpired:
        return dict(status='fail', secs=round(time.time() - t0, 1), why=f'time limit {limit} s reached')
    secs = round(time.time() - t0, 1)
    if r.returncode != 0:
        return dict(status='fail', secs=secs, why=f'exit code {r.returncode}')
    return dict(status='ok', secs=secs, why=None)


def main(argv=None, now=None, data=None, root=ROOT, sleep=time.sleep, runner=subprocess.run, days=None, ticks=None,
         clock=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    data = data or DATA
    if clock is None:                              # a fixed start time (tests) keeps the per-day check at that time
        clock = (lambda: now) if now is not None else now_ist
    now = now or now_ist()
    force = '--force' in argv
    max_wait = int(argv[argv.index('--max-wait-min') + 1]) * 60 if '--max-wait-min' in argv else 240 * 60
    status_p = os.path.join(data, 'nightly_status.json')
    prev = read_json(status_p)
    st = dict(day=now.strftime('%Y-%m-%d'), started=now.strftime('%Y-%m-%d %H:%M:%S'), steps={}, missed_days=[],
              processed_days=[], outcome='running', end_t=None, notes=[],
              history=(prev or {}).get('history', {}) if isinstance(prev, dict) else {},
              pending_steps=dict((prev or {}).get('pending_steps') or {}))
    # Learning's decision ledger does not imply ancillary steps succeeded. Retain
    # failed steps across restarts, including statuses written by older runners.
    for key, value in (prev or {}).get('steps', {}).items():
        if value.get('status') == 'fail':
            st['pending_steps'][key] = value

    def keep_last_run():
        """Nothing ran: the file still shows the last night that did, not an empty record under today's date."""
        if isinstance(prev, dict) and prev.get('steps'):
            for k in ('day', 'steps', 'processed_days', 'missed_days'):
                st[k] = prev.get(k, st[k])
        st['checked'] = now.strftime('%Y-%m-%d %H:%M:%S')

    def save(outcome=None):
        if outcome:
            st['outcome'] = outcome
            st['end_t'] = now_ist().strftime('%Y-%m-%d %H:%M:%S')
        write_json(status_p, st)
    lock = Lock(os.path.join(data, 'nightly.lock'))
    if not lock.acquire():
        say('another nightly run holds data/nightly.lock: nothing done')
        return 0
    try:
        if market_hours(now) and not force:
            say('refused: market hours (09:00-15:45 on a trading day); use --force to run anyway')
            keep_last_run()
            save('refused: market hours')
            return 0
        os.environ['OMP_NUM_THREADS'] = '1'
        os.environ['OPENBLAS_NUM_THREADS'] = '1'
        env = dict(os.environ, PYTHONIOENCODING='utf-8')
        below_normal()
        ok, why = wait_quiet(lambda: busy(data, os.path.join(root, 'data', 'replay', 'batch')), max_wait, sleep=sleep)
        if not ok:
            say(f'skipped: {why}')
            save('skipped: ' + why)
            return 0
        only = {}                                  # an earlier day back only for its unfinished steps: {day: step names}
        if days is None:
            import nightly_today as NT
            lab_dir = os.path.join(data, 'forecast_lab')
            if '--day' in argv:
                days, notes = [argv[argv.index('--day') + 1]], []
            else:
                days, notes = NT.missing_days(lab_dir, ticks=ticks or NT.TICKS, now=now)
                retries = [key.split(' ')[0] for key in st['pending_steps']]
                today = now.strftime('%Y-%m-%d')    # today's own unfinished steps too, once its tape is complete
                back = {d for d in retries if d < today or (d == today and now.strftime('%H:%M') >= NT.TODAY_AFTER)} - set(days)
                only = {d: {k.split(' ', 1)[1] for k in st['pending_steps'] if k.startswith(d + ' ')} for d in back}
                days = sorted(set(days) | back)
            st['notes'] += notes
        ok_owner = read_json(os.path.join(data, 'nightly_owner_ok.json')) or {}
        names = [s[0] for s in STEPS if os.path.exists(os.path.join(root, s[1])) and (s[5] is None or ok_owner.get(s[5]))]
        plan = planned_secs(prev, names, len(days))
        st['planned_end'] = (now_ist() + timedelta(seconds=plan)).strftime('%Y-%m-%d %H:%M:%S')
        say(f"days to run: {', '.join(days) or 'none'}; steps: {', '.join(names) or 'none'}; planned end {st['planned_end']}")
        for n in st['notes']:
            say(n)
        if not days:
            keep_last_run()
            save('ok: nothing to do')
            return 0
        save()
        failed = False
        for i, day in enumerate(days):
            if failed:
                st['missed_days'].append(day)
                continue
            steps = [s for s in STEPS if day not in only or s[0] in only[day]]
            for s in steps:                        # written before the work starts: what a killed run leaves behind
                if s[0] in names:
                    st['pending_steps'].setdefault(f'{day} {s[0]}', dict(NOT_REACHED))
            save()
            for name, script, extra, limit, needs, ok_key in steps:
                key = f'{day} {name}'
                if not os.path.exists(os.path.join(root, script)):
                    st['steps'][key] = dict(status='skip', secs=0, why=f'{script} not present')
                    continue
                if ok_key and not ok_owner.get(ok_key):
                    st['steps'][key] = dict(status='skip', secs=0, why=f'needs the owner\'s standing OK ("{ok_key}")')
                    continue
                miss = [n.format(day=day) for n in needs if not os.path.exists(os.path.join(root, n.format(day=day)))]
                if miss:
                    st['steps'][key] = dict(status='skip', secs=0, why='input missing: ' + ', '.join(miss))
                    continue
                q, qwhy = wait_quiet(lambda: busy(data, os.path.join(root, 'data', 'replay', 'batch')), max_wait, sleep=sleep)
                if not q:
                    st['steps'][key] = dict(status='skip', secs=0, why=qwhy)
                    st['pending_steps'][key] = dict(status='pending', why=qwhy)      # the next run takes it up
                    if name == 'lab':
                        failed = True
                        break
                    continue
                # Check each stage after any wait. A single day can span the opening.
                if not force and market_hours(clock()):
                    st['notes'].append(f'market hours began: {day} and later days left for the next run')
                    say(st['notes'][-1])
                    st['steps'][key] = dict(status='skip', secs=0, why='market hours after wait')
                    for pending, script_name, _, _, _, owner_key in steps:
                        if pending == name or f'{day} {pending}' not in st['steps']:
                            if os.path.exists(os.path.join(root, script_name)) and (not owner_key or ok_owner.get(owner_key)):
                                st['pending_steps'][f'{day} {pending}'] = dict(status='pending', why='market hours')
                    failed = True
                    break
                say(f'step {name} for {day}')
                res = run_step(name, script, extra, day, limit, root, env, runner)
                st['steps'][key] = res
                if res['status'] == 'ok':
                    st['history'][name] = res['secs']
                    st['pending_steps'].pop(key, None)
                elif res['status'] == 'fail':
                    st['pending_steps'][key] = res
                say(f"step {name} for {day}: {res['status']}" + (f" ({res['why']})" if res['why'] else '') + f", {res['secs']} s")
                save()
                if name == 'lab' and res['status'] != 'ok':
                    failed = True
                    break
            for key in [k for k, v in st['pending_steps'].items() if k.startswith(day + ' ') and v == NOT_REACHED and k in st['steps']]:
                st['pending_steps'].pop(key)       # this run dealt with it. A step after a failed Lab was not reached: it stays
            if failed:
                st['missed_days'].append(day)
            else:
                st['processed_days'].append(day)
        fails = [k for k, v in st['steps'].items() if v['status'] == 'fail']
        save('ok' if not fails and not st['missed_days'] and not st['pending_steps'] else ('failed: ' + ', '.join(fails) if fails else 'incomplete'))
        return 1 if fails else 0
    finally:
        lock.release()


if __name__ == '__main__':
    sys.exit(main())
