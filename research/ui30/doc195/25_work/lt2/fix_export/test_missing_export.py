"""missing_export.patch: a session stopped before the close gets its account export from the next evening run, and nothing else changes.
Runs on a private copy of the data folder (APEX_DATA) made from the real 2 and 9 November files; the live data folder is only read.
  py -3.13 test_missing_export.py            the patched copy (all pass)
  py -3.13 test_missing_export.py before     the unpatched copy (the first test must fail)"""
import sys; sys.path.insert(0,"D:/ApexOptions/research/ui30/doc195/25_work"); import hdr
import os,sys,shutil,csv,json,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); TMP=tempfile.mkdtemp(prefix="apexdata_",dir=HERE)
os.environ.update(APEX_DATA=TMP,APEX_PORT="8925",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
sys.path.insert(0,"D:/ApexOptions"); sys.path.insert(0,os.path.dirname(HERE)); sys.dont_write_bytecode=True
import importlib.util
import apex.engine
from apex import config
import rebuild_two_exports as R
which=sys.argv[1] if len(sys.argv)>1 else "learning_after.py"
sp=importlib.util.spec_from_file_location("apex.engine.learning_copy",os.path.join(HERE,which)); L=importlib.util.module_from_spec(sp); sys.modules[sp.name]=L; sp.loader.exec_module(L)
assert os.path.abspath(config.PAPER_DIR).startswith(os.path.abspath(TMP)) and os.path.abspath(L.DAYS).startswith(os.path.abspath(TMP))
P=config.PAPER_DIR+os.sep


def lay(day,books,log=True):
    raw=open(R.PAPER+f"{day}.json","rb").read(); out={}
    for b in books:
        k=raw.find(b'"'+b.encode()+b'": {"name"'); out[b],_=json.JSONDecoder().raw_decode(raw[k+len(b)+4:].decode("utf-8"))
    json.dump(out,open(P+f"{day}.json","w",encoding="utf-8"))
    if log: shutil.copy(R.PAPER+f"events_{day}.jsonl",P+f"events_{day}.jsonl")


def clear():
    for f in os.listdir(P): os.remove(P+f)
    if os.path.exists(L.DAYS): os.remove(L.DAYS)


def read(p):
    with open(p,encoding="utf-8",newline="") as f: return list(csv.DictReader(f))


def test_unfinished_days_get_the_named_accounts_export():
    clear(); lay("2026-11-02",["RAW","c20_9x","c20_9t"]); lay("2026-11-09",["RAW","c20_9e","conductor"])
    done,bad=L.backfill_unrecorded("2026-11-12"); assert (done,bad)==(["2026-11-02","2026-11-09"],[]),(done,bad)
    for day in done:
        got=read(P+f"trades_{day}.csv"); want=read(os.path.join(os.path.dirname(HERE),"missing_exports",f"trades_{day}.csv"))
        assert len(got)==len(want) and all(g[k]==w[k] for g,w in zip(got,want) for k in w)
    assert round(sum(float(r["pnl_rs"]) for r in read(P+"trades_2026-11-09.csv")),2)==59663.5


def test_no_event_log_writes_nothing_and_still_records_the_day():
    clear(); lay("2026-11-09",["RAW","conductor"],log=False)
    assert L.backfill_unrecorded("2026-11-12")==(["2026-11-09"],[]) and not os.path.exists(P+"trades_2026-11-09.csv")


def test_an_export_already_there_is_not_touched():
    clear(); lay("2026-11-09",["RAW","conductor"]); open(P+"trades_2026-11-09.csv","w").write("kept")
    assert L.backfill_unrecorded("2026-11-12")==(["2026-11-09"],[]) and open(P+"trades_2026-11-09.csv").read()=="kept"


def test_a_named_book_missing_from_the_file_writes_nothing():
    clear(); lay("2026-11-09",["RAW","c20_9e"])
    assert L.backfill_unrecorded("2026-11-12")==(["2026-11-09"],[]) and not os.path.exists(P+"trades_2026-11-09.csv")


def test_an_evening_restart_with_another_account_does_not_change_whose_trades_are_written():
    clear(); lay("2026-11-09",["RAW","conductor"])
    with open(P+"events_2026-11-09.jsonl","a",encoding="utf-8") as f: f.write(json.dumps({"t":"18:05:00","k":"SYSTEM","x":"engine start · champion RAW · 2 books"},ensure_ascii=False)+"\n")
    assert L.backfill_unrecorded("2026-11-12")==(["2026-11-09"],[]); got=read(P+"trades_2026-11-09.csv")
    assert round(sum(float(r["pnl_rs"]) for r in got),2)==59663.5,(len(got),"rows of another book")


def test_the_days_record_is_the_same_as_before():
    import importlib
    clear(); lay("2026-11-09",["RAW","conductor"]); L.backfill_unrecorded("2026-11-12"); a=open(L.DAYS,"rb").read()
    s=importlib.util.spec_from_file_location("apex.engine.learning_old",os.path.join(HERE,"learning_before.py")); O=importlib.util.module_from_spec(s); sys.modules[s.name]=O; s.loader.exec_module(O)
    clear(); lay("2026-11-09",["RAW","conductor"]); O.backfill_unrecorded("2026-11-12"); assert open(O.DAYS,"rb").read()==a


if __name__=="__main__":
    bad=0
    try:
        for n,f in list(globals().items()):
            if n.startswith("test_"):
                try: f(); print("passed",n)
                except Exception as e: bad+=1; print("FAILED",n,type(e).__name__,str(e)[:160])
    finally: shutil.rmtree(TMP,ignore_errors=True)
    print(which,"failed",bad); sys.exit(bool(bad))
