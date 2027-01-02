'use strict';
// Counterbalance the FIRST private Chrome page, independent of width.
// Keep all tests intact. Break out packet, view event and frame durations.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
let script=fs.readFileSync(path.join(__dirname,'live_money252.cjs'),'utf8').replaceAll('\r','');
function edit(needle,replace){
  assert.equal(script.split(needle).length,2,needle);
  script=script.replace(needle,()=>replace);
}
edit('const traces=[];',`const traces=[],steps=[],longTasks=[];
      if(PerformanceObserver.supportedEntryTypes.includes('longtask'))
        new PerformanceObserver(list=>{
          for(const t of list.getEntries()) longTasks.push({at:t.startTime,ms:t.duration});
        }).observe({type:'longtask'});`);
edit('packet(bid,{units,bids,wide:true});','packet(bid,{units,bids,wide:true}); const dispatch=performance.now();');
edit("if(!before)check('after racing refresh '+i,want);","if(!before)check('after racing refresh '+i,want);const scheduled=performance.now();");
edit('render.push(duration);',`render.push(duration);
        steps.push({i,start,handler:dispatch-start,race:scheduled-dispatch,frame:duration-scheduled+start,elapsed:duration});`);
edit('slow,traces};','slow,traces,steps,longTasks};');
edit('for(const width of [8,150])',"for(const width of (process.argv.includes('--wide')?[150,8]:[8,150]))");
edit("console.log(JSON.stringify({options:n,source:before?'19acc0ff':'workspace',...result}));",`const target=path.join(root,'docs','evidence269','frame-'+(process.argv.includes('--wide')?'wide':'small')+'-'+n+'.json');
    fs.writeFileSync(target,JSON.stringify({width:n,first:process.argv.includes('--wide')?n===150:n===8,...result},null,1)+'\\n',{flag:'wx'});
    console.log(n,result.timing.headlineDomMs,result.timing.frameMs);`);
new Function('require','__dirname',script)(require,__dirname);
