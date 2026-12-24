// receives the numbers of tools/city/drawn.html: POST /name -> tools/city/.cache/drawn/name; ends by itself
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), '.cache/drawn');
fs.mkdirSync(dir, { recursive: true });
http.createServer((q, r) => { r.setHeader('Access-Control-Allow-Origin', '*'); r.setHeader('Access-Control-Allow-Headers', '*'); if (q.method !== 'POST') return r.end('ok'); const n = path.basename(q.url), f = fs.createWriteStream(path.join(dir, n)); q.pipe(f); f.on('finish', () => { console.log(n); r.end('ok'); }); if (n === 'done') setTimeout(() => process.exit(0), 500); }).listen(5999, '127.0.0.1');
