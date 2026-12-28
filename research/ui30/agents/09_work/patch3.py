f='D:/ApexOptions/research/ui30/agents/09_work/srv.py'; t=open(f,encoding='utf8').read()
a=t.index('    n=re.sub('); b=t.index('    at=NOWAT["t"]')
t=t[:a]+'''    n=re.sub(r"_\\\\d+\\\\.json$",".json",name)
    f=os.path.join(STATIC,"live","trade_card_32982.json" if n=="trade_card.json" else "agree_8796.json" if n=="agree.json" else n)
    try: d=json.load(open(f,encoding="utf-8"))
    except Exception: return JSONResponse({"ok":False},status_code=404)
'''.replace('\\\\','\\')+t[b:]
open(f,'w',encoding='utf8').write(t)
