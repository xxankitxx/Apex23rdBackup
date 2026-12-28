import json,sys
sys.stdout.reconfigure(encoding='utf-8')
def sh(o,ind,depth):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,(dict,list)) and v and depth>0:
                print(' '*ind+k+(f' [{len(v)}]' if isinstance(v,list) else '')+':'); sh(v if isinstance(v,dict) else v[0],ind+2,depth-1)
            else: print(' '*ind+f'{k}: {json.dumps(v,ensure_ascii=False)[:170]}')
    else: print(' '*ind+json.dumps(o,ensure_ascii=False)[:300])
o=json.load(open(sys.argv[1],encoding='utf-8'))
for k in sys.argv[3].split('.') if len(sys.argv)>3 else []: o=o[k] if isinstance(o,dict) else o[int(k)]
sh(o,0,int(sys.argv[2]))
