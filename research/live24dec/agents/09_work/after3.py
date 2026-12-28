import pickle,re,subprocess,gzip,json
ids,out=pickle.load(open("D:/ApexOptions/research/live24dec/agents/09_work/after2.pkl","rb"))
tok={}
f=gzip.open("D:/ApexOptions/data/ticks/2026-12-24.jsonl.gz","rt")
for i,l in enumerate(f):
    if l.startswith('{"k":"reg"'):
        for x in json.loads(l)["d"]: tok[x["key"]]=x["token"]
        break
K={"T1":"25500|PE","T2":"25450|PE","T3":"25400|PE","T4":"25350|CE"}
for n,rs in out.items():
    tk=tok.get("NIFTY|OPT|2026-12-29|"+K[n[:2]])
    print(n,tk,"(s from fill: last, bid, ask)",[(t,r["d"][2],r["d"][6],r["d"][8]) for t,r in rs if r["k"]=="p" and r["d"][0]==tk])
