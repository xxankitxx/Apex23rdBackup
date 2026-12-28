# Builds fix/a/insight-levels.js (added fields only) from the present file by exact single replacements, and the patch.
import subprocess,sys,pathlib
H=pathlib.Path('D:/ApexOptions/research/ui30/doc195/11_work'); src=(H/'orig/insight-levels.js').read_bytes().decode('utf8'); nl='\r\n' if '\r\n' in src else '\n'
s=src.replace('\r\n','\n'); block=(H/'fix/block_a.js').read_text(encoding='utf8').replace('\r\n','\n')
def put(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
put("""          add(level,side === 1 ? "swing low" : "swing high",now + SWING_TTL);
""","""          const z=add(level,side === 1 ? "swing low" : "swing high",now + SWING_TTL);
          if(z.created === now)z.made=(index-3)*15;      // the turn itself, two bars before it could be known
""")
put("""      out.strength = Math.round(100 * defence / (1 + distance / (6*z.w)));
""","""      out.strength = Math.round(100 * defence / (1 + distance / (6*z.w)));
      out.defence = 100 * defence;                       // the same without the distance, for the card
""")
put("""      d.down = d.ladder.find(v => v.z.p < px) || null;
    }
    return d;
""","""      d.down = d.ladder.find(v => v.z.p < px) || null;
    }
    follow(d,id,s,now,px,rate);
    return d;
""")
# Placed where no neighbour's patch works (08, 09, 10, 13, 16, 18), so that the order of applying them does not matter.
put("""  // A level with no hold on its present side is a candidate, whatever its source.
""",block+"""  // A level with no hold on its present side is a candidate, whatever its source.
""")
put("""    // The map for the page: the price and the nearest level on each side.""","""    // The futures, the held option and the opposite premium of its strike, each with its two sides kept apart.
    // No fresh price: the last levels stay and say so, but never those of another day or expiry.
    const cards={}, same=[s.now.slice(0,10),s.w0,s.mode].join('/'), own=s.pos&&(!s.pos.expiry||s.pos.expiry===s.w0)?s.pos.strike+'|':null;
    for(const [name,key] of [['FUT','FUT'],['held',own&&own+s.pos.rr],['opposite',own&&own+(s.pos.rr==='CE'?'PE':'CE')]]) {
      const x=desks.get(key);
      if(x?.path&&x.hard===same)cards[name]=sides(x,active.has(key)?null:'no fresh price since '+stamp(x.t));
    }
    // The map for the page: the price and the nearest level on each side.""")
put("""    if(!quality){
      const need=!available""","""    if(!quality){
      facts.sides=cards;
      const need=!available""")
put("""    const context=d?'Futures support '""","""    facts.sides=cards;
    const context=d?'Futures support '""")
(H/'fix/a').mkdir(parents=True,exist_ok=True); (H/'fix/a/insight-levels.js').write_bytes(s.replace('\n',nl).encode('utf8'))
print('line ends',repr(nl),'lines added',s.count('\n')-src.replace('\r\n','\n').count('\n'),'bytes',len(s.replace('\n',nl).encode()))
