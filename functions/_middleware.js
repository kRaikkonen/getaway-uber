// The invitation gate. https://<site>/?k=<code> opens the game and sets a cookie; the address keeps the code, so that a page
// put on the iPhone's home screen (its cookies are its own) opens too. Without code or cookie: 403. Without the secret INVITE: 503.
// Pages takes at most 25 MiB a file: tools/site.mjs cuts larger ones into <name>.part0.. and lists them here through parts.json.
let parts;
export async function onRequest({ request, env, next }) {
  const K = env.INVITE, hide = { 'X-Robots-Tag': 'noindex, nofollow', 'Referrer-Policy': 'no-referrer' }, url = new URL(request.url);
  if (!K) return new Response('Not configured.', { status: 503, headers: hide });
  const c = (request.headers.get('Cookie') || '').split(/;\s*/).find((x) => x.startsWith('gk=')); let v = ''; try { v = c ? decodeURIComponent(c.slice(3)) : ''; } catch { /* a broken cookie */ }
  const fresh = url.searchParams.get('k') === K;
  if (!fresh && v !== K) return new Response('请用完整的邀请链接打开。', { status: 403, headers: { ...hide, 'Content-Type': 'text/plain; charset=utf-8' } });
  parts ??= await env.ASSETS.fetch(new URL('/parts.json', url)).then((r) => r.json());
  const [n, tag] = parts[url.pathname] || []; let res; const etag = `"${tag}"`, keep = { 'Cache-Control': 'private, max-age=0, must-revalidate', ETag: etag };      // asked again each time, sent again only when changed
  if (n && (request.headers.get('If-None-Match') || '').includes(etag)) res = new Response(null, { status: 304, headers: keep });
  else if (n) {
    const { readable, writable } = new TransformStream();
    (async () => { for (let i = 0; i < n; i++) { const r = await env.ASSETS.fetch(new URL(`${url.pathname}.part${i}`, url)); if (!r.ok) throw new Error('part'); await r.body.pipeTo(writable, { preventClose: true }); } await writable.close(); })().catch((e) => writable.abort(e));
    res = new Response(readable, { headers: { 'Content-Type': 'application/octet-stream', ...keep } });
  } else { const r = await next(); res = new Response(r.body, r); }
  for (const [a, b] of Object.entries(hide)) res.headers.set(a, b);
  if (fresh) res.headers.set('Set-Cookie', `gk=${encodeURIComponent(K)}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Lax`);
  return res;
}
