// Makes site/ from dist_next (the build tools/release.sh has just tried and copied): node tools/site.mjs. Then tools/deploy.sh in WSL.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const S = 'dist_next', D = 'site', LIMIT = 7 * 2 ** 20, key = /VITE_GOOGLE_MAPS_KEY=(\S+)/.exec(fs.existsSync('.env.local') ? fs.readFileSync('.env.local', 'utf8') : '')?.[1];
if (!fs.existsSync(S + '/index.html')) throw new Error('dist_next is missing: run tools/release.sh first');
if (!fs.readFileSync(S + '/index.html').equals(fs.readFileSync('dist/index.html'))) throw new Error('dist_next is not the released build');
fs.rmSync(D, { recursive: true, force: true }); fs.cpSync(S, D, { recursive: true });
const parts = {}, tags = {}; let files = 0, bytes = 0;
(function walk(d) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name); if (e.isDirectory()) { walk(p); continue; }
    const b = fs.readFileSync(p); files++; bytes += b.length;
    if ((key && b.includes(key)) || /AIza[0-9A-Za-z_-]{30}/.test(b.toString('latin1'))) throw new Error('a Google key is in ' + p);
    if (/\.env|invite|play_google|\.map$/i.test(p)) throw new Error('not for the site: ' + p);
    const url = '/' + path.relative(D, p).split(path.sep).join('/'); if (b.length > 20000 && !/^\/(assets|index)/.test(url)) tags[url] = crypto.createHash('sha1').update(b).digest('hex').slice(0, 10);
    if (b.length <= LIMIT) continue;
    const n = Math.ceil(b.length / LIMIT); for (let i = 0; i < n; i++) fs.writeFileSync(`${p}.part${i}`, b.subarray(i * LIMIT, (i + 1) * LIMIT)); fs.unlinkSync(p); parts['/' + path.relative(D, p).split(path.sep).join('/')] = [n, crypto.createHash('sha1').update(b).digest('hex').slice(0, 16)];
  }
})(D);
fs.writeFileSync(D + '/parts.json', JSON.stringify(parts)); fs.writeFileSync(D + '/tags.json', JSON.stringify(tags)); fs.writeFileSync(D + '/_headers', '/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n');
console.log(files, 'files', (bytes / 2 ** 20).toFixed(0), 'MiB, cut:', JSON.stringify(parts));
