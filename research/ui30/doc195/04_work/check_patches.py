"""Applies the four patches line by line (every context and removed line must match exactly) to the page files as they are now,
in memory, and compares with the tested copies. Writes nothing."""
import re,os
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/04_work/'
def apply(text,patch):
    """every context and removed line must match exactly; the block may have moved (the builders are still editing)"""
    a=text.split('\n'); H=[]
    for l in open(patch,encoding='utf-8',newline='').read().split('\n')[2:]:
        if l.startswith('@@'): H.append((int(re.match(r'@@ -(\d+)',l)[1])-1,[],[]))
        elif l: 
            if l[0] in ' -': H[-1][1].append(l[1:])
            if l[0] in ' +': H[-1][2].append(l[1:])
    shift=0
    for at,old,new in H:
        k=[i for i in range(len(a)-len(old)+1) if a[i:i+len(old)]==old]
        assert len(k)==1,(patch,at+1,'found',len(k)); shift=k[0]-at; a[k[0]:k[0]+len(old)]=new
    return '\n'.join(a)
rd=lambda p: open(p,encoding='utf-8',newline='').read()
for f,ps in (('apex/static/app.js',['giveback_app','locktag_app']),('apex/static/live-card.js',['giveback_card']),('apex/engine_main.py',['giveback_engine'])):
    s=rd(R+f)
    for p in ps: s=apply(s,W+p+'.patch')
    print(f,os.path.getsize(R+f),'bytes now | patches',ps,'| same as the tested copy:',s==rd(W+'patched/'+f))
