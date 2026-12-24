// What every key, button and pad does: the page of the garage, the pause and the settings, and the few lines shown at the start of a run.
import { T } from '../core/lang.ts';
import { icon, type Icon } from './icons.ts';

export type Device = 'keys' | 'pad' | 'touch';
type Row = [string, string];
const KEYS: Row[] = [
  ['W / ↑', T('踩油门')], ['S / ↓', T('踩刹车、倒车')], ['A D / ← →', T('转向')], [T('空格'), T('手刹漂移')], ['Shift / X', T('喷氮气')], ['E', T('放烟雾')], ['F', T('熄火 / 点火')], ['C', T('镜头')], ['B', T('按喇叭')],
  ['G', T('破门换车')], ['Q', T('存入暗格')], ['H', T('应急送油')], ['T', T('拖车')], ['Esc / P', T('暂停游戏')], ['M', T('静音')], ['K', T('收起操作提示')], ['0', T('拍照模式')], ['F5', T('晴天')], ['F6', T('下雨')],
];
const LEFT: Row[] = [['LT · L2', T('踩刹车、倒车')], ['LB · L1', T('放烟雾')], [T('左摇杆'), T('转向')], ['L3', T('按喇叭')], ['✚ ↑', T('应急送油')], ['✚ ↓', T('拖车')], ['✚ ←', T('存入暗格')], ['✚ →', T('破门换车')]];
const RIGHT: Row[] = [['RT · R2', T('踩油门')], ['RB · R1', T('喷氮气')], ['B · ○', T('喷氮气')], ['A · ✕', T('手刹漂移')], ['X · □', T('熄火 / 点火')], ['Y · △', T('镜头')], ['☰', T('暂停游戏')], ['⧉', T('静音')], ['R3', T('收起操作提示')]];
const TOUCH: [Icon, string][] = [
  ['gas', T('踩油门')], ['brake', T('踩刹车、倒车')], ['drift', T('手刹漂移')], ['nitro', T('喷氮气')], ['smoke', T('放烟雾，挡住警察')], ['engine', T('熄火躲藏，再按点火')], ['camera', T('镜头')], ['pause', T('暂停游戏')],
];
const list = (r: Row[]) => `<dl class="keys2">${r.map(([k, t]) => `<div class="${t === T('喷氮气') ? 'hot' : ''}"><dt>${k}</dt><dd>${t}</dd></div>`).join('')}</dl>`;
/** A pad from the front; the nitro buttons are filled. */
const PAD = `<svg class="padpic" viewBox="0 0 240 170" aria-hidden="true"><path class="s" d="M58 34h30M152 34h30"/><path class="hot" d="M150 30q22-4 36 8"/><path class="b" d="M62 40c-20 2-28 16-36 52-6 28-8 56 10 60 16 3 24-18 38-30h92c14 12 22 33 38 30 18-4 16-32 10-60-8-36-16-50-36-52-10-1-14 6-24 6H86c-10 0-14-7-24-6z"/>
<circle class="b" cx="66" cy="74" r="14"/><circle class="b" cx="66" cy="74" r="8"/><circle class="b" cx="148" cy="106" r="13"/><path class="b" d="M86 94h10v8h8v10h-8v8H86v-8h-8v-10h8z"/>
<circle class="b" cx="176" cy="90" r="8"/><circle class="hot" cx="192" cy="74" r="8"/><circle class="b" cx="160" cy="74" r="8"/><circle class="b" cx="176" cy="58" r="8"/><circle class="b" cx="106" cy="72" r="4"/><circle class="b" cx="132" cy="72" r="4"/>
<g class="t"><text x="176" y="93.500">A</text><text class="on" x="192" y="77.500">B</text><text x="160" y="77.500">X</text><text x="176" y="61.500">Y</text></g></svg>`;

export function controlsPage(d: Device): string {
  const tab = (k: Device, n: string) => `<button class="${k === d ? 'on' : ''}" data-act="controls:${k}">${n}</button>`;
  const body = d === 'keys' ? list(KEYS)
    : d === 'pad' ? `<div class="padrow">${list(LEFT)}${PAD}${list(RIGHT)}</div>`
      : `<div class="touchrow"><div class="slide"><b>${icon('left')}${icon('right')}</b><p>${T('左手拇指左右滑动转向')}</p></div><dl class="keys2">${TOUCH.map(([i, t]) => `<div class="${i === 'nitro' ? 'hot' : ''}"><dt>${icon(i)}</dt><dd>${t}</dd></div>`).join('')}</dl></div><p class="fine">${T('拇指从油门滑到漂移或氮气，能两个一起按。送油、拖车、破门的按钮能用时才出现。')}</p>`;
  return `<h1>${T('操作说明')}</h1><div class="seg">${tab('keys', T('键盘'))}${tab('pad', T('手柄'))}${tab('touch', T('触屏'))}</div>${body}`;
}
/** The few lines behind the tab in the corner. */
export function startTips(d: Device): string {
  const r: Row[] = d === 'pad' ? [['RT', T('踩油门')], ['LT', T('踩刹车、倒车')], ['A', T('手刹漂移')], ['B / RB', T('喷氮气')], ['LB', T('放烟雾')], ['Y', T('换镜头，含车内')], ['☰', T('暂停和全部操作')]]
    : [['W A S D', T('驾驶')], [T('空格'), T('手刹漂移')], ['Shift / X', T('喷氮气')], ['E', T('放烟雾')], ['C', T('换镜头，含车内')], ['Esc', T('暂停和全部操作')]];
  return list(r);
}
