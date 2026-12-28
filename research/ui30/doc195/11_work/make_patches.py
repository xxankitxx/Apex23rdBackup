# Line patches from the present files. 1 = added cards (levels only). 2 = the switch, on top of 1 (levels and model). 3 = the saved row, on top of 1.
import subprocess,pathlib,difflib
H=pathlib.Path('D:/ApexOptions/research/ui30/doc195/11_work'); R=pathlib.Path('D:/ApexOptions'); rd=lambda p:pathlib.Path(p).read_bytes().decode('utf8')
def one(name,pairs):
    out=''
    for rel,a,b in pairs:
        assert '\r' not in a and '\r' not in b,rel
        out+=''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/'+rel,'b/'+rel,n=1))
    (H/name).write_bytes(out.encode('utf8')); print(name,'lines +',sum(l.startswith('+') and not l.startswith('+++') for l in out.splitlines()),'-',sum(l.startswith('-') and not l.startswith('---') for l in out.splitlines()))
def put(s,a,b):
    assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
L='apex/static/insight-levels.js'; M='apex/static/insight-model.js'; E='apex/session_evidence.cjs'
o,a,b=rd(H/'orig/insight-levels.js'),rd(H/'fix/a/insight-levels.js'),rd(H/'fix/b/insight-levels.js')
assert rd(R/L)==o and rd(R/M)==rd(H/'orig/insight-model.js'),'the page files have changed since the tests'
m=rd(H/'orig/insight-model.js')
n=put(m,"  // SWITCHES. All five stand here,","  // SWITCHES. All six stand here,")
n=put(n,"""    REPEATED_OI_POLL_REPAIR: false,  // recommended true: the same open interest sent again is old news, not a new reading
""","""    REPEATED_OI_POLL_REPAIR: false,  // recommended true: the same open interest sent again is old news, not a new reading
    STEADY_LEVEL_ZONES: false,       // docs/195: true = the same lines give the same levels in any order. Changes points: owner decides
""")
n=put(n,"LEVEL_HISTORY_REPAIR:false,REPEATED_OI_POLL_REPAIR:false};","LEVEL_HISTORY_REPAIR:false,REPEATED_OI_POLL_REPAIR:false,\n    STEADY_LEVEL_ZONES:false};")
(H/'fix/b/insight-model.js').write_bytes(n.encode('utf8'))
e=rd(R/E)
q=put(e,"""      const votes=s.pos||sec%5===0?a.rows.map(vote):undefined;
""","""      const votes=s.pos||sec%5===0?a.rows.map(vote):undefined;
      // docs/195 7.E: support and resistance apart, each with its identity, state and own change. One short list a side,
      // on the rows that carry the breakdown (whose forty names are full).
      const cards=Object.entries(votes&&a.rows.find(r=>r.facts?.sides)?.facts.sides||{}), sides=cards.length?Object.fromEntries(cards.map(([k,c])=>
        [k,[c.support,c.resistance].map(v=>v.id&&[v.id,v.state,v.since,v.strength,v.s30.change,v.s300.change,v.visits,v.held,v.broke,v.back,v.stalled,v.unseen])])):undefined;
""")
q=put(q,"entry:f.reviews.find(r=>r.held)?.entry?.at,...kept};","entry:f.reviews.find(r=>r.held)?.entry?.at,...kept,sides};")
(H/'fix/rec/session_evidence.cjs').write_bytes(q.encode('utf8'))
one('11_zones_added.patch',[(L,o,a)]); one('11_zones_switch.patch',[(L,a,b),(M,m,n)]); one('11_record.patch',[(E,e,q)])
