import json
for n in ("apex","orb"):
    d=json.load(open(f"D:/ApexOptions/research/ui30/build/B5_work/sample_{n}.json",encoding="utf8")); s=d["s"]; f=d["f"]
    p=s["pos"]; print(n, json.dumps({k:p[k] for k in p if k not in("hist",)},ensure_ascii=False)[:3500])
    print("VOICE",json.dumps(s["voice"],ensure_ascii=False)[:5000])
    c=f["trade_card"]; print("CARD",json.dumps({k:v for k,v in c.items() if k!="desks"},ensure_ascii=False)[:3500]); print(json.dumps(c.get("desks",[])[:1])[:1500])
    a=f["agree"]; print("AGREE",json.dumps(a,ensure_ascii=False)[:1500])
    print("CMT",json.dumps(s["commentary"],ensure_ascii=False)[:2500])
