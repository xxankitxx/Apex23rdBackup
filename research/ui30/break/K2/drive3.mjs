// K2: runs a list of tests, each page on its own stepped clock.   node drive.mjs jobs/NAME.json [--par 2] [--static DIR] [--only a,b]
// job: {name, scenario, q:{}, plan:{}, size, before:'js run before the page', open:-20 (page opens this many seconds before the scenario's start; the history before that only feeds the observer),
//       until:60, acts:[{at, do:'f5'|'reopen'|'hide'|'show'|'js'|'shot'|'text'|'rect', ...}], texts:[..], pics:[..]}     all times: seconds after the scenario's start
import {spawn, execFileSync} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; }, sleep = ms => new Promise(r => setTimeout(r, ms));
let JOBS = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); if (arg('only')) JOBS = JOBS.filter(j => arg('only').split(',').includes(j.name));
const PAR = Number(arg('par', '2')), PORT = 8862, CP = 9862, OUT = path.join(HERE, 'logs'), PIC = path.join(HERE, 'pics'), WORK = path.join(HERE, 'work'), tag = path.basename(process.argv[2], '.json'); for (const d of [OUT, PIC, WORK]) fs.mkdirSync(d, {recursive: true});
const say = (...a) => { const l = new Date(Date.now() + 19800000).toISOString().slice(11, 19) + ' ' + a.join(' '); console.log(l); fs.appendFileSync(path.join(OUT, tag + '.progress'), l + '\n'); };
const EYE = fs.readFileSync(path.join(HERE, arg('eye','header_eye.js')), 'utf8'); const INPAGE = fs.readFileSync(path.join(HERE, 'inpage.js'), 'utf8'), VCLOCK = fs.readFileSync(path.join(HERE, 'vclock.js'), 'utf8'), up = pid => { try { os.setPriority(pid, os.constants.priority.PRIORITY_ABOVE_NORMAL); } catch {} };
const profile = path.join(WORK, 'chrome_k2_' + process.pid); fs.mkdirSync(profile, {recursive: true});
const server = spawn(process.execPath, [path.join(HERE, arg("sim", "sim.mjs")), '--work', path.join(WORK, 'sim'), ...(arg('static') ? ['--static', arg('static')] : [])], {stdio: ['ignore', fs.openSync(path.join(OUT, tag + '_server.log'), 'w'), fs.openSync(path.join(OUT, tag + '_server.err'), 'w')]}); up(server.pid);
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--remote-debugging-port=' + CP, '--user-data-dir=' + profile, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--mute-audio', '--hide-scrollbars', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--window-size=1536,864', 'about:blank'], {stdio: 'ignore'}); up(chrome.pid);
fs.writeFileSync(path.join(WORK, 'mine.json'), JSON.stringify({server: server.pid, chrome: chrome.pid, driver: process.pid}));
let ws, n = 0, code = 0; const wait = new Map(), errs = new Map();
const send = (method, params = {}, s) => new Promise((ok, no) => { const id = ++n; wait.set(id, [ok, no]); ws.send(JSON.stringify({id, method, params, ...(s ? {sessionId: s} : {})})); });
const api = async p => (await fetch(`http://127.0.0.1:${PORT}${p}`)).text(), hm = t => new Date((t + 19800) * 1000).toISOString().slice(11, 21);
async function one(j) {
  const [W, H] = (j.size || '1536x864').split('x').map(Number), name = j.name, sid = name + '_' + process.pid, log = fs.createWriteStream(path.join(OUT, name + '.jsonl')), texts = {}, E = []; let S, tg, ctx, sc, o, at = 0;
  const js = async e => { const r = await send('Runtime.evaluate', {expression: e, returnByValue: true, awaitPromise: true}, S); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' in ' + e.slice(0, 120)); return r.result.value; };
  const shot = async (file, full) => { await js('window.__vt.paint()'); const r = await send('Page.captureScreenshot', {format: 'jpeg', quality: 72, ...(full ? {captureBeyondViewport: true, clip: {x: 0, y: 0, width: W, height: await js('Math.min(9000,document.documentElement.scrollHeight)'), scale: 1}} : {})}, S); fs.writeFileSync(file, Buffer.from(r.data, 'base64')); };
  const tab = async () => { tg = (await send('Target.createTarget', {url: 'about:blank', browserContextId: ctx, newWindow: true, width: W, height: H})).targetId; S = (await send('Target.attachToTarget', {targetId: tg, flatten: true})).sessionId; errs.set(S, E); await send('Runtime.enable', {}, S); await send('Page.enable', {}, S); await send('Network.enable', {}, S); await send('Emulation.setDeviceMetricsOverride', {width: W, height: H, deviceScaleFactor: 1, mobile: false}, S); await send('Emulation.setFocusEmulationEnabled', {enabled: true}, S); sc = null; };
  const flush = async () => log.write(await js('JSON.stringify(window.__k2.take())') + '\n');
  const load = async t => {                                        // the page opens (again) at this second
    const off = Number(await api(`/k2/off?sid=${sid}&t=${t}`)), e0 = t - o.t0, inside = k => (j.plan?.[k] || []).some(([a, s]) => e0 >= a && e0 < a + s), net = inside('down') ? 'down' : inside('stall') ? 'stall' : 'up'; if (sc) await send('Page.removeScriptToEvaluateOnNewDocument', {identifier: sc}, S);
    sc = (await send('Page.addScriptToEvaluateOnNewDocument', {source: VCLOCK.replaceAll('__SID__', sid).replaceAll('__START__', String(t)).replaceAll('__OFF__', String(off)).replaceAll('__NET__', net).replaceAll('__REFUSED__', String(j.refused ?? 2000)) + (j.before ? '\n;' + j.before : '')}, S)).identifier;
    await send('Page.navigate', {url: `http://127.0.0.1:${PORT}/`}, S); for (let i = 0; i < 1200; i++) { await sleep(100); try { if (await js(`document.readyState==="complete"&&!!window.__vt&&Math.abs(window.__vt.now-${t})<.5&&!!document.querySelector('#liveCard')`)) break; } catch {} }
    try { for (const p of (await send('SystemInfo.getProcessInfo')).processInfo) up(p.id); } catch {} const x = await js(INPAGE); await js(EYE); at = t; return x; };
  const run = async t => { while (at < t - .001) { const to = Math.min(t, at + 5); await js(`window.__vt.run(${to})`); at = to; await flush(); } };
  try {
    ctx = (await send('Target.createBrowserContext')).browserContextId; await tab();
    o = JSON.parse(await api(`/k2/open?sid=${sid}&scenario=${j.scenario}${Object.entries(j.q || {}).map(([k, v]) => `&${k}=${v}`).join('')}${j.plan ? '&plan=' + encodeURIComponent(JSON.stringify(j.plan)) : ''}`));
    const r0 = performance.now(), from = Math.max(o.start, o.t0 + (j.open ?? -60)); if (from > o.start) await api(`/k2/next?sid=${sid}&from=${from - .01}&to=${from}`);
    say(name, 'opens at', hm(from), 'scenario starts', hm(o.t0), 'observer warm in', ((performance.now() - r0) / 1000).toFixed(0), 's'); await load(from);
    const acts = [...(j.acts || []), ...(j.pics || []).map(x => ({at: x, do: 'shot'})), ...(j.texts || []).map(x => ({at: x, do: 'text'}))].map((a, i) => ({...a, i, t: o.t0 + a.at})).sort((a, b) => a.t - b.t || a.i - b.i);
    for (const a of acts) { await run(a.t); const label = hm(a.t).slice(0, 8).replace(/:/g, '');
      if (a.do === 'f5') { await flush(); log.write(JSON.stringify({act: 'f5', t: a.t}) + '\n'); await load(a.t + (a.gone ?? .8)); }
      else if (a.do === 'reopen') { await flush(); log.write(JSON.stringify({act: 'reopen', t: a.t, gone: a.gone ?? 5}) + '\n'); await send('Target.closeTarget', {targetId: tg}); await api(`/k2/next?sid=${sid}&from=${a.t + (a.gone ?? 5) - .01}&to=${a.t + (a.gone ?? 5)}`); await tab(); await load(a.t + (a.gone ?? 5)); }
      else if (a.do === 'hide' || a.do === 'show') { await js(`window.__vt.hide(${a.do === 'hide'})`); log.write(JSON.stringify({act: a.do, t: a.t}) + '\n'); }
      else if (a.do === 'js') { const v = await js(a.js); say(name, hm(a.t), 'js', a.js.slice(0, 70), '->', JSON.stringify(v)?.slice(0, 300)); log.write(JSON.stringify({act: 'js', t: a.t, v}) + '\n'); }
      else if (a.do === 'shot') await shot(path.join(PIC, `${name}_${a.tag || label}.jpg`), a.full);
      else if (a.do === 'text') texts[a.at] = await js('window.__k2.text()');
    }
    if (j.until != null) await run(o.t0 + j.until); fs.writeFileSync(path.join(OUT, name + '_texts.json'), JSON.stringify(texts));
    fs.writeFileSync(path.join(OUT, name + '_end.json'), JSON.stringify({t0: o.t0, start: from, end: at, panels: await js('window.__k2.panels()'), st: await js('window.__k2.st'), asked: await js('window.__vt.asked'), tries: await js('window.__vt.tries'), net: await js('window.__vt.net'), storage: await js('(()=>{const o={};try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);o["L "+k]=localStorage.getItem(k).length;}}catch(e){o.L=String(e)}try{for(let i=0;i<sessionStorage.length;i++){const k=sessionStorage.key(i);o["S "+k]=sessionStorage.getItem(k).length;}}catch(e){o.S=String(e)}return o})()')}));
    say(name, 'DONE to', hm(at), 'in', ((performance.now() - r0) / 1000).toFixed(0), 's; messages', E.length);
  } catch (e) { say(name, 'FAILED at', hm(at), e.stack.slice(0, 700)); code = 1; }
  log.end(); fs.writeFileSync(path.join(OUT, name + '_errors.json'), JSON.stringify(E.slice(0, 400), null, 1));
  try { await send('Target.closeTarget', {targetId: tg}); await send('Target.disposeBrowserContext', {browserContextId: ctx}); } catch {} try { await api('/k2/close?sid=' + sid); } catch {}
}
try {
  for (let i = 0; i < 300; i++) { await sleep(100); try { await api('/k2/info?sid=x'); break; } catch {} }
  let ver; for (let i = 0; i < 900 && !ver; i++) { await sleep(100); try { ver = await (await fetch(`http://127.0.0.1:${CP}/json/version`)).json(); } catch {} } if (!ver) throw Error('Chrome did not start');
  ws = new WebSocket(ver.webSocketDebuggerUrl); await new Promise((a, b) => { ws.onopen = a; ws.onerror = b; });
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const x = wait.get(d.id); wait.delete(d.id); d.error ? x[1](Error(d.error.message)) : x[0](d.result); return; } const E = errs.get(d.sessionId); if (!E) return; const t = new Date(Date.now() + 19800000).toISOString().slice(11, 19);
    if (d.method === 'Runtime.exceptionThrown') E.push('EXC ' + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).slice(0, 600)); else if (d.method === 'Runtime.consoleAPICalled') E.push(d.params.type + ': ' + d.params.args.map(a => a.value ?? a.description).join(' ').slice(0, 600)); };
  const left = [...JOBS]; await Promise.all(Array.from({length: Math.min(PAR, left.length)}, async () => { while (left.length) await one(left.shift()); }));
} catch (e) { say('FAILED', e.stack); code = 1; }
try { await Promise.race([send('Browser.close'), sleep(1500)]); } catch {} await sleep(500);
try { execFileSync('powershell', ['-NoProfile', '-Command', `Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_k2_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`], {stdio: 'ignore', timeout: 60000}); } catch {}
chrome.kill(); server.kill('SIGTERM'); await sleep(400); try { fs.rmSync(profile, {recursive: true, force: true, maxRetries: 8, retryDelay: 250}); } catch {} say('all jobs done, code', code); process.exit(code);
