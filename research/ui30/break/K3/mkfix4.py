# K3-11: high and low are written with the total, the drawing stays at once a second; private copy only
B='D:/ApexOptions/research/ui30/break/K3/fix/static/score-trail.js'
s=open(B,encoding='utf-8',newline='').read()
a="      text(N.back, w.back); cls("; assert s.count(a)==1; s=s.replace(a,"      text(N.ends, w.ends); text(N.back, w.back); cls(")
b="      text(N.ends, w.ends); text(N.x0, w.x0);"; assert s.count(b)==1; s=s.replace(b,"      text(N.x0, w.x0);")
open(B,'w',encoding='utf-8',newline='').write(s); print('ok')
