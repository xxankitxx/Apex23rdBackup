# Builds fix/b/ (the switch, on top of the added cards) from fix/a by exact single replacements.
import pathlib
H=pathlib.Path('D:/ApexOptions/research/ui30/doc195/11_work'); read=lambda p:(H/p).read_bytes().decode('utf8').replace('\r\n','\n'); (H/'fix/b').mkdir(parents=True,exist_ok=True)
s=read('fix/a/insight-levels.js'); block=read('fix/block_b.js')
def put(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
put("""    // Require a real departure before the next visit. Passing through a
""",block+"""    // Require a real departure before the next visit. Passing through a
""")
put("""    for (const z of d.zones) for (const [name,until] of z.src)
      if (until === Infinity ? !cur.some(c => c[0] === name && Math.abs(c[1] - z.p) <= z.w+w) : now >= until) z.src.delete(name);
    for (const [name,level] of cur) add(level,name);
""","""    if (!steady()) {
      for (const z of d.zones) for (const [name,until] of z.src)
        if (until === Infinity ? !cur.some(c => c[0] === name && Math.abs(c[1] - z.p) <= z.w+w) : now >= until) z.src.delete(name);
      for (const [name,level] of cur) add(level,name);
    }
""")
put("""          const z=add(level,side === 1 ? "swing low" : "swing high",now + SWING_TTL);
          if(z.created === now)z.made=(index-3)*15;      // the turn itself, two bars before it could be known
""","""          const name=side === 1 ? "swing low" : "swing high", made=(index-3)*15;   // the turn itself, two bars before it is known
          if(steady()){ (d.turns??=[]).push({name,level,until:now + SWING_TTL,made}); continue; }
          const z=add(level,name,now + SWING_TTL);
          if(z.created === now)z.made=made;
""")
put("""    d.zones = d.zones.filter(z => z.src.size || z.reactions.length || z.fails.length)
""","""    if (steady()) gather();
    d.zones = d.zones.filter(z => z.src.size || z.reactions.length || z.fails.length || z.still)
""")
put("""  const repair=()=>window.ApexSwitches?.LEVEL_HISTORY_REPAIR===true;
""","""  const repair=()=>window.ApexSwitches?.LEVEL_HISTORY_REPAIR===true;
  // Switch in insight-model.js. Off: a line joins the first level it finds in reach, and that level keeps the place of its first line.
  const steady=()=>window.ApexSwitches?.STEADY_LEVEL_ZONES===true;
""")
(H/'fix/b/insight-levels.js').write_bytes(s.encode('utf8')); print('lines added over a',s.count('\n')-read('fix/a/insight-levels.js').count('\n'))
