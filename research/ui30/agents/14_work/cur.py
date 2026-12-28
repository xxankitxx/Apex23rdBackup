import json
p=json.load(open('D:/ApexOptions/data/evidence/current.json',encoding='utf8'))
def sh(x,d=0,k=''):
    if isinstance(x,dict):
        print(' '*d+k,'{%d}'%len(x)); 
        if d<6:
            for a,b in list(x.items())[:40]: sh(b,d+2,str(a))
    elif isinstance(x,list): print(' '*d+k,'[%d]'%len(x),str(x[:1])[:200])
    else: print(' '*d+k,str(x)[:120])
sh(p)
