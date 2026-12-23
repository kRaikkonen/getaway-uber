// dev/city.html?data=<folder>: looks at a bake that is not published yet. What that folder lacks still comes from public/city.
const dir = new URLSearchParams(location.search).get('data');
if (dir) {
  const plain = window.fetch.bind(window);
  window.fetch = async (a: any, b?: any) => { if (typeof a === 'string' && a.startsWith('/city/')) { const r = await plain(dir + a.slice(6), b); if (r.ok && !(r.headers.get('content-type') ?? '').includes('html')) return r; } return plain(a, b); };
}
export {};
