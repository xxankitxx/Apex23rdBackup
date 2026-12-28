import hdr, csv, collections, pandas as pd, sys, re
sys.path.insert(0,'D:/ApexOptions'); 
H=[r['book'] for r in csv.DictReader(open('D:/ApexOptions/docs/195H_BOOK_PATH_SUMMARY_25DEC.csv',encoding='utf-8-sig'))]
src=open('D:/ApexOptions/apex/book_names.py',encoding='utf-8').read(); tab=src.split('TABLE = r"""')[1].split('"""')[0].strip().splitlines(); N={l.split('|')[0]:l.split('|')[1:4] for l in tab}
doc=[m.group(1) for m in re.finditer(r'^\| (\S+) \| .*\|$',open('D:/ApexOptions/docs/192_IMPROVING_THE_SHADOW_BOOKS_25DEC.md',encoding='utf-8').read().split('## 9.')[1],re.M)]; doc=[d for d in doc if d not in('Book','-')]
print('195H books',len(H),'| names table',len(N),'| docs/192 table',len(doc)); print('in docs/192 and not in 195H',sorted(set(doc)-set(H)),'| in 195H and not in docs/192',sorted(set(H)-set(doc)),'| 195H books without a proper name',sorted(set(H)-set(N)))
D=pd.read_pickle('D:/ApexOptions/research/ui30/doc195/06_work/D.pkl.gz'); I=list(csv.DictReader(open('D:/ApexOptions/docs/194_DAILY_EXPORT_INDEX_25DEC.csv',encoding='utf-8-sig')))
print('how many books match each export day:',collections.Counter((r['session'],r['book'],r['matches']) for r in I).most_common(60))
C=D[D.book=='conductor']; o=D[D.book.isin(['apex_edge','spot_orb45','noise_brk','ts_c20_9y'])]; k=set(zip(o.day,o.key,o.t_in)); print('Live account rows whose purchase is also in one of the four named books:',sum((a,b,c) in k for a,b,c in zip(C.day,C.key,C.t_in)),'of',len(C))
C2=C[C.day>='2026-12-23']; print(C2[['day','time_in','src','paid_per_unit','sold_per_unit','res']].to_string(index=False))
