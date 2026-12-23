// Takes files from the test page: PUT /name -> shots/astc/name (this machine only)
import http from 'node:http'; import fs from 'node:fs';
http.createServer((q, r) => { r.setHeader('access-control-allow-origin', '*'); r.setHeader('access-control-allow-methods', 'PUT'); if (q.method !== 'PUT') { r.end(); return; } const b = []; q.on('data', (d) => b.push(d)); q.on('end', () => { fs.writeFileSync('shots/astc/' + q.url.slice(1).replace(/[^\w.-]/g, ''), Buffer.concat(b)); r.end('ok'); }); }).listen(5191, '127.0.0.1');
