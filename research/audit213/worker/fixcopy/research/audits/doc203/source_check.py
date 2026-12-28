"""Reconcile coverage before tabulation. A non-existent source book is never a flat zero-profit day."""
from pricing import *
from frames import sources
import psutil
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
def main():
    cover={}
    days=sorted(d for d,v in read(B/'inventory.json').items()if v['eligible'])
    for i,d in enumerate(days,1):
        cover[d]={}
        for name,path in sources(d):
            x=orjson.loads(path.read_bytes())
            books={}
            for k,b in x.items():
                if not isinstance(b,dict) or 'trades' not in b:continue
                tr=b['trades']; bad=[t for t in tr if t.get('adjustment') or not t.get('t_in') or not t.get('t_out') or t['t_in']>t['t_out']or not t.get('key','').startswith('NIFTY|OPT|')]
                books[k]=[len(tr),len(bad),bool(b.get('pos'))]
            cover[d][name]=dict(books=books,missing=[k for k in FOUR if k not in books],
                                  issues=[k for k in FOUR if k in books and any(books[k][1:])])
            del x
        if os.environ.get('CODEX_ACTIVITY_FILE'):atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=i,total=len(days),stage=d+' · source availability and incomplete orders'))
    atomic(B/'coverage.json',cover)
    for src in SOURCES:
        print(src, sum(src in x for x in cover.values()),'dates',Counter(tuple(x[src]['missing'])for x in cover.values() if src in x),Counter(tuple(x[src]['issues'])for x in cover.values() if src in x))
if __name__=='__main__':main()
