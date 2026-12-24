import { defineConfig } from 'vite';
import fs from 'node:fs';
/** The map editor (dev/edit.html) saves here, on this computer's own dev server alone: public/city/edits.json and nothing else. */
const edits = { name: 'map-edits', apply: 'serve' as const, configureServer(server: any) {
  server.middlewares.use('/__edits', (q: any, r: any) => {
    const end = (code: number, text = '') => { r.statusCode = code; r.end(text); }, file = 'public/city/edits.json'; if (q.method !== 'POST' || q.headers.origin !== `http://${q.headers.host}` || !/json/.test(q.headers['content-type'] ?? '')) return end(403);
    let b = ''; q.setEncoding('utf8'); q.on('data', (d: string) => { b += d; if (b.length > 2e7) q.destroy(); }); q.on('end', () => {
      try {
        const { text, base } = JSON.parse(b), flat = (s: string) => JSON.stringify(JSON.parse(s)); if (JSON.parse(text).v !== 1) return end(400);
        if (fs.existsSync(file)) { const now = fs.readFileSync(file, 'utf8'); if (flat(now) !== flat(base)) return end(409); } fs.writeFileSync(file + '.new', text); fs.renameSync(file + '.new', file); end(200);
      } catch (e) { end(500, String(e)); }
    });
  });
} };
export default defineConfig({
  plugins: [edits],
  server: { port: 5180, strictPort: true, host: '127.0.0.1', watch: { ignored: ['**/ref/**', '**/shots/**', '**/tools/**'] } },
  build: { target: 'es2022', rollupOptions: { input: { main: 'index.html' } } },
});
