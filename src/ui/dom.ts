// Small DOM helpers. Every setter remembers what it wrote last, so a frame that changes nothing touches nothing.
type El = HTMLElement & { $t?: string; $s?: Record<string, string>; $c?: Record<string, boolean> };
export const el = (html: string): HTMLElement => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild as HTMLElement; };
export const q = (root: ParentNode, sel: string) => root.querySelector(sel) as HTMLElement;
export function text(n: HTMLElement, s: string) { const e = n as El; if (e.$t !== s) { e.$t = s; e.textContent = s; } }
export function html(n: HTMLElement, s: string) { const e = n as El; if (e.$t !== s) { e.$t = s; e.innerHTML = s; } }
export function style(n: HTMLElement | SVGElement, k: string, v: string) { const e = n as El, c = (e.$s ??= {}); if (c[k] !== v) { c[k] = v; e.style.setProperty(k, v); } }
export function cls(n: Element, k: string, on: boolean) { const e = n as unknown as El, c = (e.$c ??= {}); if (c[k] !== on) { c[k] = on; n.classList.toggle(k, on); } }
/** A bar 0..1, in steps of 1/200 so that small wobbles cost nothing. */
export const bar = (n: HTMLElement, v: number) => style(n, 'transform', `scaleX(${Math.round(Math.max(0, Math.min(1, v)) * 200) / 200})`);
export const esc = (s: string) => s.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
export const money = (v: number) => (v < 0 ? '-' : '') + '$' + Math.abs(Math.round(v)).toLocaleString('en-US');
export const hex = (c: number) => '#' + (c & 0xffffff).toString(16).padStart(6, '0');
export const clock = (s: number) => { s = Math.max(0, Math.ceil(s)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
/** px in our style sheets means "a pixel of the 852x393 design": n px becomes calc(n * var(--u)); PX stays a real pixel. */
export const sheet = (css: string) => css.replace(/(-?\d*\.?\d+)px/g, (_m, n) => `calc(${n} * var(--u))`).replace(/(\d)PX/g, '$1px');
export function addCss(css: string, id: string) {
  document.getElementById(id)?.remove();
  const s = document.createElement('style'); s.id = id; s.textContent = sheet(css); document.head.append(s);
}
/** Restarts a CSS animation class without a forced layout of the page: the Web Animations clock is reset instead. */
export function replay(n: HTMLElement, name: string) { n.classList.add(name); for (const a of n.getAnimations({ subtree: true })) { a.cancel(); a.play(); } }
/** The design unit --u (1 at 852x393, 1.4 at 1440x900) and the safe-area edges, on the document; both the UI and the touch controls use them. */
export let U = 1;
/** Safe-area edges in CSS pixels: left, right, top, bottom. */
export const SAFE = { l: 16, r: 16, t: 10, b: 12 };
let wired = false;
export function wireScale() {
  if (wired) return; wired = true;
  const d = document.documentElement.style;
  const fit = () => {
    const w = innerWidth, h = innerHeight, land = w >= h;
    U = land ? Math.min(1.7, Math.max(0.78, Math.min(w / 852, h / 393) ** 0.65)) : Math.min(1.5, Math.max(0.8, (w / 430) ** 0.8));
    d.setProperty('--u', U.toFixed(4) + 'px'); d.setProperty('--edge', `calc(${w >= 1100 ? 28 : 16} * var(--u))`);
  };
  for (const [k, v] of [['l', 'left'], ['r', 'right'], ['t', 'top'], ['b', 'bottom']]) d.setProperty('--s' + k, `max(${k === 't' ? 'calc(var(--edge) * .62)' : k === 'b' ? 'calc(var(--edge) * .75)' : 'var(--edge)'}, var(--sa${k}, env(safe-area-inset-${v}, 0px)))`);
  const probe = document.createElement('div'); probe.style.cssText = 'position:fixed;visibility:hidden;pointer-events:none;width:0;height:0;padding:var(--st) var(--sr) var(--sb) var(--sl)'; document.body.append(probe);
  const edges = () => { fit(); const c = getComputedStyle(probe); SAFE.l = parseFloat(c.paddingLeft); SAFE.r = parseFloat(c.paddingRight); SAFE.t = parseFloat(c.paddingTop); SAFE.b = parseFloat(c.paddingBottom); };
  addEventListener('resize', edges); edges();
}
