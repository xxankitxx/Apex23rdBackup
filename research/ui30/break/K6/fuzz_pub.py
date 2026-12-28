"""K6 part 1: odd shapes. The recorded engine state of one held second and one flat second (24 Dec, 10:00-10:01), then the
position, the last closed trade and the held option's row with one field missing, None, not a number, or a strange word, and
every book of the project as the trade's source. For each: the voice, the remarks and the whole publication are made.
Counts what fails, by step, and above all what ESCAPES publish() (that would freeze the page). TREE = old or new Python.
Usage: fuzz_pub.py TREE TAG   (env K6_OUT)"""
import pathlib, sys
TREE, TAG = sys.argv[1:3]
K6 = pathlib.Path(__file__).resolve().parent
src = (K6 / "pub_time.py").read_text("utf-8")
a = "        PUB.append((now, t1 - t0, c1 - c0, _Tee.n, bool(eng.books[cm.BOOK].pos), one))\n"
assert src.count(a) == 1
src = src.replace(a, a + "        FUZZ(eng, ctx, now, one, cm, config)\n")
b = 'G = {"__name__": "k6", "__file__": str(RIG), "OUT": OUT}'
assert src.count(b) == 1
src = src.replace(b, 'G = {"__name__": "k6", "__file__": str(RIG), "OUT": OUT, "FUZZ": FUZZ}')
import copy, collections, traceback, time
DONE, ESC, STEP, N = {}, collections.Counter(), collections.Counter(), collections.Counter()
EX = {}
def where(tb):
    f = [x for x in traceback.extract_tb(tb) if "apex" in x.filename.replace("\\", "/")]
    return f"{pathlib.Path(f[-1].filename).name}:{f[-1].lineno} {f[-1].name}" if f else "?"
def note(counter, step, what):
    e = sys.exc_info(); k = f"{step} | {type(e[1]).__name__}: {str(e[1])[:80]} | {where(e[2])}"
    counter[k] += 1; EX.setdefault(k, what)
def one_state(eng, ctx, what, held):
    N[held] += 1
    before = dict(G_["FAULTS"])
    for step, fn in (("voice", lambda: eng.voice.view(eng, ctx)), ("remarks", lambda: eng.commentary.update(ctx, eng))):
        try: fn()
        except Exception: note(STEP, step, what)
    try: eng.publish()
    except Exception: note(ESC, "publish", what)
    for k, v in G_["FAULTS"].items():
        if v != before.get(k, 0): STEP["inside publish: " + k] += v - before.get(k, 0); EX.setdefault("inside publish: " + k, what)
BAD = {"None": None, "nan": float("nan"), "word": "?"}
def FUZZ(eng, ctx, now, one, cm, config):
    cb = eng.books[cm.BOOK]; tag = "held" if cb.pos else "flat"
    if not one or DONE.get(tag) or (cb.pos and now - cb.pos["t_in"] < 20): return
    if tag == "flat" and not cb.trades: return
    DONE[tag] = True; t0 = time.time()
    eng.publish_view_cache = None
    pos0, trades0 = cb.pos, list(cb.trades)
    if cb.pos:
        base = dict(cb.pos)
        for k in sorted(base):
            for name, v in list(BAD.items()) + [("missing", ...)]:
                p = copy.deepcopy(base)
                if v is ...: p.pop(k, None)
                else: p[k] = v
                cb.pos = p; one_state(eng, ctx, f"position {k} = {name}", "held")
        for b in list(config.VARIANTS) + ["a_book_nobody_knows", "", None]:
            cb.pos = dict(copy.deepcopy(base), src=b); one_state(eng, ctx, f"position from {b}", "held")
        cb.pos = pos0
        row = ctx["by_key"].get(base["key"])
        if row is not None:
            keep = dict(row)
            for k in sorted(keep):
                for name, v in list(BAD.items())[:2] + [("missing", ...)]:
                    row.clear(); row.update(keep)
                    if v is ...: row.pop(k, None)
                    else: row[k] = v
                    one_state(eng, ctx, f"option row {k} = {name}", "held")
            row.clear(); row.update(keep)
            r = ctx["by_key"].pop(base["key"]); one_state(eng, ctx, "option row not there", "held"); ctx["by_key"][base["key"]] = r
    if cb.trades:
        T = type(cb.trades[-1]); t = dict(cb.trades[-1])
        for k in sorted(t):
            for name, v in list(BAD.items()) + [("missing", ...)]:
                x = copy.deepcopy(t)
                if v is ...: x.pop(k, None)
                else: x[k] = v
                cb.trades[-1] = T(x) if T is not dict else x
                one_state(eng, ctx, f"last trade {k} = {name}", tag)
        cb.trades[:] = trades0
    for k in ("spot", "fut", "vix", "spot_age", "fut_age", "atm", "w0", "pb", "blackout", "domino", "by_id"):
        if k in ctx:
            v0 = ctx[k]
            for name, v in (("None", None), ("missing", ...)):
                if v is ...: ctx.pop(k)
                else: ctx[k] = v
                one_state(eng, ctx, f"ctx {k} = {name}", tag)
                ctx[k] = v0
    print(f"{TAG} {tag}: {N[tag]} odd states in {time.time()-t0:.0f} s", flush=True)
sys.argv = [str(K6 / "pub_time.py"), TREE, TAG] + (sys.argv[3:5] if len(sys.argv) > 4 else ["10:00:00", "10:00:45"])
G_ = {"__name__": "k6f", "__file__": str(K6 / "pub_time.py"), "FUZZ": FUZZ}
class _G(dict): pass
code = src.replace('exec(compile(src, str(RIG), "exec"), G)', 'SET(G); exec(compile(src, str(RIG), "exec"), G)')
G_["SET"] = lambda g: G_.__setitem__("_inner", g)
G_["FAULTS"] = collections.Counter()
class Live(collections.abc.Mapping if hasattr(collections, "abc") else object): pass
code = code.replace("FAULTS[k] = FAULTS.get(k, 0) + 1", "FAULTS[k] = FAULTS.get(k, 0) + 1; OUTER[k] += 1")
code = code.replace('"FUZZ": FUZZ}', '"FUZZ": FUZZ, "OUTER": FAULTS}')
exec(compile(code, "pub_time.py", "exec"), G_)
print(f"\n{TAG}: odd states {dict(N)}; ESCAPED publish(): {sum(ESC.values())}")
for k, v in ESC.most_common(40): print(f"   {v:4d}  {k}   e.g. {EX[k]}")
print(f"{TAG}: caught inside a guarded step: {sum(STEP.values())}")
for k, v in STEP.most_common(60): print(f"   {v:4d}  {k}   e.g. {EX[k]}")
