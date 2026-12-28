import csv,collections
V=list(csv.DictReader(open('all_verdicts.csv',encoding='utf-8')))
A=[r['book'] for r in V if r['book'].startswith(('conductor','trial'))]
print(len(A),'accounts',len([a for a in A if [r for r in V if r['book']==a][0]['verdict']=='RETIRE']))
T=[r['book'] for r in V if r['verdict']=='RETIRE' and r['book'] not in A]; print(len(T))
import re
C=re.search(r'CROWD_BOOKS = tuple\("""(.*?)"""',open('D:/ApexOptions/apex/engine/summit.py',encoding='utf-8').read(),re.S).group(1).split()
print('not in crowd',[t for t in T if t not in C])
