"""Rows of the report's table, straight from the result files (nothing typed by hand)."""
import json
M=json.load(open('main.json')); A=json.load(open('bench_a.json')); B=json.load(open('bench_b.json'))
s=lambda v:'-' if v is None else f'{v:+.1f}'
def g(x,m=1): return f"{x['trades']} ({x['days']}) {x['won']}-{x['lost']} {s(x['avg'])}"
def row(q,nm,o,b):
    if int(str(q)[0])<4: d,r,r6,h,c=o['diff'],o['r95'],o['r6'],o['halves'],o['could_see']; e=''
    else:
        z=o['hold_minus_sell']; d,r,r6,h,c=z['mean'],z['r95'],z['r6'],z['halves'],z['could_see']; w=o['against_equal_trades']; e=f"{s(w['mean'])} ({s(w['r95'][0])} to {s(w['r95'][1])})" if w else '-'
    f=(lambda v:'-' if v is None else f'{v:+.2f}') if b else s
    return f"| {q} | {nm} | {g(o['yes'])} | {g(o['no'])} | {f(d)} ({f(r[0])} to {f(r[1])}) | {f(r6[0])} to {f(r6[1])} | {f(h[0])}, {f(h[1])} | {e} | {c} |"
for q in range(1,7):
    for nm,k in (('Both','Both live books'),('Pullback','Pullback'),('Opening range','Opening range'),('Account','Account')): print(row(q,nm,M[k][str(q)],False))
    for nm in ('Both','Pullback','Opening range'): print(row(q,'2 years, '+nm,(A if q<4 else B)[nm][str(q)],True))
n=0; out=[]
for k in M:
    for q in range(1,7):
        o=M[k][str(q)]; L=[('main',o['r95'])] if q<4 else [('main',o['hold_minus_sell']['r95']),('equal',o['against_equal_trades']['r95'] if o['against_equal_trades'] else [-1,1])]
        for w,r in L: n+=1; out+=[('recorded',k,q,w,r)] if r[0]*r[1]>0 else []
for k in ('Both','Pullback','Opening range'):
    for q in (1,2,3,4,5,6):
        o=(A if q<4 else B)[k][str(q)]; L=[('main',o['r95'])] if q<4 else [('main',o['hold_minus_sell']['r95']),('equal',o['against_equal_trades']['r95'])]
        for w,r in L: n+=1; out+=[('bench',k,q,w,r)] if r[0]*r[1]>0 else []
print('ranges looked at',n,'that leave out zero by themselves',len(out),out)
