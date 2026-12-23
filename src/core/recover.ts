// When the phone takes the GPU away (memory, a long stay in the background) no picture can be drawn any more: the page starts itself again, lighter
// every time. When it closes the whole page instead, nobody is told: a pulse left behind says so at the next start.
import { T } from './lang.ts';
import { held } from './tally';
const KEY = 'getaway.lost2', PULSE = 'getaway.pulse', DAY = 864e5;   // 2: what was lost before the pictures were compressed counts no more
interface Loss { t: number; why: string; at: string; mem?: string }
const get = <T>(k: string, none: T): T => { try { return JSON.parse(localStorage.getItem(k) ?? 'null') ?? none; } catch { return none; } };
const put = (k: string, v: unknown) => { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode */ } };
const read = () => (typeof localStorage === 'undefined' ? [] : get<Loss[]>(KEY, []).filter((l) => Date.now() - l.t < DAY));
/** The page before this one ended without a word, seconds ago: the system closed it. */
const cut: (Loss & { t: number }) | null = (() => { if (typeof localStorage === 'undefined') return null; const p = get<Loss | null>(PULSE, null); put(PULSE, null); if (!p || Date.now() - p.t > 15e3) return null; const l = { t: Date.now(), why: T('页面被系统关掉'), at: p.at, mem: p.mem }; put(KEY, [...read(), l].slice(-6)); return l; })();
/** 0: all is well; 1: lost once in the last day: fewer pixels; 2: more often: half the pixels, no smoothing of edges by four samples. ?strain= for tests. */
export const strain = (() => { const q = typeof location === 'undefined' ? null : new URLSearchParams(location.search).get('strain'); return q !== null ? Math.min(2, +q) : Math.min(2, read().length); })();
/** What ended the last page, for the loading screen; '' when nothing did in the last ten minutes. */
export const lastEnd = () => { const l = read().pop(); return l && Date.now() - l.t < 6e5 ? T`上次：${l.at} · ${l.why}${l.mem ? ` · ${l.mem}` : ''}` : ''; };
export const wasCut = !!cut;
/** Leaves a pulse every two seconds while the page is seen (phones only). */
export function pulse(at: () => string): void {
  const beat = () => { if (!dead && !document.hidden) put(PULSE, { t: Date.now(), why: '', at: at(), mem: held() }); }, stop = () => put(PULSE, null);
  beat(); setInterval(beat, 2000); addEventListener('pagehide', stop); document.addEventListener('visibilitychange', () => (document.hidden ? stop() : beat()));
}
/** User, 12-23: an iPhone 15 lost the GPU in Safari until the apps in the background were closed. */
const phone = () => /iPhone|iPad|Android/.test(navigator.userAgent);
let dead = false; export const isDead = () => dead;
/** Is this error the picture's end? */
export const isLoss = (e: unknown) => /command encoder|device (is |was )?lost|GPUDevice|GPUCanvasContext/i.test(String((e as Error)?.message ?? e));
export function recover(why: string, at: string): void {
  if (dead) return; dead = true; put(PULSE, null);
  const mem = held(), L = [...read(), { t: Date.now(), why: why.slice(0, 160), at, mem }].slice(-6); put(KEY, L);
  const often = L.filter((l) => Date.now() - l.t < 4 * 60e3).length > 3, d = document.createElement('div');
  d.style.cssText = 'position:fixed;inset:0;z-index:90;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:#05080df0;color:#fff;font:16px/1.6 system-ui;text-align:center;padding:24px';
  d.innerHTML = `<b style="font-size:20px">${often ? T('显卡连续断开了几次') : T('显卡断开了，正在用更省的画面重新进入')}</b><span style="opacity:.75">${often ? T('请截图发给我，关掉其他应用和标签页，再点一下。车和钱都还在。') : T('车和钱都还在。')}</span>${phone() && !often ? `<b style="color:#ff9d2e">${T('手机内存不够：关掉后台的其他应用会更稳定。')}</b>` : ''}<small style="opacity:.6;max-width:36em">${`${at} · ${why.slice(0, 160)} · ${mem}`.replace(/[<&]/g, ' ')}</small>`;
  document.body.append(d); const go = () => location.reload();
  if (often) d.addEventListener('click', go); else if (document.hidden) document.addEventListener('visibilitychange', go, { once: true }); else setTimeout(go, 3500);
}
