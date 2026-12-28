global.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model'])require(process.argv[2]+'/insight-'+n+'.js');
const E=window.ApexEvidence,T=1798089000,s={mode:'live',now:'2026-12-24 10:40:00',published_s:T,voice:{t:T,now:{side:'PE',score:3}}};
const a={side:'PE',strike:25400,score:null,net:0,coverage:25,essential:false,pending:true,depthShort:true},side={ok:true,day:'2026-12-24',puts:'clear',calls:'away',made:T-180};
const p=(n,c)=>console.log(n,c.badge,c.total?.toFixed(2),c.n+' of '+c.of);
p('row 1',E.callTotal(s,a,{side}));const h={...s,pos:{key:'k'}},b={...a,context:{peers:{rows:[{state:'against'}]}}};
p('row 2 own book only',E.callTotal(h,b,{side}));p('row 2 one wider book',E.callTotal(h,b,{side,agree:{agree:[{book:'z',held:true}],disagree:[]}}));
p('row 1, 60 s old',E.callTotal(s,a,{side:{...side,made:T-60}}));
