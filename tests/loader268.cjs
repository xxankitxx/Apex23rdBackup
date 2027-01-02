'use strict';
// Standalone startup experiment. The temporary Node startup image contains
// built-ins only. No settings, worker modules, publications or session files
// are inputs to the image builder. Neither cache survives this comparison.
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os');
const path=require('node:path'),{spawnSync}=require('node:child_process');
const {createHash}=require('node:crypto'),{input,settings}=require('./premium232.cjs');
const {enrich}=require('./rich258.cjs');
const root=path.resolve(process.argv[2]||path.join(__dirname,'..'));
const pairs=Number(process.argv[3]||2);
assert.ok(Number.isSafeInteger(pairs)&&pairs>0);
const script=path.join(root,'apex/session_evidence.cjs');
const flags=['--no-lazy','--max-old-space-size=96','--max-semi-space-size=16'];
const builtins=['fs','path','url','net','crypto'];
const basic={};
for(const k of ['SystemRoot','WINDIR','TEMP','TMP','PATH'])if(process.env[k])basic[k]=process.env[k];
const {s,packet}=input(0,{price:100,f:0,extra:{champion:'conductor',eq:[]}});
enrich(s,packet,150,0,5);
const payload='anchors\t'+JSON.stringify(packet)+'\n2\t'+JSON.stringify(s)+'\n';
assert.equal(s.heroes.length,150);
const hash=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const box=fs.mkdtempSync(path.join(os.tmpdir(),'apex-loader268-'));
const image=path.join(box,'init.blob'),builder=path.join(box,'build.cjs');
const variant='--snapshot-blob='+image;
const options={input:'',timeout:30000,encoding:'utf8',windowsHide:true};
const rows=[],prep={},shapes=['baseline','image'];
let expected;
// Run a normal entry point from a different working directory. Neither
// process identity, arguments, clocks nor environment may come from build.
function bootstrap(build){
  const cwd=fs.mkdtempSync(path.join(box,'check-'));
  const probe=path.join(cwd,'runtime.cjs');
  const args=build==='image'?[...flags,variant]:flags.slice();
  const marker=path.basename(cwd);
  fs.writeFileSync(probe,`
    const os=require('node:os'),path=require('node:path');
    const v8=require('node:v8'),crypto=require('node:crypto');
    console.log(JSON.stringify({
      args:process.argv.slice(1), pid:process.pid, flags:process.execArgv,
      cwd:process.cwd(), binary:process.execPath, arch:process.arch, platform:process.platform,
      osArch:os.arch(), osPlatform:os.platform(), temp:os.tmpdir(), version:process.version,
      current:process.env.TEST_CURRENT, previous:process.env.TEST_PREVIOUS,
      changed:process.env.TEST_CHANGED, versionTag:process.env.APEX_GATEWAY_BUILD_ID,
      emptyPaper:process.env.APEX_SR_PAPER===undefined, noWorker:process.env.APEX_OBSERVER_NS===undefined,
      day:Date.now(), relative:Number(process.hrtime.bigint()/1000n),
      path:path.resolve('file.js'), limit:v8.getHeapStatistics().heap_size_limit,
      digest:crypto.createHash('sha256').update('abc').digest('hex')
    }));
  `);
  const env={...basic,TEMP:cwd,TMP:cwd,TMPDIR:cwd,TEST_CURRENT:marker,TEST_CHANGED:marker,APEX_GATEWAY_BUILD_ID:'bcd123ef'};
  const tick=Number(process.hrtime.bigint()/1000n),at=Date.now();
  const child=spawnSync(process.execPath,[...args,probe,'sample',marker],{...options,cwd,env});
  assert.equal(child.status,0,String(child.error||child.stderr));
  assert.equal(child.stderr,'');
  const {day,relative,limit,...actual}=JSON.parse(child.stdout);
  assert.ok(day>=at&&day<=Date.now());
  assert.ok(relative>=tick&&relative<=Number(process.hrtime.bigint()/1000n));
  assert.deepEqual(actual,{
    args:[probe,'sample',marker],pid:child.pid,flags:args,cwd,binary:process.execPath,
    arch:process.arch,platform:process.platform,osArch:os.arch(),osPlatform:os.platform(),
    temp:cwd,version:process.version,current:marker,changed:marker,
    versionTag:'bcd123ef',emptyPaper:true,noWorker:true,path:path.resolve(cwd,'file.js'),
    digest:createHash('sha256').update('abc').digest('hex')
  });
  return limit;
}
function instrument(){
  const t=()=>Number(process.hrtime.bigint()-BigInt(process.env.TEST_ORIGIN))/1e6;
  const clock={start:t()},fs=require('node:fs'),rl=require('node:readline');
  const rename=fs.renameSync,create=rl.createInterface;
  clock.preload=t();
  fs.renameSync=function(...args){
    const value=rename.apply(this,args);
    if(String(args[1]).endsWith('current.json'))clock.placed=t();
    return value;
  };
  rl.createInterface=function(...args){
    clock.listener=t();
    const lines=create.apply(this,args),emit=lines.emit;
    lines.emit=function(...events){
      if(events[0]!=='line'||events[1].startsWith('anchors\t'))return emit.apply(this,events);
      clock.state=t();
      const result=emit.apply(this,events);
      clock.returned=t();
      return result;
    };
    return lines;
  };
  process.once('exit',()=>{
    clock.maxRSS=process.resourceUsage().maxRSS;
    fs.writeFileSync('clocks.json',JSON.stringify(clock));
  });
}
function worker(build,n){
  const cwd=fs.mkdtempSync(path.join(box,'run-'));
  const env={...basic,APEX_SR_PAPER:JSON.stringify(settings),APEX_GATEWAY_BUILD_ID:'abcd1234',
    APEX_OBSERVER_NS:'123',NODE_COMPILE_CACHE:path.join(box,build)};
  const args=build==='image'?[...flags,variant]:flags.slice();
  if(n!==undefined){
    const clock=path.join(cwd,'clock.cjs');
    fs.writeFileSync(clock,'Date.now=()=>'+s.published_s*1000+';('+instrument.toString()+')();');
    args.push('-r',clock);
  }
  args.push(script,cwd,cwd);
  const log=path.join(cwd,'worker.log'),fd=fs.openSync(log,'a');
  let child;
  try{
    env.TEST_ORIGIN=String(process.hrtime.bigint());
    child=spawnSync(process.execPath,args,{...options,cwd,env,stdio:['pipe','ignore',fd],input:n===undefined?'':payload});
  }finally{fs.closeSync(fd);}
  const elapsed=Number(process.hrtime.bigint()-BigInt(env.TEST_ORIGIN))/1e6;
  const text=fs.readFileSync(log,'utf8');
  assert.equal(child.status,0,String(child.error||text));
  assert.doesNotMatch(text,/uncaught|unavailable|warning:/i);
  if(n===undefined){
    assert.match(text,/after 0 publications/);
    assert.deepEqual(fs.readdirSync(cwd),['worker.log']);
    const files=fs.readdirSync(env.NODE_COMPILE_CACHE,{recursive:true,withFileTypes:true}).filter(f=>f.isFile()).length;
    assert.ok(files>=16);
    prep[build]={elapsed,files};
    return;
  }
  assert.match(text,/8\/8 verified/);
  const t=JSON.parse(fs.readFileSync(path.join(cwd,'clocks.json')));
  assert.ok(t.start>0&&t.preload>=t.start&&t.listener>=t.preload&&t.state>=t.listener&&
    t.placed>t.state&&t.returned>=t.placed&&elapsed>=t.returned);
  const snap=JSON.parse(fs.readFileSync(path.join(cwd,'current.json')));
  assert.equal(snap.health.sequence,2);
  assert.equal(snap.srObserver.publications,1);
  const files=fs.readdirSync(cwd).filter(f=>!['clock.cjs','clocks.json','worker.log'].includes(f));
  const digests=Object.fromEntries(files.map(f=>[f,hash(path.join(cwd,f))]));
  assert.ok(files.length>=10);
  expected??=digests;
  assert.deepEqual(digests,expected);
  rows.push({n,build,...t,elapsed});
}
try{
  fs.writeFileSync(builder,'for(const k of '+JSON.stringify(builtins)+')require(k);');
  const start=performance.now();
  const buildEnv={...basic,TEST_PREVIOUS:'builder',TEST_CHANGED:'builder'};
  const result=spawnSync(process.execPath,[...flags,'--build-snapshot',variant,builder],{...options,cwd:box,env:buildEnv});
  const imageMs=performance.now()-start;
  assert.equal(result.status,0,String(result.error||result.stderr));
  assert.equal(result.stderr,'');
  const heapLimit=bootstrap('baseline');
  assert.equal(bootstrap('image'),heapLimit);
  for(const build of shapes)worker(build);
  for(let n=0;n<pairs;n++){
    const reverse=Boolean(n%2)!==process.argv.includes('--reverse');
    for(const build of reverse?shapes.slice().reverse():shapes)worker(build,n);
  }
  console.log(JSON.stringify({node:process.version,platform:process.platform,arch:process.arch,
    bootstrapChecks:2,heapLimit,flags,builtins,imageBytes:fs.statSync(image).size,
    imageMs,prep,pairs,digests:expected,rows}));
}finally{fs.rmSync(box,{recursive:true,force:true});}
