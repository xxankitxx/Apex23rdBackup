"""T4: can the engine's import be resolved with and without the work folder? find_spec only; live_bridge itself is not run."""
import importlib, importlib.util, sys, os, tempfile
ROOT = os.path.abspath(sys.argv[1])
NAME = "research.audits.doc210.live_bridge"

def attempt(label, root):
    for k in [k for k in sys.modules if k == "research" or k.startswith("research.")]:
        del sys.modules[k]
    importlib.invalidate_caches()
    sys.path.insert(0, root)
    try:
        spec = importlib.util.find_spec(NAME)
        if spec is None:
            raise ModuleNotFoundError(f"No module named '{NAME}'")
        print(f"{label}: found {os.path.relpath(spec.origin, ROOT)}")
    except Exception as exc:   # the engine's own wording, engine_main.py:4392
        print(f"{label}: SHADOW 24 unavailable, primary engine continues: {type(exc).__name__}: {exc}")
    finally:
        sys.path.remove(root)

sys.dont_write_bytecode = True
attempt("project folder as it is", ROOT)
with tempfile.TemporaryDirectory() as empty:          # a tree where research/audits/doc210 has been tidied away
    os.makedirs(os.path.join(empty, "research", "audits"))
    attempt("same tree without research/audits/doc210", empty)
