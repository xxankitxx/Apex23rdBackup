"""Serial launch under Doc 151's existing driver lock. No live engine imports."""
import importlib.util
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"doc151"))
import run
BASE = run.BASE.parent/"doc156"


def signatures():
    return {k:run.sha(HERE/k) for k in ("policy.py","worker156.py")}


def prepare():
    BASE.mkdir(parents=True,exist_ok=True)
    f = BASE/"study.json"
    expected = dict(engine=run.sha(run.BASE/"frozen.json"),files=signatures())
    if not f.exists():
        run.write(f,expected)
    if run.score.data(f)!=expected:
        raise RuntimeError("Doc 156 sources changed. Keep versions separate.")


def completed(day):
    selected = []
    for root in (run.BASE,BASE):
        for folder in root.glob(day+"_*"):
            evidence=folder/"d156.json"
            if evidence.exists():
                if run.score.data(evidence)["files"]!=signatures():
                    raise RuntimeError("Version mismatch "+str(folder))
                selected.append(folder)
    if len(selected)>1:
        raise RuntimeError("Multiple results for "+day)
    return selected[0] if selected else None


def launch(day, root, spawn=None):
    # Reuse the immutable seed and environment code. A second physical pass is
    # needed only where a four-account pass already finished without Doc 156.
    import history
    class Launcher(history.Launcher):
        @staticmethod
        def Popen(argv,**kw):
            assert Path(argv[2])==run.batch.CODE/"worker.py"
            argv[2]=str(HERE/"worker156.py")
            return (spawn or history.HistoryChild)(argv,**kw)

    spec=importlib.util.spec_from_file_location("queue156",run.batch.__file__)
    task=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(task)
    task.BASE,task.CODE,task.SEED=root,run.batch.CODE,run.batch.SEED
    task.log,task.subprocess=run.batch.log,Launcher
    run.batch.log("Doc 156 "+day+" with "+str(root.name))
    task.task(day)


def engine(day, spawn=None):
    folder=completed(day)
    if not folder:
        root = BASE if day in run.score.run_paths()[1] else run.BASE
        # A completed frozen engine can predate the add-on bundle. The frozen
        # launcher skips completed dates. Never retry a no-op or delete evidence.
        if root == BASE:
            for p in BASE.glob(day + "_*/run.json"):
                if run.score.data(p).get("status") == "complete":
                    raise RuntimeError(f"Missing add-on result after engine completion at {p.parent}. "
                                       "Preserve the partial attempt and use a separate reviewed generation.")
        launch(day, root, spawn)
        folder=completed(day)
    if not folder:
        raise RuntimeError("Missing Doc 156 result "+day)
    return folder


def process(day):
    import results156
    prepare()
    try:
        folder=engine(day)
        run.bookcheck.collect(folder/"checks156",day)
        results156.publish()
    except Exception:
        run.batch.log("Doc 156 problem "+day+"\n"+traceback.format_exc())
        raise


def needs_work(day):
    folder=completed(day)
    return not folder or not (folder/"checks156/bookcheck.json").is_file()


def finalize():
    import results156
    results156.publish(final=True)
