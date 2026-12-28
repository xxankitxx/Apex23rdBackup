"""25 Dec, the mender of python: the exact replacements for K6-3 (with P-1, the price that is not trusted), K6-1, K6-2, K1-7 and K6-4.
  py -3.13 mend_py.py <root of a tree> <group> [<group> ...]      groups: words recorder conductor tests
Every `old` must stand exactly once in a file that is byte for byte the state before (before/, sha1 below); the file is
written beside itself and swapped in with apex.fsutil.replace, so it is never half-written. Line endings are kept.
The way back: copy before/<name> over the file."""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions")
from apex import fsutil  # noqa: E402

GROUPS = {
    "words": ["apex/engine/decision_commentary.py"],
    "recorder": ["apex/evidence_recorder.py", "tests/test171_ipc.py", "tests/test_ops169.py"],
    "conductor": ["apex/engine/conductor.py"],
    "tests": ["tests/test_faults_25dec.py"],
}
BEFORE = {"apex/engine/decision_commentary.py": "89dbf3fcb8bf", "apex/evidence_recorder.py": "aa51947a0e3a",
          "apex/engine/conductor.py": "c46b8a750bb3", "tests/test_faults_25dec.py": "8eb45690d888",
          "tests/test171_ipc.py": "7d3c7e48ec07", "tests/test_ops169.py": "6651c76919c2"}

EDITS = {
    # K6-3: from the live fixes the option's own stop, target and lock sell while Nifty's price is old.
    # P-1 (found while mending): an index price the engine does not trust was printed as "9000000000 seconds old"
    "apex/engine/decision_commentary.py": [(
        '''        if _num(age) and age > config.EXIT_FUT_STALE_S:
            out["headline"] = "Nifty's price is old. Only the clock can sell this trade until it returns."
            say.insert(1, f"The last {'Nifty' if p.get('spot_trail') else 'Nifty future'} price is {int(age)} seconds old. "
                          "Until a fresh one comes, no target or stop can sell.")
''',
        '''        if _num(age) and age > config.EXIT_FUT_STALE_S:
            # 25 Dec: from config.LIVE_FIXES_FROM a spot book's own target, stop and lock sell without the index
            # (paper.check_exit, `prem`); only its sales at a Nifty level still wait for a fresh Nifty price.
            day = ctx.get("now_dt")
            own = bool(p.get("spot_trail")) and day is not None and config.live_fixes(day.date().isoformat())
            at_nifty = own and any(x.get("price_basis") == "spot" for x in pair_ladder(ctx, pos, now)[1])
            what = "Nifty" if p.get("spot_trail") else "Nifty future"
            # the engine gives 9e9 for an index price it does not trust (engine_main._spot_age): a state, not an age
            if age > 86400:
                head, back, till = "Nifty's price is not trusted.", "is", f"Until a trusted {what} price comes"
            else:
                head, back = "Nifty's price is old.", "returns"
                till = f"The last {what} price is {int(age)} seconds old. Until a fresh one comes"
            if at_nifty and not stale:
                out["headline"] = head + " The option's own stop still sells this trade."
                say.insert(1, till + ", only a sale at a Nifty level has to wait.")
            elif at_nifty or not own:                 # every sale on price waits, or the option's own price is old too
                out["headline"] = head + f" Only the clock can sell this trade until it {back}."
                say.insert(1, till + ", no target or stop can sell.")
''')],
    # K6-1: a check of Node that failed is asked again.  K6-2: the first write waits for Node to start
    "apex/evidence_recorder.py": [(
        '''    WRITE_LIMIT_S = 8.0
    MIN_NODE = 20
''',
        '''    WRITE_LIMIT_S = 8.0
    # 25 Dec: the first write waits until Node itself has started and reads. Beside heavy jobs that took over 8 s:
    # the observer was stopped and started again and again and never took a publication (K6, 15:19 to 15:41).
    START_LIMIT_S = 45.0
    MIN_NODE = 20
    # 25 Dec: one answer of `node --version` that came after 3 s at a busy start ended the observer for the whole
    # day. Node gets longer to answer, and a check that failed is asked again; a Node that is not there is not.
    NODE_CHECK_S = 15.0
    CHECK_FAILED = "Node.js runtime check failed"
'''), (
        '''    SCRIPT = Path(__file__).with_name("session_evidence.cjs")
''',
        '''    SCRIPT = Path(__file__).with_name("session_evidence.cjs")

    class NotYet(Exception):
        \"\"\"Node gave no answer to its check in time: it is asked again.\"\"\"
'''), (
        '''                [node, "--version"], timeout=3, text=True, env=cls.child_env(),
''',
        '''                [node, "--version"], timeout=cls.NODE_CHECK_S, text=True, env=cls.child_env(),
'''), (
        '''            return None, "Node.js runtime check failed"
''',
        '''            return None, cls.CHECK_FAILED
'''), (
        '''        proc, since = pending
        if now - since < self.WRITE_LIMIT_S or self.worker is not proc or proc.poll() is not None:
            return
''',
        '''        proc, since = pending
        if now - since < self._write_limit() or self.worker is not proc or proc.poll() is not None:
            return
'''), (
        '''    def _retry_wait(self, ran):
''',
        '''    def _write_limit(self):
        """Seconds one write may wait. A worker that has taken nothing yet is still starting (START_LIMIT_S)."""
        return self.WRITE_LIMIT_S if self.sent else self.START_LIMIT_S

    def _retry_wait(self, ran):
'''), (
        '''waited {now - since:.1f} s (limit {self.WRITE_LIMIT_S:.0f} s)")
''',
        '''waited {now - since:.1f} s (limit {self._write_limit():.0f} s)")
'''), (
        '''                if not node:
                    self.status = "unavailable"
                    self.log("evidence", reason + ". No session journal")
''',
        '''                if not node:
                    self.status = "unavailable"
                    if reason == self.CHECK_FAILED:
                        raise self.NotYet(reason)
                    self.log("evidence", reason + ". No session journal")
'''), (
        '''            except Exception as exc:
                code = proc.poll() if proc is not None else None
''',
        '''            except self.NotYet as late:
                self.log("evidence-check", f"{late}. Trying again")
            except Exception as exc:
                code = proc.poll() if proc is not None else None
''')],
    # the two older checks that pinned eight seconds for a worker that had taken nothing yet (K6-2)
    "tests/test171_ipc.py": [(
        '''    recorder.worker = active
    recorder._pending = old, 1.
''',
        '''    recorder.worker = active
    recorder.sent = 1               # 25 Dec (K6-2): eight seconds for a worker that has taken a publication; one that
    recorder._pending = old, 1.     # is still starting gets START_LIMIT_S (tests/test_mend_python_25dec.py)
''')],
    "tests/test_ops169.py": [(
        '''        r._pending = (proc, 1.)
        r._check_pipe(8.)
''',
        '''        r._pending = (proc, 1.)
        r.sent = 1                  # 25 Dec (K6-2): as in tests/test171_ipc.py, a worker that has taken a publication
        r._check_pipe(8.)
''')],
    # K1-7: a signal the account took and then gave up is on the list of signals not taken (the screen's list only)
    "apex/engine/conductor.py": [(
        '''    NOT_TAKEN = ("rule_block", "occupied", "pending")     # log events that are a pool signal the account did not take
''',
        '''    # log events that are a pool signal the account did not take. 25 Dec: also a signal it took and then gave up
    # (no price in time, not affordable); that one used to leave the screen without a line.
    NOT_TAKEN = ("rule_block", "occupied", "pending", "release", "unaffordable")
    # why it was given up (paper.try_fill_entry, _await_fill, _open) in plain words for the list; the first match wins
    GIVEN_UP = (("unaffordable", "the money was not enough for one lot"), ("kill switch", "the kill switch was on"),
                ("data gap", "market data was interrupted"), ("engine", "the engine was too slow to buy in time"),
                ("no print", "no new price came in time"),
                ("restarted", "the engine restarted while it waited for a price"))
'''), (
        '''                why = f"account was buying another signal (of {row.get('by') or 'another book'})"
''',
        '''                why = f"account was buying another signal (of {row.get('by') or 'another book'})"
            elif row.get("event") in ("release", "unaffordable"):
                why = next((plain for mark, plain in self.GIVEN_UP if mark in str(why)), why)
''')],
    # K6-4: config.py imports a neighbour by a relative name, so its copy needs the package's name
    "tests/test_faults_25dec.py": [(
        '''    spec = importlib.util.spec_from_file_location("cfg_as_shipped", config.__file__)
''',
        '''    spec = importlib.util.spec_from_file_location("apex.cfg_as_shipped", config.__file__)
''')],
}


def mend(root, rel):
    path = os.path.join(root, *rel.split("/"))
    raw = open(path, "rb").read()
    sha = hashlib.sha1(raw).hexdigest()[:12]
    if sha != BEFORE[rel]:
        raise SystemExit(f"{rel}: is {sha}, not the state before ({BEFORE[rel]}). Nothing written.")
    text = raw.decode("utf-8")
    crlf = "\r\n" in text
    text = text.replace("\r\n", "\n")
    for old, new in EDITS[rel]:
        if text.count(old) != 1:
            raise SystemExit(f"{rel}: {text.count(old)} times, not once: {old[:70]!r}. Nothing written.")
        text = text.replace(old, new)
    compile(text, path, "exec")                                   # a file that does not parse is never installed
    out = (text.replace("\n", "\r\n") if crlf else text).encode("utf-8")
    tmp = path + ".mend_tmp"
    with open(tmp, "wb") as fh:
        fh.write(out)
    fsutil.replace(tmp, path)
    print(f"{rel}: {len(EDITS[rel])} replacement(s), {sha} -> {hashlib.sha1(out).hexdigest()[:12]}, {'CRLF' if crlf else 'LF'}")


if __name__ == "__main__":
    root, groups = sys.argv[1], sys.argv[2:]
    for g in groups:
        for rel in GROUPS[g]:
            mend(root, rel)
