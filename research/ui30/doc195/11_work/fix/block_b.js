    // Switch STEADY_LEVEL_ZONES (docs/195 7.A). The same lines give the same levels, whatever order they come in.
    // Levels whose bands overlap are joined, the closest two first, and stand at the middle of their families: ten AVWAP lines
    // there have one vote, not ten.
    // While price is at a level or on its way in, the level stands still and is not thrown away. Once tested, it stays where it
    // was tested. Every other level follows its lines, but it never steps towards a price that is about to reach it.
    function gather() {
      d.turns=(d.turns||[]).filter(x=>now<x.until);
      const lines=[...cur.map(([name,level])=>({name,level,until:Infinity})),...d.turns]
        .filter(x=>valid(x.level)).sort((a,b)=>a.level-b.level||(a.name<b.name?-1:1));
      const close=p=>Math.abs(px-p)<2.5*w, reach=(z,p)=>Math.abs(z.p-p)<=z.w+w;
      for(const z of d.zones) {
        z.still=z.touch!==null||z.reactions.length>0||z.fails.length>0||z.arm!==0&&Math.abs(px-z.p)<2.5*z.w;
        z.src=new Map();
      }
      const kept=d.zones.filter(z=>z.still), loose=d.zones.filter(z=>!z.still), groups=[], times=new Map();
      const family=x=>/OI /.test(x.name)?'OI':/^(AVWAP|resting|session|prior|swing)/.exec(x.name)?.[1]??x.name;
      const middle=list=>{
        const size=new Map();
        for(const x of list)size.set(family(x),(size.get(family(x))||0)+1);
        for(let i=0,sum=0;;i++) {
          sum+=1/size.get(family(list[i]))/size.size;
          if(sum>.5-1e-9)return sum<.5+1e-9&&list[i+1]?(list[i].level+list[i+1].level)/2:list[i].level;
        }
      };
      for(const x of lines) {
        times.set(x.name,(times.get(x.name)||0)+1);
        const home=kept.filter(z=>reach(z,x.level)).sort((a,b)=>Math.abs(a.p-x.level)-Math.abs(b.p-x.level)||a.p-b.p)[0];
        if(home)home.src.set(x.name,x.until);
        else groups.push({lines:[x],p:x.level,z:null});
      }
      for(;;) {
        let k=0;
        for(let i=1;i<groups.length;i++) {
          const far=groups[i].p-groups[i-1].p;
          if(far<=2*w&&(!k||far<groups[k].p-groups[k-1].p))k=i;
        }
        if(!k)break;
        const both=[...groups[k-1].lines,...groups[k].lines];
        groups.splice(k-1,2,{lines:both,p:middle(both),z:null});
      }
      // Which of these stood here a second ago? The same line (a name that is there once), or a line of the same name within reach.
      const pairs=[];
      for(const g of groups)for(const z of loose) {
        const same=g.lines.filter(x=>z.names?.has(x.name)&&(times.get(x.name)===1||reach(z,g.p))).length;
        if(same&&(reach(z,g.p)||!z.arm||!close(g.p)))pairs.push([same,Math.abs(z.p-g.p),g,z]);
      }
      pairs.sort((a,b)=>b[0]-a[0]||a[1]-b[1]||a[2].p-b[2].p||a[3].p-b[3].p);
      const taken=new Set();
      for(const [,,g,z] of pairs)if(!g.z&&!taken.has(z)) {
        taken.add(g.z=z);
        if(!z.arm||!close(g.p)){ z.p=g.p; z.w=w; z.arm=close(z.p)?0:Math.sign(px-z.p); }
      }
      for(const g of groups) {
        const x=g.lines.reduce((a,b)=>Math.abs(b.level-g.p)<Math.abs(a.level-g.p)?b:a);
        g.z??={id:++d.serial, p:g.p, kind:x.name, w, arm:0, touch:null, speed:null, reactions:[], fails:[], created:now, still:false,
          src:new Map(), failures:{1:0,'-1':0}, timeouts:{1:0,'-1':0}, made:x.made??null};
        for(const x of g.lines)g.z.src.set(x.name,x.until);
      }
      d.zones=[...kept,...groups.map(g=>g.z)];
      for(const z of d.zones)if(z.src.size)z.names=new Set(z.src.keys());
    }
