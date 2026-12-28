// K5: opens recorded stretches on their own stepped clock (sim.mjs, vclock.js after K1 and K2) and looks at chosen seconds in several window sizes.
//   node drive.mjs jobs/NAME.json [--par 2] [--only a,b] [--static DIR]
// job: {name, scenario, q:{}, plan:{}, open:-60, before:'js', fonts:0|1, looks:[{at, tag, sizes:["1366x768@1"], js, open:'folds', full:true, vision:'deuteranopia', text:true}]}   times: seconds after the scenario's own start
import {spawn, execFileSync} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; }, sleep = ms => new Promise(r => setTimeout(r, ms));
let JOBS = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); if (arg('only')) JOBS = JOBS.filter(j => arg('only').split(',').includes(j.name));
const PAR = Number(arg('par', '2')), PORT = 8871, CP = 9871, OUT = path.join(HERE, 'logs'), PIC = path.join(HERE, 'pics'), WORK = path.join(HERE, 'work'), tag = path.basename(process.argv[2], '.json'); for (const d of [OUT, PIC, WORK]) fs.mkdirSync(d, {recursive: true});
const say = (...a) => { const l = new Date(Date.now() + 19800000).toISOString().slice(11, 19) + ' ' + a.join(' '); console.log(l); fs.appendFileSync(path.join(OUT, tag + '.progress'), l + '\n'); };
const LOOK = fs.readFileSync(path.join(HERE, 'look.js'), 'utf8'), VCLOCK = fs.readFileSync(path.join(HERE, 'vclock.js'), 'utf8'), up = pid => { try { os.setPriority(pid, os.constants.priority.PRIORITY_ABOVE_NORMAL); } catch {} };
const profile = path.join(WORK, 'chrome_mc2_' + process.pid); fs.mkdirSync(profile, {recursive: true});
const server = spawn(process.execPath, [path.join(HERE, 'sim.mjs'), '--work', path.join(WORK, 'sim'), '--static', arg('static', path.resolve(HERE, '../../../../apex/static'))], {stdio: ['ignore', fs.openSync(path.join(OUT, tag + '_server.log'), 'w'), fs.openSync(path.join(OUT, tag + '_server.err'), 'w')]}); up(server.pid);
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--remote-debugging-port=' + CP, '--user-data-dir=' + profile, '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--mute-audio', '--hide-scrollbars', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--window-size=1536,864', 'about:blank'], {stdio: 'ignore'}); up(chrome.pid);
fs.writeFileSync(path.join(WORK, 'mine.json'), JSON.stringify({server: server.pid, chrome: chrome.pid, driver: process.pid}));
let ws, n = 0, code = 0; const wait = new Map(), errs = new Map();
const send = (method, params = {}, s) => new Promise((ok, no) => { const id = ++n; wait.set(id, [ok, no]); ws.send(JSON.stringify({id, method, params, ...(s ? {sessionId: s} : {})})); });
const api = async p => (await fetch(`http://127.0.0.1:${PORT}${p}`)).text(), hm = t => new Date((t + 19800) * 1000).toISOString().slice(11, 21);
const size = x => { const m = /^(\d+)x(\d+)(?:@([\d.]+))?$/.exec(x), z = +(m[3] || 1); return {w: Math.floor(m[1] / z), h: Math.floor(m[2] / z), z, name: x.replace('@', 'z').replace('.', '')}; };
async function one(j) {
  const name = j.name, sid = name + '_' + process.pid, E = [], seen = {}; let S, tg, ctx, o, at = 0, cur = '';
  const js = async e => { const r = await send('Runtime.evaluate', {expression: e, returnByValue: true, awaitPromise: true}, S); if (r.exceptionDetails) throw Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text) + ' in ' + e.slice(0, 160)); return r.result.value; };
  const setSize = async x => { if (cur === x) return; cur = x; const z = size(x); await send('Emulation.setDeviceMetricsOverride', {width: z.w, height: z.h, deviceScaleFactor: z.z, mobile: false}, S); };
  const shot = async (file, full, q = 76) => { await js('window.__vt.paint()'); const W = await js('innerWidth'); const r = await send('Page.captureScreenshot', {format: 'jpeg', quality: q, ...(full ? {captureBeyondViewport: true, clip: {x: 0, y: 0, width: W, height: await js('Math.min(12000,document.documentElement.scrollHeight)'), scale: 1}} : {})}, S); fs.writeFileSync(file, Buffer.from(r.data, 'base64')); };
  const run = async t => { while (at < t - .001) { const to = Math.min(t, at + 5); await js(`window.__vt.run(${to})`); at = to; } };
  try {
    ctx = (await send('Target.createBrowserContext')).browserContextId; tg = (await send('Target.createTarget', {url: 'about:blank', browserContextId: ctx, newWindow: true, width: 1536, height: 864})).targetId; S = (await send('Target.attachToTarget', {targetId: tg, flatten: true})).sessionId; errs.set(S, E);
    await send('Runtime.enable', {}, S); await send('Page.enable', {}, S); await send('Network.enable', {}, S); await setSize(j.size || '1536x864'); await send('Emulation.setFocusEmulationEnabled', {enabled: true}, S);
    o = JSON.parse(await api(`/k5/open?sid=${sid}&scenario=${j.scenario}${Object.entries(j.q || {}).map(([k, v]) => `&${k}=${encodeURIComponent(v)}`).join('')}${j.plan ? '&plan=' + encodeURIComponent(JSON.stringify(j.plan)) : ''}`));
    const r0 = performance.now(), from = Math.max(o.start, o.t0 + (j.open ?? -60)); if (from > o.start) await api(`/k5/next?sid=${sid}&from=${from - .01}&to=${from}`);
    say(name, 'opens at', hm(from), 'start', hm(o.t0), 'end', hm(o.t1), 'warm in', ((performance.now() - r0) / 1000).toFixed(0), 's');
    const off = Number(await api(`/k5/off?sid=${sid}&t=${from}`));
    await send('Page.addScriptToEvaluateOnNewDocument', {source: VCLOCK.replaceAll('__SID__', sid).replaceAll('__START__', String(from)).replaceAll('__OFF__', String(off)).replaceAll('__NET__', 'up').replaceAll('__REFUSED__', '2000') + (j.before ? '\n;' + j.before : '')}, S);
    await send('Page.navigate', {url: `http://127.0.0.1:${PORT}/${j.fonts === 0 ? '?nofont=1' : ''}`}, S); for (let i = 0; i < 1200; i++) { await sleep(100); try { if (await js(`document.readyState==="complete"&&!!window.__vt&&!!document.querySelector('#liveCard')`)) break; } catch {} }
    try { for (const p of (await send('SystemInfo.getProcessInfo')).processInfo) up(p.id); } catch {} at = from; await js(LOOK);
    for (const a of (j.looks || []).map((x, i) => ({...x, i, t: o.t0 + x.at})).sort((a, b) => a.t - b.t || a.i - b.i)) {
      await run(a.t); const label = `${name}_${a.tag || hm(a.t).slice(0, 8).replace(/:/g, '')}`;
      if (a.vision) await send('Emulation.setEmulatedVisionDeficiency', {type: a.vision}, S);
      if (a.js) { const v = await js(a.js); (seen[label] ??= {}).js = v; if (a.log !== false) say(label, 'js', a.js.slice(0, 60).replace(/\n/g, ' '), '->', JSON.stringify(v)?.slice(0, 260)); }
      for (const x of a.sizes || []) { await setSize(x); await run(at + (a.settle ?? .5)); if (a.each) { const v = await js(a.each); (seen[label] ??= {})[x + ' each'] = v; }
        if (a.shot !== false) await shot(path.join(PIC, `${label}_${size(x).name}.jpg`), a.full, a.q);
        if (a.text !== false) (seen[label] ??= {})[x] = JSON.parse(await js('JSON.stringify(window.__look())')); }
      if (a.after) await js(a.after);
      if (a.vision) await send('Emulation.setEmulatedVisionDeficiency', {type: 'none'}, S);
      fs.writeFileSync(path.join(OUT, name + '_seen.json'), JSON.stringify({t0: o.t0, seen}, null, 0));
    }
    say(name, 'DONE to', hm(at), 'in', ((performance.now() - r0) / 1000).toFixed(0), 's; messages', E.length);
  } catch (e) { say(name, 'FAILED at', hm(at), e.stack.slice(0, 700)); code = 1; }
  fs.writeFileSync(path.join(OUT, name + '_errors.json'), JSON.stringify(E.slice(0, 400), null, 1));
  try { await send('Target.closeTarget', {targetId: tg}); await send('Target.disposeBrowserContext', {browserContextId: ctx}); } catch {} try { await api('/k5/close?sid=' + sid); } catch {}
}
try {
  for (let i = 0; i < 300; i++) { await sleep(100); try { await api('/k5/info?sid=x'); break; } catch {} }
  let ver; for (let i = 0; i < 900 && !ver; i++) { await sleep(100); try { ver = await (await fetch(`http://127.0.0.1:${CP}/json/version`)).json(); } catch {} } if (!ver) throw Error('Chrome did not start');
  ws = new WebSocket(ver.webSocketDebuggerUrl); await new Promise((a, b) => { ws.onopen = a; ws.onerror = b; });
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const x = wait.get(d.id); wait.delete(d.id); d.error ? x[1](Error(d.error.message)) : x[0](d.result); return; } const E = errs.get(d.sessionId); if (!E) return;
    if (d.method === 'Runtime.exceptionThrown') E.push('EXC ' + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).slice(0, 600)); else if (d.method === 'Runtime.consoleAPICalled') E.push(d.params.type + ': ' + d.params.args.map(a => a.value ?? a.description).join(' ').slice(0, 600)); };
  const left = [...JOBS]; await Promise.all(Array.from({length: Math.min(PAR, left.length)}, async () => { while (left.length) await one(left.shift()); }));
} catch (e) { say('FAILED', e.stack); code = 1; }
try { await Promise.race([send('Browser.close'), sleep(1500)]); } catch {} await sleep(500);
try { execFileSync('powershell', ['-NoProfile', '-Command', `Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_mc2_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`], {stdio: 'ignore', timeout: 60000}); } catch {}
chrome.kill(); server.kill('SIGTERM'); await sleep(400); try { fs.rmSync(profile, {recursive: true, force: true, maxRetries: 8, retryDelay: 250}); } catch {} say('all jobs done, code', code); process.exit(code);
