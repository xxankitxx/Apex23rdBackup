  // docs/195 (5.2, 7.A, 7.B, 7.E). A card for every level: who it is, what happened there and how far its own strength moved.
  // It reads the zones after they are worked out and answers nothing: no point, level or saved field depends on it.
  // Bounded: 64 cards of levels whose line left the chart, five minutes of prices, one step for each change in the evidence.
  function follow(d,id,s,now,px,rate) {
    d.path??=[]; d.past??=[]; d.stood??={1:[],'-1':[]}; d.stand??={}; d.born??=now; d.name=id;
    if(d.path.at(-1)?.[0]===now)d.path.pop();
    d.path.push([now,px]);
    while(now-d.path[0][0]>306)d.path.shift();
    const turn=(c,state,why=null)=>{
      if(c.state!=='undecided')c.was=c.state;
      Object.assign(c,{state,why,since:now,price:px});
    };
    const settle=(c,kind)=>{ c.open=null; c[kind]++; c.test??=now; c.last=now; };
    const blind=(c,why)=>{ c.open=null; c.unseen++; turn(c,'undecided',why); };
    for(const z of d.zones)z.seen=now;
    for(const z of d.before||[]) if(z.card&&z.seen!==now) {
      if(z.card.open!==null)blind(z.card,'its line left the chart');
      z.card.gone=now; d.past.push(z.card);
    }
    while(d.past.length>64||d.past.length&&now-d.past[0].gone>HORIZON)d.past.shift();
    d.before=d.zones;
    for(const z of d.zones) {
      const side=px>=z.p?1:-1;
      let c=z.card;
      if(!c) {
        // The same line back within reach of where it was last seen is the same level, not a new one.
        const k=d.past.findLastIndex(x=>Math.abs(x.p-z.p)<=x.w+z.w&&[...x.names].some(n=>z.src.has(n)));
        c=z.card=k>=0 ? d.past.splice(k,1)[0] : {id:[id,s.w0,near(z.p,2),s.now.slice(0,10)+' '+stamp(now)].join('|'),made:z.made??null,known:now,
          names:new Set(),first:null,turned:false,broken:null,brokeAt:null,state:'candidate',was:null,why:null,since:now,price:px,open:null,
          visits:0,held:0,broke:0,back:0,stalled:0,unseen:0,test:null,last:null,own:[[],[]],mark:[]};
      }
      c.p=z.p; c.w=z.w;
      if(c.names.size<12)for(const n of z.src.keys())c.names.add(n);
      c.first??=z.arm||(Math.abs(px-z.p)>z.w?side:null);
      const r=z.reactions.at(-1), f=z.fails.at(-1), u=z.unseen?.at(-1);
      if(f&&f!==c.f) {
        c.f=f;
        if(f.kind==='gap')blind(c,'passed while the price was not seen');
        else if(f.kind==='timeout'){ settle(c,'stalled'); turn(c,'undecided','no answer in 90 seconds'); }
        else if(c.broken===-f.side){ settle(c,'back'); c.broken=null; turn(c,'came back'); }
        else { settle(c,'broke'); c.broken=f.side; c.brokeAt=now; turn(c,'broken'); }
      }
      if(u&&u!==c.u){ c.u=u; blind(c,'passed while the price was not seen'); }
      if(r&&r!==c.r){ c.r=r; settle(c,'held'); c.broken=null; c.turned||=c.first===-r.side; turn(c,'tested'); }
      if(z.touch!==null) {
        if(c.open!==z.touch){ c.open=z.touch; c.visits++; turn(c,'undecided','price is at the level'); }
      } else if(c.open!==null)blind(c,'the price was not seen');
      else if(c.broken!==null&&(px-z.p)*c.broken>=2.5*z.w){ c.back++; c.broken=null; turn(c,'came back'); }
      // The evidence changes when a test is added or drops out after 45 minutes, or the last bounce goes further. Between two
      // changes it only ages, by a known curve, so one step for each change is enough to know it at any second.
      const n=z.reactions.length, m=z.fails.length;
      for(let k=side,twice=px===z.p;;k=-k,twice=false) {
        const i=k>0?0:1, last=c.mark[i];
        if(!last||last[0]!==n||last[1]!==m||last[2]!==r||last[3]!==r?.travel||last[4]!==f) {
          const steps=c.own[i], v=n?rate(z,k):null;
          c.mark[i]=[n,m,r,r?.travel,f];
          if(v?.count||steps.length)steps.push([now,v?.count?v.defence:null]);
          while(steps.length>1&&now-steps[1][0]>306)steps.shift();
        }
        if(!twice)break;
      }
    }
    for(const [side,v] of [[1,d.sup],[-1,d.res]]) {
      const c=v?.z.card||null, list=d.stood[side];
      if(c)d.stand[side]=c;
      if(!list.length||list.at(-1)[1]!==c)list.push([now,c]);
      while(list.length>1&&now-list[1][0]>306)list.shift();
    }
    d.view=null;
  }
  const named=side=>side>0?'support':'resistance';
  const about=(d,c)=>({id:c.id,level:near(c.p,2),width:near(c.w,2),away:near(Math.abs(d.px-c.p),2),role:named(d.px>=c.p?1:-1),
    first:c.first===null?null:named(c.first),turned:c.turned,state:c.state,since:stamp(c.since),price:c.price,why:c.why,was:c.was,
    made:stamp(c.made),known:stamp(c.known),firstTest:stamp(c.test),lastTest:stamp(c.last),
    visits:c.visits,held:c.held,broke:c.broke,back:c.back,stalled:c.stalled,unseen:c.unseen,from:[...c.names].slice(0,3)});
  // One level against ITSELF `span` seconds ago, never against the level that stood there then. The parts, in this order, add up to
  // the whole: place = the old evidence seen from today's distance, age = the same evidence grown older, tests = new evidence.
  function moved(d,c,v,side,span) {
    const none=why=>({change:null,why}), at=d.path.findLast(r=>r[0]<=d.t-span);
    if(d.born>d.t-span)return none('watched only since '+stamp(d.born));
    if(!at||d.t-span-at[0]>5)return none('the price was not seen then');
    if((at[1]-c.p)*side<0)return none('the price was on the other side then');
    const steps=c.own[side>0?0:1], e=steps.findLast(r=>r[0]<=at[0]);
    if(!e||e[1]===null)return none('first held '+stamp(steps.find(r=>r[0]>at[0]&&r[1]!==null)?.[0]));
    const seen=p=>1/(1+Math.abs(p-c.p)/(6*c.w)), two=x=>near(x,2)||0;
    const old=e[1]*Math.exp((e[0]-at[0])/TAU), aged=old*Math.exp((at[0]-d.t)/TAU), a=seen(at[1]), b=seen(d.px), then=Math.round(old*a);
    const stood=d.stood[side].findLast(r=>r[0]<=at[0])?.[1];
    return {change:v.strength-then,then,place:two(old*(b-a)),age:two((aged-old)*b),tests:two((v.defence-aged)*b),exact:two(v.defence*b-old*a),
      ...(stood&&stood!==c?{other:near(stood.p,2)}:{}),...(d.gapAt>at[0]?{gap:true}:{})};
  }
  function half(d,v,side) {
    if(v)return {...about(d,v.z.card),role:named(side),strength:v.strength,depth:near(v.depth,3),
      s30:moved(d,v.z.card,v,side,30),s300:moved(d,v.z.card,v,side,300)};
    const c=d.stand[side], level=c&&near(c.p,2);
    return {id:null,last:c?{id:c.id,level}:null,why:!c?'nothing '+(side>0?'below':'above')+' has held since '+stamp(d.born):
      c.broken===side?level+' broke '+stamp(c.brokeAt):(d.px-c.p)*side<0?'the price is '+(side>0?'under ':'over ')+level+' now':
      'the last hold of '+level+' is over 45 minutes old'};
  }
  function sides(d,paused=null) {
    if(d.view&&d.view.paused===paused)return d.view;
    const support=half(d,d.sup,1), resistance=half(d,d.res,-1), both={};
    for(const k of ['s30','s300']) {
      const a=support[k], b=resistance[k];
      both[k]=a?.change!=null&&b?.change!=null?{change:a.change-b.change}:
        {change:null,why:!a?'no tested support':!b?'no tested resistance':a.change===null?'support · '+a.why:'resistance · '+b.why};
    }
    const up=d.zones.find(z=>z.p>d.px), down=d.zones.find(z=>z.p<d.px);
    return d.view={rule:1,chart:d.name,at:stamp(d.t),price:d.px,paused,watched:d.t-d.since,
      seen:near(Math.min(1,d.path.filter(r=>r[0]>d.t-300).length/300),2),support,resistance,both,
      above:up?about(d,up.card):null,below:down?about(d,down.card):null};
  }
