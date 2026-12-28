import json,re
R='D:/ApexOptions/research/ui30/break/K6/'
L=[k for k in json.load(open(R+'tests_touching.json')) if k.endswith('.py')]
t=''.join(open(R+f,encoding='utf-8',errors='replace').read()+'\n' for f in ('py_tests.txt','py_tests2.txt','py_tests3.txt'))
last={}
for l in t.split('\n'):
    m=re.match(r'(ok|FAIL \S+)\s+.*?(\d+)s\s+(tests/[\w./]+\.py):(.*)',l)
    if m: last.setdefault(m[3],[]).append((m[1],m[4].strip()[:110]))
n=0
for l in t.split('\n'):
    m=re.search(r'tests/[\w./]+\.py:\s*([.sxXFE]+)\s*\[100%\]',l)
    if m: n+=m[1].count('.')
left=[k for k in L if k not in last]
print(len(L),'files, run',len([k for k in L if k in last]),'left',left)
print('dots counted (at most one line a file):',n)
for k,v in last.items():
    if any(a!='ok' for a,_ in v): print(k,v)
