"""Run the frozen four books first and observe their source signals in private accounts."""
import json
import os
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2] / "data/replay/batch/doc151"
CODE = BASE / "code"
sys.path.insert(0, str(CODE))
import worker

FIELDS = ("src key trigger_t time_in time_out t_in t_out qty lots entry entry_bid entry_ask "
          "exit exit_bid exit_ask exit_quote_age pnl_rs capital_after ret_pct reason "
          "peak_pts worst_pts peak_bid trade_age_in adjustment why study156 exception156").split()
MATCH = "src key t_in t_out qty entry exit pnl_rs capital_after reason".split()


def extract(book):
    return [{k:t[k] for k in FIELDS if k in t} for t in book.trades]


def match(trades):
    return [tuple(t.get(k) for k in MATCH) for t in trades]


def snapshot(ctx, name, trade, kind):
    key = trade["key"]
    ev = dict(t=ctx["now_s"], book=name, kind=kind, tin=trade["t_in"], key=key)
    o = ctx["by_key"].get(key)
    if not o or o.get("id") is None:
        return dict(ev, error="missing option")
    s = ctx["_m"].snap
    j = o["id"]
    p, q = ("apx", "aq") if kind=="buy" else ("bpx", "bq")
    levels = [[float(a),int(b)] for a,b in zip(s[p][j],s[q][j]) if a>0 and b>0]
    return dict(ev, bid=o.get("bid"), ask=o.get("ask"), age=o.get("age"), levels=levels,
                quote_ns=int(s["recv_ns"][j]), depth_ns=int(s["depth_ns"][j]))


class Study:
    def __init__(self):
        self.accounts = {}
        self.evidence = []
        self.failure = None
        self.steps = 0

    def start(self, eng, day):
        from policy import Candidate, VARIANTS
        from apex.engine import paper
        assert not self.accounts and "summit_turn" in eng.books
        primary = eng.conductor
        self.primary = eng.books["conductor"]
        def structure(c):
            return ([{k:v for k,v in m.items() if k!="note"} for m in c.members], c.guards, c.regime_mode)
        for label,flags in VARIANTS.items():
            name = "d156_"+label
            assert name not in eng.books
            c = Candidate(day,list(primary.order),name,flags)
            assert structure(c)==structure(primary), label
            b = paper.Book(name,dict(self.primary.p),day)
            assert not b.pos and not b.trades and b.capital==self.primary.capital==100000
            self.accounts[label] = c,b

    def step(self, eng, ctx):
        self.steps += 1
        for label,(c,b) in self.accounts.items():
            pos, n = b.pos, len(b.trades)
            c.step(b,eng.books,ctx)
            if len(b.trades)>n:
                assert len(b.trades)==n+1
                self.evidence.append(snapshot(ctx,label,b.trades[-1],"sell"))
            if b.pos and b.pos is not pos:
                self.evidence.append(snapshot(ctx,label,b.pos,"buy"))

    def result(self, run, day):
        if self.failure:
            raise RuntimeError(self.failure)
        assert self.accounts and self.steps>0
        assert match(extract(self.primary))==match(extract(self.accounts["reference"][1]))
        assert self.primary.capital==self.accounts["reference"][1].capital
        records = {}
        for label,(c,b) in self.accounts.items():
            if c.faults:
                raise RuntimeError((label,c.faults))
            records[label] = dict(balance=b.capital, open=bool(b.pos), trades=extract(b),
                                  flags=c.flags, events=c.audit)
        sub = run/"checks156"
        sub.mkdir(exist_ok=True)
        with (sub/"depth.jsonl").open("w",encoding="utf8") as fp:
            for e in self.evidence:
                fp.write(json.dumps(e,default=float)+"\n")
        meta = json.loads((run/"run.json").read_bytes())
        worker.write(sub/"run.json",dict(parts=meta["parts"]))
        return dict(day=day,steps=self.steps,accounts=records,source=worker.sha(run/"run.json"),
                    depth=worker.sha(sub/"depth.jsonl"),files=signatures())


def signatures():
    return {f:worker.sha(HERE/f) for f in ("policy.py","worker156.py")}


def attach(study):
    from apex import engine_main as em
    start, step = em.Engine._start_day, em.Engine._conductor_step

    def begin(self, d):
        start(self,d)
        try:
            study.start(self,d)
        except Exception:
            study.failure = traceback.format_exc()
            print(study.failure,flush=True)

    def advance(self, ctx):
        result = step(self,ctx)
        if not study.failure:
            try:
                study.step(self,ctx)
            except Exception:
                study.failure = traceback.format_exc()
                print(study.failure,flush=True)
        return result

    em.Engine._start_day = begin
    em.Engine._conductor_step = advance


def main():
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert Path(worker.__file__).resolve()==CODE/"worker.py"
    run = Path(sys.argv[1]).resolve()
    assert run.parent in (BASE,BASE.parent/"doc156")
    study = Study()
    original = worker.install
    before = signatures()
    def install(folder,day):
        state = original(folder,day)
        attach(study)
        return state
    worker.install = install
    worker.main()
    try:
        assert signatures()==before
        worker.write(run/"d156.json",study.result(run,sys.argv[2]))
    except Exception:
        worker.write(run/"failure156.json",dict(error=traceback.format_exc()))
        raise


if __name__=="__main__":
    main()
