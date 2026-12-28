s=open('spike.py').read()
s=s.replace("clock=sys.argv[1]","""import bisect
class H(list):                              # same rows as the engine's deque; its loops only ever use the last row at least 60/120/300/600 s old
    def __init__(s): super().__init__(); s.t=[]
    def append(s,r): list.append(s,r); s.t.append(r[0])
    def clear(s): list.clear(s); s.t.clear()
    def __iter__(s):
        n=s.t[-1]
        for o in(600,300,120,60):
            j=bisect.bisect_right(s.t,n-o)
            if j: yield list.__getitem__(s,j-1)
clock=sys.argv[1]""",1).replace("w.path=None","w.path=None; w.hist=H()")
open('spike.py','w').write(s)
