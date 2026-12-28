# K3-13: the sign goes with the printed figure, on the private copy only
B='D:/ApexOptions/research/ui30/break/K3/fix/static/app.js'
s=open(B,encoding='utf-8',newline='').read()
a='const inr = (x) => nil(x) ? "—" : (x < 0 ? "−" : "") + "₹" + Math.round(Math.abs(x)).toLocaleString("en-IN");'
b='const inr = (x) => nil(x) ? "—" : (x < 0 && Math.round(-x) ? "−" : "") + "₹" + Math.round(Math.abs(x)).toLocaleString("en-IN");'
c='const sinr = (x) => nil(x) ? "—" : (x > 0 ? "+" : "") + inr(x);'
d='const sinr = (x) => nil(x) ? "—" : (x > 0 && Math.round(x) ? "+" : "") + inr(x);'
for x,y in ((a,b),(c,d)):
    assert s.count(x)==1,(s.count(x),x[:60]); s=s.replace(x,y)
open(B,'w',encoding='utf-8',newline='').write(s); print('ok')
