const {chromium}=require('playwright'),path=require('path'),{pathToFileURL}=require('url');
const fs=require('fs');
process.chdir(path.resolve(__dirname,'../..'));
fs.mkdirSync('tmp/pdfs/apex157',{recursive:true});
(async()=>{
const b=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-gpu']});
try{
const p=await b.newPage();p.on('pageerror',e=>console.error(e.message));
await p.goto(pathToFileURL(path.resolve('output/design/Apex_Seven_Ideas.html')).href);
for (const [width,height] of [[1366,768],[390,844],[1440,900]]){
await p.setViewportSize({width,height});await p.waitForTimeout(100);
await p.screenshot({path:'tmp/pdfs/apex157/ui'+width+'.png'});
}
await p.setViewportSize({width:1366,height:737});await p.screenshot({path:'output/design/laptop.png'});
await p.setViewportSize({width:390,height:946});await p.screenshot({path:'output/design/phone.png'});
await p.setViewportSize({width:1366,height:780});
await p.click('#ledger summary');await p.locator('#ledger').screenshot({path:'tmp/pdfs/apex157/ledger.png'});
await p.click('#ledger summary');
for (const [id,file] of [['swatch','zones'],['trade-review','journal'],['details','readings']]){
await p.locator('#'+id).screenshot({path:'tmp/pdfs/apex157/'+file+'.png'});
}
for(const [i,width] of [['flat',390],['weak',1440],['stale',1024]]){
 await p.setViewportSize({width,height:900});await p.selectOption('#mode',i);await p.evaluate(()=>window.scrollTo(0,0));
 await p.waitForTimeout(100);await p.screenshot({path:'tmp/pdfs/apex157/'+i+'.png'});
}
}finally{await b.close()}
})()
