import hdr, pandas as pd, re
D=pd.read_pickle('D.pkl.gz')
for b in ('spot_dc12_t12_first_r002','conductor_pl','mem_brk'):
    x=D[D.book==b]; print(b,'rows',len(x),'days',sorted(x.day.unique())[:6],'lost',int((x.res<0).sum()))
t=open('D:/ApexOptions/docs/192_IMPROVING_THE_SHADOW_BOOKS_25DEC.md',encoding='utf-8').read()
for l in t.splitlines():
    if re.match(r'^\| (conductor_pl|mem_brk) ',l) or l.startswith('| Book |'): print(l[:230])
