"""The two daily exports the engine never wrote (2 and 9 November 2026), rebuilt from the day's own saved ledger.

Read only on data/. Writes into the folder given on the command line, never into data/paper.
  py -3.13 rebuild_two_exports.py OUT_FOLDER
The account of each day is the one the engine named in its own event log: c20_9x on 2 November, conductor on 9 November.
The columns are those of the neighbouring day's export, so the file is what the engine would have written that evening."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import csv,io,json,sys
PAPER="D:/ApexOptions/data/paper/"
MISSING={"2026-11-02":("c20_9x","2026-11-03"),"2026-11-09":("conductor","2026-11-11")}   # day: (account, day whose columns are used)


def columns(day):
    with open(PAPER+f"trades_{day}.csv",encoding="utf-8",newline="") as f: return next(csv.reader(f))


def trades(day,book):
    raw=open(PAPER+f"{day}.json","rb").read(); k=raw.find(b'"'+book.encode()+b'": {"name"')
    if k<0: raise SystemExit(f"{book} is not in {day}.json")
    obj,_=json.JSONDecoder().raw_decode(raw[k+len(book)+4:].decode("utf-8")); return obj["trades"]


def text(day,book,cols):
    """Same writer and settings as apex/engine/paper.py write_trades_csv."""
    s=io.StringIO(newline=""); w=csv.DictWriter(s,fieldnames=cols,extrasaction="ignore"); w.writeheader()
    for t in trades(day,book): w.writerow(t)
    return s.getvalue()


if __name__=="__main__":
    out=sys.argv[1]
    if os.path.abspath(out).lower().startswith(os.path.abspath("D:/ApexOptions/data").lower()): raise SystemExit("give a folder outside data/")
    os.makedirs(out,exist_ok=True)
    for day,(book,like) in MISSING.items():
        p=os.path.join(out,f"trades_{day}.csv")
        with open(p,"w",newline="",encoding="utf-8") as f: f.write(text(day,book,columns(like)))
        print("wrote",p)
