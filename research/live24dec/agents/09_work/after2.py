import gzip,json
# last traded price of each live contract from 1 s before each fill to 3 s after (tape receipt time)
W=[("NIFTY|OPT|2026-12-29|25500|PE",1798084737.62,"T1 in"),("NIFTY|OPT|2026-12-29|25500|PE",1798085754.32,"T1 out"),("NIFTY|OPT|2026-12-29|25450|PE",1798086613.58,"T2 in"),("NIFTY|OPT|2026-12-29|25450|PE",1798088208.41,"T2 out"),("NIFTY|OPT|2026-12-29|25400|PE",1798090614.83,"T3 in"),("NIFTY|OPT|2026-12-29|25400|PE",1798090850.50,"T3 out"),("NIFTY|OPT|2026-12-29|25350|CE",1798092959.51,"T4 in"),("NIFTY|OPT|2026-12-29|25350|CE",1798094759.56,"T4 out")]
ids={};out={w[2]:[] for w in W};shown=0
import re
rt=re.compile(r'"t":(\d+)')
for l in gzip.open("D:/ApexOptions/data/ticks/2026-12-24.jsonl.gz","rt"):
    m=rt.search(l[:60])
    if not m: continue
    t=int(m[1])/1e9
    if l.startswith('{"k":"reg"'):
        for x in json.loads(l)["d"]: ids[x["key"]]=x["id"]
        continue
    if t>1798094764: break
    for k,f,n in W:
        if f-1.2<=t<=f+3:
            if shown<3: print(l[:300]);shown+=1
            r=json.loads(l);out[n].append((round(t-f,2),r)) if len(out[n])<4000 else 0
import pickle;pickle.dump((ids,out),open("D:/ApexOptions/research/live24dec/agents/09_work/after2.pkl","wb"))
for k,f,n in W: print(n,ids.get(k),len(out[n]))
