"""Agent 26: two repairs on top of agent 05's patch. (1) a sale figure older than 3 seconds, which the page itself calls old, no longer decides a colour;
(2) with no sale figure the big profit is not green below the break-even price either (the bar already was not)."""
import sys,subprocess
d=sys.argv[1]; s=open(d+'/a/apex/static/live-card.js',encoding='utf-8',newline='').read()
P=[("num(v.sale?.net) && !(v.sale.ageMs >= 10000) ? v.sale.net : null;","num(v.sale?.net) && num(v.sale.ageMs) && v.sale.ageMs <= 3000 ? v.sale.net : null, evenAt = held && mine && num(v.cost?.even) ? v.cost.even : null;      // older than 3 s is 'old' everywhere on the page"),
("if (net != null && Math.round(net) <= 0 && M.tone === 'for') {","if (M.tone === 'for' && (net != null ? Math.round(net) <= 0 : evenAt != null && num(t?.now) && t.now < evenAt)) {")]
for a,b in P: assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
open(d+'/b/apex/static/live-card.js','w',encoding='utf-8',newline='').write(s)
r=subprocess.run(['git','-c','core.autocrlf=false','-c','core.safecrlf=false','diff','--no-index','--no-color','-U1','--','a/apex/static/live-card.js','b/apex/static/live-card.js'],cwd=d,capture_output=True).stdout.decode('utf-8')
i=r.index('--- '); open(sys.argv[2],'w',encoding='utf-8',newline='').write('--- a/apex/static/live-card.js\n+++ b/apex/static/live-card.js\n'+r[r.index('\n@@',i)+1:]); print(r[r.index('\n@@',i)+1:][:1500])
