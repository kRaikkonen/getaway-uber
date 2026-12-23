// A dev server that never reloads the page (for long test runs while others edit): npx vite --config tools/vite.still.ts
import { defineConfig } from 'vite';
export default defineConfig({ root: 'D:/rally/Getaway', cacheDir: 'node_modules/.vite-still', server: { port: 5181, strictPort: true, host: '127.0.0.1', hmr: false, watch: null } });
