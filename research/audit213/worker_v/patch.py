from pathlib import Path
D=Path(__file__).parent/"copy/research/audits/doc210"
def sub(f,*prs):
    p=D/f; s=p.read_bytes().decode()
    for a,b in prs:
        assert s.count(a)==1,(f,s.count(a),a); s=s.replace(a,b)
    p.write_bytes(s.encode())
sub("live_bridge.py",("        if started >= self.check_at:\n","        beat = get(self.buf, HEART)\n        if started >= self.check_at:\n"),
 ("(get(self.buf, HEART) or self.birth) > 12_000_000_000:","(beat or self.birth) > (12_000_000_000 if beat else 90_000_000_000):"),
 ("        elif not self.paused:\n","        elif not self.paused and beat:\n            # Nothing is queued while the worker is still loading: its first frame carries the whole state.\n"))
sub("live_worker.py",("from datetime import datetime\n",""),
 ("""    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(data)
    for attempt in range(6):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 5:
                raise
            time.sleep(.015)
""","""    from apex import fsutil  # only after serve() has redirected APEX_DATA
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(data)
    return fsutil.replace(str(tmp), str(path), budget_s=fsutil.DEFAULT_BUDGET_S, must=False)
"""),
 ("""        save(f"{type(exc).__name__} · {exc}")
        raise
""","""        save(f"{type(exc).__name__} · {exc}")
        raise
    finally:
        shutil.rmtree(private, ignore_errors=True)  # private settings folder, not a record
"""))
