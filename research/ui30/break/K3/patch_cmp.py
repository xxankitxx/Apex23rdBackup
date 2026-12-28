p='D:/ApexOptions/research/ui30/break/K3/compare.mjs';s=open(p,encoding='utf8').read()
# the score line's own rule: it starts at the first total on which every held-only reading has answered (B4.md), whole numbers rounded one by one
s=s.replace("const hist=[],P={},samples=[];let missing=0;","const hist=[],P={},samples=[];let missing=0,line=null;")
s=s.replace("mem=e.memory;hist.push({T:r[1],e,s,v});","""mem=e.memory;
    if(s.pos){const id=s.pos.key+s.pos.t_in;if(line?.id!==id)line={id,open:null,first:null,hi:null,lo:null,r:[]};const raw=e.fields.total.value,n=e.fields.answered.value;
      if(raw!=null&&e.fields.total.state==='LIVE'&&n>=3){const d=[s.published_s,raw,n];line.open??=d[0];if(!line.first&&(['conditions','books','desks'].every(k=>e.rows.find(q=>q.id===k).points!=null)||d[0]-line.open>=20)){line.first=line.hi=line.lo=d;}
        if(line.first){if(raw>line.hi[1])line.hi=d;if(raw<line.lo[1])line.lo=d;}line.r.push(d);while(line.r[0][0]<d[0]-66)line.r.shift();
        const then=line.r.filter(q=>q[0]<=d[0]-60).at(-1);e.line={open:line.open-s.pos.t_in,first:line.first,hi:line.hi,lo:line.lo,now:d,then:then&&line.first&&then[0]>=line.first[0]?then:null};}
      else e.line={open:line.open==null?null:line.open-s.pos.t_in,first:line.first,hi:line.hi,lo:line.lo,now:line.r.at(-1)||null,then:null,stale:true};}
    hist.push({T:r[1],e,s,v});""")
a=s.index("  't.since':(e)=>{const d=F");b=s.index("  'h.spot':")
s=s[:a]+"""  't.since':(e)=>{const l=e.line;if(!l?.now)return null;if(!l.first)return ['Waiting for all the answers'];const R=x=>Math.round(x)+0,c=R(l.now[1])-R(l.first[1]);
    return [(c?(c>0?'▲ ':'▼ ')+Math.abs(c)+(c>0?' up':' down'):'● No change')+(l.open<=10?' since bought':' since '+hh(l.first[0]).slice(0,5))+' (was '+sg(R(l.first[1]))+(l.first[2]!==l.now[2]?' on '+l.first[2]+' answers':'')+')'];},
  't.back':(e,s)=>{const l=e.line;if(!l?.now)return null;const R=x=>Math.round(x)+0;if(!l.then)return [l.now[0]-s.pos.t_in<120?'Just bought':''];const d=R(l.now[1])-R(l.then[1]);return [Math.abs(d)<3?'● Steady for a minute':(d>0?'▲ ':'▼ ')+Math.abs(d)+' in the last minute'];},
  't.ends':(e)=>{const l=e.line;return !l?.now?null:l.first?[`high ${sg(Math.round(l.hi[1])+0)} · low ${sg(Math.round(l.lo[1])+0)}`]:[''];},
"""+s[b:]
import re
a=s.index("  't.since':(t)=>{const m=");b=s.index("const loose=")
s=s[:a].rstrip().rstrip(',')+"};\n"+s[b:]
a=s.index("const loose=");b=s.index("const T0=")
s=s[:a]+"const loose={};\n"+s[b:]
open(p,'w',encoding='utf8').write(s)
