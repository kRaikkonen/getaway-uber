// Headless Edge with WebGPU, driven over the DevTools protocol: no window needed, several can run side by side.
//   node tools/shot.mjs <url> [--size 852x393] [--dpr 2] [--touch] [--wait 'js expr that becomes truthy'] [--timeout 90]
//        [--do 'js; may await'] [--out shots/name.png] [--do ... --out ...]   (repeated: run in order)
//        [--key KeyW:down] [--sleep ms] [--tap x,y]
// Prints what each --do returns (JSON) and the page's console errors. Exit code 1 if --wait timed out.
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const a = process.argv.slice(2), url = a.shift(), steps = [];
let size = [852, 393], dpr = 1, touch = false, timeout = 90, wait = 'window.__ready', verbose = false, pre = '';
while (a.length) {
  const k = a.shift();
  if (k === '--size') size = a.shift().split('x').map(Number); else if (k === '--dpr') dpr = +a.shift(); else if (k === '--touch') touch = true;
  else if (k === '--timeout') timeout = +a.shift(); else if (k === '--wait') wait = a.shift(); else if (k === '--verbose') verbose = true; else if (k === '--pre') pre = fs.readFileSync(a.shift(), 'utf8');   // --pre file.js: runs before the page's own scripts
  else if (['--do', '--out', '--key', '--sleep', '--tap', '--heap'].includes(k)) steps.push([k.slice(2), a.shift()]);
  else { console.error('unknown', k); process.exit(2); }
}
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'getaway-shot-'));
const p = spawn(EDGE, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--no-default-browser-check',
  '--enable-unsafe-webgpu', '--enable-features=WebGPU,Vulkan', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
  '--autoplay-policy=no-user-gesture-required', `--window-size=${size[0]},${size[1]}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let code = 0;
const quit = async (c) => { try { await send('Browser.close'); } catch {} await sleep(300); try { p.kill(); } catch {} await sleep(300); try { fs.rmSync(dir, { recursive: true, force: true }); } catch {} process.exit(c); };
// never for ever: a page that hangs ends here, and browsers left behind by a killed run (older than 12 minutes) are closed by the next one
setTimeout(() => { console.log('[shot] gave up'); void quit(1); setTimeout(() => process.exit(1), 5000); }, (timeout + 240) * 1000).unref();
for (const d of fs.readdirSync(os.tmpdir())) if (d.startsWith('getaway-shot-') && path.join(os.tmpdir(), d) !== dir) try {
  const o = path.join(os.tmpdir(), d); if (Date.now() - fs.statSync(o).birthtimeMs < 12 * 60e3) continue;
  const [q, w] = fs.readFileSync(path.join(o, 'DevToolsActivePort'), 'utf8').split('\n'), x = new WebSocket(`ws://127.0.0.1:${q}${w}`); x.onopen = () => x.send('{"id":1,"method":"Browser.close"}'); x.onerror = () => {};
} catch {}
let port;
for (let i = 0; i < 100 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(dir, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch {} }
const list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
const ws = new WebSocket(list.find((t) => t.type === 'page').webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let heap = 0; let id = 0; const pend = new Map(), seen = new Map();
function send(method, params = {}) { return new Promise((res, rej) => { const n = ++id; pend.set(n, [res, rej]); ws.send(JSON.stringify({ id: n, method, params })); }); }
const log = (s) => { const n = (seen.get(s) ?? 0) + 1; seen.set(s, n); if (n <= 2) console.log(s); };
ws.onmessage = (e) => {
  const m = JSON.parse(e.data); if (m.method === 'HeapProfiler.addHeapSnapshotChunk') { if (heap) fs.writeSync(heap, m.params.chunk); return; }
  if (m.id) { const q = pend.get(m.id); pend.delete(m.id); m.error ? q[1](new Error(m.error.message)) : q[0](m.result); return; }
  if (m.method === 'Runtime.consoleAPICalled' && (verbose || ['error', 'warning'].includes(m.params.type))) log(`[${m.params.type}] ` + m.params.args.map((x) => x.value ?? x.description ?? '').join(' ').slice(0, 600));
  if (m.method === 'Runtime.exceptionThrown') log('[exception] ' + (m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text).slice(0, 900));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') log('[log] ' + m.params.entry.text.slice(0, 400) + ' ' + (m.params.entry.url ?? ''));
};
await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: size[0], height: size[1], deviceScaleFactor: dpr, mobile: touch });
if (touch) await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
if (pre) await send('Page.addScriptToEvaluateOnNewDocument', { source: pre });
await send('Page.navigate', { url });
const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true, userGesture: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text); return r.result.value; };
const t0 = Date.now(); let ok = false;
while (Date.now() - t0 < timeout * 1000) { await sleep(250); try { if (await ev(`!!(${wait})`)) { ok = true; break; } } catch {} }
if (!ok) { console.log(`[shot] timed out after ${timeout}s waiting for ${wait}`); code = 1; } else console.log(`[shot] ready after ${((Date.now() - t0) / 1000).toFixed(1)}s`);
for (const [k, v] of steps) {
  try {
    if (k === 'do') { const r = await ev(`(async()=>{${/\breturn\b|;/.test(v) ? v : 'return (' + v + ')'}})()`); if (r !== undefined) console.log('[do]', typeof r === 'string' ? r : JSON.stringify(r)); }
    else if (k === 'sleep') await sleep(+v);
    else if (k === 'heap') { heap = fs.openSync(v, 'w'); await send('HeapProfiler.enable'); await send('HeapProfiler.collectGarbage'); await send('HeapProfiler.takeHeapSnapshot', { reportProgress: false }); await sleep(500); fs.closeSync(heap); heap = 0; }   // --heap file: a heap snapshot, read by tools/heaptop.mjs
    else if (k === 'key') { const [c, w] = v.split(':'); const key = c.replace(/^Key|^Digit/, '').toLowerCase(); for (const t of w ? [w] : ['down', 'up']) await send('Input.dispatchKeyEvent', { type: t === 'down' ? 'keyDown' : 'keyUp', code: c, key }); }
    else if (k === 'tap') { const [x, y] = v.split(',').map(Number); if (touch) { await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await sleep(80); await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); } else for (const t of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type: t, x, y, button: 'left', clickCount: 1 }); }
    else if (k === 'out') { const r = await send('Page.captureScreenshot', { format: v.endsWith('.jpg') ? 'jpeg' : 'png', ...(v.endsWith('.jpg') ? { quality: 88 } : {}) }); fs.mkdirSync(path.dirname(v), { recursive: true }); fs.writeFileSync(v, Buffer.from(r.data, 'base64')); console.log('[out]', v); }
  } catch (e) { console.log(`[${k} failed]`, e.message.slice(0, 900)); code = 1; }
}
await quit(code);
