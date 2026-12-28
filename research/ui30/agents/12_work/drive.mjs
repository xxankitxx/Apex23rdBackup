// Headless Chrome over DevTools. node drive.mjs <present|states|check> [states,comma]
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
const W = 'D:/ApexOptions/research/ui30/agents/12_work', PORT = 9812;
const mode = process.argv[2], only = process.argv[3]?.split(',');
const sleep = ms => new Promise(r => setTimeout(r, ms));
mkdirSync(W + '/shots', { recursive: true });
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--user-data-dir=' + W + '/prof',
  '--remote-debugging-port=' + PORT, '--host-resolver-rules=MAP * 0.0.0.0, EXCLUDE 127.0.0.1', '--no-first-run', '--mute-audio', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });
const kill = setTimeout(() => { console.log('TIMEOUT'); chrome.kill(); process.exit(1); }, 110000);
let tab;
for (let i = 0; i < 50 && !tab; i++) { await sleep(200); try { tab = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find(t => t.type === 'page'); } catch { } }
const ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const wait = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { wait[m.id](m); delete wait[m.id]; } else if (m.method === 'Runtime.exceptionThrown') console.log('PAGE ERROR', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); };
const cdp = (method, params = {}) => new Promise(r => { wait[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
const js = async x => { const r = (await cdp('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true })).result; if (r.exceptionDetails) console.log('JS', r.exceptionDetails.exception?.description); return r.result?.value; };
const size = (w, h) => cdp('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
const shot = async f => writeFileSync(`${W}/shots/${f}.png`, Buffer.from((await cdp('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'));
await cdp('Page.enable'); await cdp('Runtime.enable');
const sizes = [[1366, 768], [1920, 1080]];
if (mode === 'present') {
  for (const [w, h] of sizes) {
    await size(w, h); await cdp('Page.navigate', { url: 'http://127.0.0.1:8812/' }); await sleep(9000);
    await shot('present_' + w);
    console.log(w, await js(`JSON.stringify([...document.querySelectorAll('header,.hdr,#posband,#pos,#posCall,#insCall,.ins,main')].map(e=>{const r=e.getBoundingClientRect();return [e.tagName+'#'+e.id+'.'+e.className,Math.round(r.x),Math.round(r.y+scrollY),Math.round(r.width),Math.round(r.height)]}))`));
    await js(`document.getElementById('posband').scrollIntoView()`); await sleep(600); await shot('present_band_' + w);
  }
} else if (mode === 'auto') {   // one whole automatic run in real time
  await size(1366, 768); await cdp('Page.navigate', { url: 'file:///' + W + '/index.html' }); await sleep(1500);
  await js(`document.getElementById('auto').click()`); const st = []; let bad = 0;
  for (let i = 0; i < 64; i++) { await sleep(1000); const n = await js('SB.state()'), r = JSON.parse(await js('JSON.stringify(SB.audit())')); if (!r.adds || r.cut.length) bad++; if (st.at(-1) !== n) st.push(n); }
  console.log('automatic run:', st.join(' '), '| faults', bad);
} else {
  const url = 'file:///' + W + '/index.html';
  for (const [w, h] of sizes) {
    await size(w, h); await cdp('Page.navigate', { url }); for (let i = 0; i < 40 && !(await js('!!window.SB')); i++) await sleep(150);
    const names = (await js('SB.names')).filter(n => !only || only.includes(n));
    let first = null;
    for (const n of names) {
      await js(`SB.go('${n}')`); await sleep(mode === 'check' ? 80 : 700);
      // text cut off, or any fixed part that moved
      const r = JSON.parse(await js(`JSON.stringify(SB.audit())`));
      if (r.cut.length) console.log(w, n, 'CUT', r.cut.join(' | '));
      if (!r.adds) console.log(w, n, 'DOES NOT ADD UP', JSON.stringify(r.sum));
      if (r.low.length) console.log(w, n, 'LOW CONTRAST', r.low.join(' | '));
      if (!first) { first = r.box; console.log(w, 'card', r.card, 'smallest text px', r.minpx); }
      else for (const k in first) if (first[k] !== r.box[k]) console.log(w, n, 'MOVED', k, first[k], '->', r.box[k]);
      if (mode === 'states') await shot(`${n}_${w}`);
    }
    if (mode === "check") {   // each state run for 60 seconds, all seconds checked
      console.log(w, 'long run', await js(`SB.soak(30)`));
      // the longest names and sums, in letters 5 % wider than here (the page's own font is not on this machine)
      await js(`(()=>{const st=document.createElement('style');st.id='wide';st.textContent='.sb b,.sb h1,.sb strong,.sb-own,.sb-age{letter-spacing:.03em !important}';document.head.append(st);const s=SB.S.against;s.team='Leader (plain exits)';s.leg='25450 CALL ▲';s.pct=-99.9;SB.go('against')})()`);
      const st1 = JSON.parse(await js(`JSON.stringify(SB.audit())`)); console.log(w, 'stress', st1.cut.join(' | ') || 'nothing cut'); await shot('stress_' + w); await js(`document.getElementById('wide').remove()`);
      const a = await js(`document.getElementById('total').textContent`); await js(`SB.go('for')`);
      const seen = []; for (let i = 0; i < 6; i++) { await sleep(1000); seen.push(await js(`document.getElementById('total').textContent`)); }
      console.log(w, 'total over 6 s of real time', seen.join(' '));
      await js(`document.getElementById('auto').click()`); const st = []; for (let i = 0; i < 9; i++) { await sleep(1500); st.push(await js(`SB.state()`)); }
      console.log(w, 'automatic run', st.join(' '));
    }
  }
}
clearTimeout(kill); cdp('Browser.close'); await sleep(800); chrome.kill(); process.exit(0);
