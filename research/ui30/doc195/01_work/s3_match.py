"""For each day: which ledgers equal the daily export, the commentary's entry cards, and the live account's own journal?"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,json,collections,glob,re
P="D:/ApexOptions/data/paper/"
led=collections.defaultdict(lambda: collections.OrderedDict())
with open("all_trades.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f): led[r["day"]].setdefault(r["book"],[]).append(r)
docidx=collections.defaultdict(list)
with open("D:/ApexOptions/docs/194_DAILY_EXPORT_INDEX_25DEC.csv",encoding="utf-8-sig") as f:
    for r in csv.DictReader(f): docidx[r["session"]].append(r)
out=[]
def f2(x): return round(float(x),2)
for day in sorted(led):
    L=led[day]
    # export
    exp=None
    try:
        with open(P+f"trades_{day}.csv",encoding="utf-8") as f: exp=list(csv.DictReader(f))
    except FileNotFoundError: pass
    sig=lambda t,strike: (t["time_in"],t["time_out"],strike,f2(t["entry"]),f2(t["exit"]),int(float(t["qty"])),f2(t["pnl_rs"]))
    lsig={b:[sig(t,t["key"].split("|")[4]+f2(float(t["key"].split("|")[3])).__str__()) for t in tr] for b,tr in L.items()}
    m_exp=None
    if exp is not None:
        e=[sig(t,t["rr"]+str(f2(t["strike"]))) for t in exp]
        m_exp=[b for b,s in lsig.items() if s==e]
    # commentary
    ids=None
    try:
        ids=[]
        with open(P+f"commentary_{day}.jsonl","rb") as f:
            for line in f:
                if b'"entry_card"' in line[:60] or b'"kind": "entry_card"' in line:
                    j=json.loads(line)
                    if j.get("kind")=="entry_card" and j["trade_id"] not in ids: ids.append(j["trade_id"])
    except FileNotFoundError: ids=None
    m_com=None; sub=None
    if ids is not None:
        rid={b:[round(float(t["t_in"])) for t in tr] for b,tr in L.items()}
        m_com=[b for b,s in rid.items() if s==ids]
        sub=[b for b,s in rid.items() if s!=ids and set(ids)<=set(s)]
        if m_exp:
            s=rid[m_exp[0]]; miss=[x for x in s if x not in ids]; extra=[x for x in ids if x not in s]
        else: miss=extra=None
    # journal
    jr=None
    try:
        jr=[]
        with open(P+f"conductor_{day}.jsonl","rb") as f:
            pend=None
            for line in f:
                if b'"event": "exit"' in line:
                    j=json.loads(line); jr.append((j["time"],j["key"],j["exit"],round(j["pnl_rs"],2),j.get("net_rs"),j.get("capital"),j.get("book")))
    except FileNotFoundError: jr=None
    m_j=None
    if jr is not None:
        js=[(a,b,round(c,2),d) for a,b,c,d,*_ in jr]
        m_j=[b for b,tr in L.items() if [(t["time_out"],t["key"],f2(t["exit"]),f2(t["pnl_rs"])) for t in tr]==js]
    doc=docidx.get(day); docb=doc[0]["book"] if doc else None
    out.append(dict(day=day,doc_book=docb,doc_rows=len(doc or []),export_rows=None if exp is None else len(exp),export_match=m_exp,cards=None if ids is None else len(ids),
        cards_match=m_com,cards_subset_of=sub[:12] if sub else sub,card_missing=miss if (ids is not None and m_exp) else None,card_extra=extra if (ids is not None and m_exp) else None,
        journal_exits=None if jr is None else len(jr),journal_match=m_j,journal_cap=jr[-1][5] if jr else None))
json.dump(out,open("match.json","w"),indent=1)
for o in out:
    print(o["day"],"| doc",o["doc_book"],o["doc_rows"],"| export",o["export_rows"],o["export_match"] and o["export_match"][:9],"| cards",o["cards"],o["cards_match"] and o["cards_match"][:9],"| missing",o["card_missing"],"extra",o["card_extra"],"| journal",o["journal_exits"],o["journal_match"] and o["journal_match"][:6],o["journal_cap"])
