"""Writes ../20.md: the words from here, every table row straight from the result files."""
import json
M=json.load(open('main.json')); A=json.load(open('bench_a.json')); B=json.load(open('bench_b.json'))
s=lambda v:'-' if v is None else f'{v:+.1f}'; f2=lambda v:f'{v:+.2f}'
g=lambda x:f"{x['trades']} ({x['days']}) {x['lost']}/{x['won']} {s(x['avg'])}"
def row(q,nm,o,b,first=''):
    k=int(q)<4; z=o if k else o['hold_minus_sell']; d=z['diff'] if k else z['mean']; F=f2 if b else s; w=None if k else o['against_equal_trades']
    return f"| {first} | {nm} | {g(o['yes'])} | {g(o['no'])} | {F(d)} ({F(z['r95'][0])} to {F(z['r95'][1])}) | {F(z['r6'][0])} to {F(z['r6'][1])} | {F(z['halves'][0])}, {F(z['halves'][1])} | {'' if not w else F(w['mean'])+' ('+F(w['r95'][0])+' to '+F(w['r95'][1])+')'} | {z['could_see']} |"
N={1:'1 Room, option: nearest resistance under 2.5 % away',2:'2 Room, Nifty: a level nearer than the move that makes +10 %',3:'3 Bought within one zone of a wall',4:'4 Support broken, not regained in 60 s',5:'5 Support broken, regained within 60 s',6:'6 Resistance passed'}
T1=[]; T2=[]; T3=[]
for q in range(1,7):
    T1+= [row(q,'both, 46 days',M['Both live books'][str(q)],False,N[q]),row(q,'both, 2 years',(A if q<4 else B)['Both'][str(q)],True)]
    T2+= [row(q,nm,M[nm][str(q)],False,str(q)) for nm in ('Pullback','Opening range','Account')]
    T3+= [row(q,'2 years, '+nm,(A if q<4 else B)[nm][str(q)],True,str(q)) for nm in ('Pullback','Opening range')]
H="| Question | Who | Yes: trades (days) lost/won, average | No: the same | Difference, or what holding on added | Corrected for six | First half, second half of the days | Against equal trades | Smallest effect it could see |\n|-|-|-|-|-|-|-|-|-|"
open('table.txt','w',encoding='utf-8').write('\n'.join([H,*T1,*T2,*T3])+'\n')
R=open('report_words.txt',encoding='utf-8').read().replace('{{T1}}','\n'.join([H,*T1])).replace('{{T2}}','\n'.join([H.split('\n')[0].replace('Question','No.'),H.split('\n')[1],*T2]))
open('../20.md','w',encoding='utf-8',newline='\n').write(R); print(len(R.splitlines()),'lines')
