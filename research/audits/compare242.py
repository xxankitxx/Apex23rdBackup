"""Generated Doc 242 trials. Run the Doc 241 drivers with the matching reference."""
import runpy
import sys
from pathlib import Path
from unittest.mock import patch

def retry_progress():
    # Windows may deny replacement while the activity tab is reading the
    # previous file. A status notification cannot invalidate a whole run.
    import observer_pairs235 as pairs
    import time
    publish=pairs.progress
    def safe(*args,**kwargs):
        for _ in range(10):
            try:
                return publish(*args,**kwargs)
            except PermissionError:
                time.sleep(.015)
    pairs.progress=safe


if __name__ == "__main__":
    retry_progress()
    if not __debug__:
        raise SystemExit("Enable assertions")
    command=sys.argv.pop(1)
    if command=="paced":
        from paced241 import trial, ROOT, progress, stats, json, pipe, re
        from observer241 import counters
        class Report:
            @staticmethod
            def search(pattern,errors):
                if pattern.startswith("slowest publication"):
                    reports.extend(s for s in errors.splitlines() if "work over " in s)
                return re.search(pattern,errors)
        baseline=Path(sys.argv[1]).resolve()
        output=Path(sys.argv[2])
        cases=sys.argv[3:] or ["no_tab","wide","ten","eight","size"]
        rows=[]
        total=4*len(cases)
        for case in cases:
            for v in ("before","after","after","before"):
                progress(len(rows),total,case+" · "+v+" · same commit event")
                # Both builds already have the Windows commit event.
                reports=[]
                samples=[]
                with counters(samples,True), patch.object(pipe,"re",Report):
                    r=trial(baseline if v=="before" else ROOT,case,True)
                assert reports
                r.update(work=reports,host=samples)
                rows.append(dict(build=v,**r))
                print(case,v,r["handler_ms"][13],stats(r["handler_ms"][13:33]),flush=True)
                output.write_text(json.dumps(rows,separators=(",",":"))+"\n",encoding="utf8")
        progress(total,total,str(total*49)+" generated states · all account clocks checked")
    else:
        script={"paired":"paired241.py","observer":"observer241.py"}[command]
        # Only change the expected archived proof, never a worker or its output.
        here=Path(__file__).resolve()
        ref=here.parents[2]/"docs/evidence240/ten1.json"
        read=Path.read_bytes
        def use_reference(path):
            return read(ref.parents[1]/"evidence241/ten1.json" if path==ref else path)
        with patch.object(Path,"read_bytes",use_reference):
            runpy.run_path(str(here.with_name(script)),run_name="__main__")
