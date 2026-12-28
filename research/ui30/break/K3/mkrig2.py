p='D:/ApexOptions/research/ui30/break/K3/rig2/server.mjs';s=open('D:/ApexOptions/research/ui30/rig/server.mjs',encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("ROOT=path.resolve(HERE,'../../..');","ROOT='D:/ApexOptions';")
r("arg('tape',path.join(HERE,'tape'))","arg('tape','D:/ApexOptions/research/ui30/rig/tape')")
r("for(const h of s.heroes||[])add(h.id,mid(h),h.bid","for(const h of s.heroes||[])add(h.id,s.pos&&h.id===s.pos.id&&s.pos.last>0?s.pos.last:mid(h),h.bid")
open(p,'w',encoding='utf8',newline='').write(s)
