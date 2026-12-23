// node tools/serve.mjs <folder> <port>: a plain static server on this machine only.
import http from 'http'; import fs from 'fs'; import path from 'path';
const D = path.resolve(process.argv[2]), T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.wasm': 'application/wasm' };
http.createServer((q, r) => {
  let u; try { u = decodeURIComponent(q.url.split('?')[0]); } catch { r.statusCode = 400; return r.end(); }
  const f = path.join(D, u === '/' ? 'index.html' : u);
  if (!f.startsWith(D) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.statusCode = 404; return r.end(); }
  r.setHeader('Content-Type', T[path.extname(f)] ?? 'application/octet-stream'); r.setHeader('Content-Length', fs.statSync(f).size); fs.createReadStream(f).pipe(r);
}).listen(+process.argv[3], '127.0.0.1');
