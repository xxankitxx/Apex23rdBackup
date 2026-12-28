import difflib,os,sys
R='D:/ApexOptions/'; os.environ['APEX_PORT']='9870'
def rd(p): return open(R+p,encoding='utf-8',newline='').read()
def ed(p,prs):
    a=rd(p); b=a; nl='\r\n' if '\r\n' in a else '\n'
    for x,y in prs:
        x=x.replace('\n',nl); y=y.replace('\n',nl); assert b.count(x)==1,(p,x[:60],b.count(x)); b=b.replace(x,y)
    return b,''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/'+p,'b/'+p))
m,d1=ed('apex/predict/models.py',[("    def __call__(self, p):\n","""    def smooth(self, p):
        \"\"\"one() without the steps: the bins' corrections are joined by straight lines between bin centres, so a tiny
        change of the forecast can never move the calibrated value by a whole bin's correction.\"\"\"
        p, e, q = float(p), self.edges, len(self.n)
        mid = [0.5 * (e[k] + e[k + 1]) for k in range(q)]
        sh = [(self.s[k] - self.p[k]) / (self.n[k] + self.prior) for k in range(q)]
        return p + float(np.interp(p, mid, sh))

    def __call__(self, p):
""")])
_,d2=ed('apex/engine/pred.py',[("ec = self.cal_T.one(f[\"pT\"][hm]) - self.cal_A.one(f[\"pA\"][hm])","ec = self.cal_T.smooth(f[\"pT\"][hm]) - self.cal_A.smooth(f[\"pA\"][hm])")])
_,d3=ed('apex/engine/council/adv_expand.py',[('                parts = ["coil"]\n','                parts = ["coil"] if s_coil > 0 else []\n')])
open('p05_calibrator.patch','w',encoding='utf-8',newline='').write(d1+d2); open('adv_expand_label.patch','w',encoding='utf-8',newline='').write(d3)
import types; sys.path.insert(0,R); M=types.ModuleType('mm'); exec(compile(m,'mm','exec'),M.__dict__)
c=M.Calibrator(prior=200.); assert all(abs(c.smooth(x/100)-x/100)<1e-12 for x in range(101))
import numpy as np; r=np.random.default_rng(0)
for _ in range(4000): p=r.uniform(.2,.7); c.update(p,float(r.random()<(.3 if int(p*20)%2 else .6)))
g=np.arange(.2,.7,.0005); a=[c.one(x) for x in g]; b=[c.smooth(x) for x in g]
print('biggest change for a 0.0005 change in the forecast: now %.3f, patched %.4f'%(max(abs(np.diff(a))),max(abs(np.diff(b)))))
