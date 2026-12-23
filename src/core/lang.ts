// The page's language: English, or the Chinese it was written in. T('中文') and T`中文 ${x}` give the text in it; the Chinese itself is the key
// (src/core/en.ts, {0} {1} for the values). The choice is made once, at the start: to change it the page starts again.
import { EN } from './en.ts';
const KEY = 'getaway.lang';
export type Lang = 'en' | 'zh';
export const LANG: Lang = (() => {
  if (typeof location === 'undefined') return 'zh';   // the tests read the Chinese
  const q = new URLSearchParams(location.search).get('lang'); if (q === 'zh' || q === 'en') return q;
  try { return localStorage.getItem(KEY) === 'zh' ? 'zh' : 'en'; } catch { return 'en'; }
})();
if (LANG === 'zh' && typeof document !== 'undefined') document.documentElement.lang = 'zh-CN';
export function setLang(l: Lang): void { if (l === LANG) return; try { localStorage.setItem(KEY, l); } catch { /* private mode */ } const u = new URL(location.href); u.searchParams.delete('lang'); location.replace(u); }
export const missing = new Set<string>();
const look = (k: string): string => {
  const e = EN[k]; if (e !== undefined) return e; const t = k.trim(), f = EN[t]; if (f !== undefined) return k.replace(t, () => f);
  if (/[一-鿿]/.test(k) && !missing.has(k)) { missing.add(k); console.warn('[lang]', k); } return k;
};
const keys = new WeakMap<TemplateStringsArray, string>();
export function T(s: string | TemplateStringsArray, ...v: unknown[]): string {
  if (typeof s === 'string') return LANG === 'zh' ? s : look(s);
  let k = keys.get(s); if (k === undefined) { k = s.reduce((a, b, i) => a + (i ? `{${i - 1}}` : '') + b, ''); keys.set(s, (k = LANG === 'zh' ? k : look(k))); }
  return k.replace(/\{(\d)\}/g, (_, i) => String(v[+i]));
}
