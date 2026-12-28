import sys
F='apex/static/app.js'
class Ed:
    def __init__(s,f=F):
        s.f=f; b=open(f,'rb').read().decode('utf8'); assert b.count('\r\n')==b.count('\n'),'mixed EOL'
        s.s=b.replace('\r\n','\n'); s.bad=0
    def r(s,a,b,n=1):
        c=s.s.count(a)
        if c!=n: print('MISS',c,repr(a[:90])); s.bad+=1; return
        s.s=s.s.replace(a,b)
    def cut(s,a,z,new):   # replace from a up to (not including) z
        i=s.s.find(a); j=s.s.find(z,i+len(a))
        if i<0 or j<0 or s.s.count(a)!=1: print('MISSCUT',i,j,repr(a[:60])); s.bad+=1; return
        s.s=s.s[:i]+new+s.s[j:]
    def save(s):
        if s.bad: print('NOT SAVED'); sys.exit(1)
        open(s.f,'wb').write(s.s.replace('\n','\r\n').encode('utf8')); print('saved')
