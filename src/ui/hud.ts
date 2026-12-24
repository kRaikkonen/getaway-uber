// The driving screen: a few lines of type at the top edge, one instrument and the map in the lower corners, the middle left to the street.
import { T } from '../core/lang.ts';
import type { CityQuery, GameEvents, GameView, Tone } from '../core/types.ts';
import type { Bus } from '../core/events.ts';
import { IMPOUND_COST, STREAK_STEP, TOW_COST, rescueCost } from '../game/data.ts';
import type { Input } from '../input/input.ts';
import { bar, clock, cls, el, esc, html, money, q, replay, style, text } from './dom.ts';
import { icon, lootArt, type Icon } from './icons.ts';
import { Markers, Targets, type Projector } from './markers.ts';
import { Cluster } from './cluster.ts';
import { WEATHER_NAMES } from '../render/weather.ts';
import { Pace } from './pace.ts';
import { Radar, type Goal } from './radar.ts';

interface Moment { kind: string; html: string; ms: number; prio: number }

/** The camera's places, in the order of CamMode (vehicle/chaseCam.ts). */
export const CAMERAS = [T('近'), T('远'), T('驾驶座'), T('引擎盖'), T('俯视')];
/** mm:ss.cc, as the rally game's stage clock. */
const runTime = (t: number) => `${String(Math.floor(t / 60)).padStart(2, '0')}:${String(Math.floor(t % 60)).padStart(2, '0')}.${String(Math.floor((t * 100) % 100)).padStart(2, '0')}`;
export class Hud {
  readonly cluster = new Cluster(); private pace = new Pace();
  readonly root: HTMLElement; readonly radar: Radar; private marks = new Markers(); private targets: Targets;
  private $: Record<string, HTMLElement> = {}; private stars: HTMLElement[] = [];
  private shownCash = 0; private t = 0; private lastPursuit = ''; private trunkKey = ''; private lootAt = -99; private trunkN = 0;
  private toasts: { text: string; tone: Tone }[] = []; private toastLeft = 0;
  private moments: Moment[] = []; private momentLeft = 0; private crash = 0; private goldUntil = 0; private rate = 0;
  constructor(city: CityQuery, private input: Input, events: Bus<GameEvents>) {
    this.radar = new Radar(city); this.targets = new Targets(city);
    const star = `<span class="st">${icon('star')}<i>${icon('star')}</i></span>`;
    this.root = el(`<div class="hud">
      <div class="vig"></div><div class="near"><i></i><b></b></div>
      <div class="tl"><div class="row r2"><b class="cash num"></b><b class="mult num"></b><span class="trunk"></span></div>
        <div class="row r1"><div class="stars">${star.repeat(5)}</div><b class="pos num"></b><span class="pur"></span><b class="purp num"></b></div><i class="line"><i></i></i></div>
      <div class="tc"><div class="row">${icon('flag', 'oi')}<b class="od num"></b><b class="ot num"></b></div><span class="ob"></span><i class="line"><i></i></i></div>
      <div class="tr"><div class="sys"><button class="bt pause" aria-label="${T('暂停')}">${icon('pause')}</button><button class="bt mute" aria-label="${T('静音')}">${icon('sound')}</button></div></div>
      <div class="wn"><span class="wi"></span><span class="wt"></span><i class="line"><i></i></i></div>
      <div class="toast"><i></i><span></span></div><div class="slips"></div>
      <div class="bust"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="57"/><circle class="v" cx="60" cy="60" r="57" pathLength="100"/></svg><b>${T('即将被捕')}</b><span>${T('踩油门冲出去')}</span></div>
      <div class="moment"></div><div class="count num"></div></div>`);
    this.root.prepend(this.marks.root);
    const names = ['.vig', '.near', '.tl', '.pos', '.pur', '.purp', '.cash', '.mult', '.trunk', '.tc', '.ob', '.od', '.ot', '.tr', '.wn', '.wi', '.wt', '.toast', '.bust', '.moment', '.count', '.mute', '.pause'];
    for (const n of names) this.$[n.slice(1)] = q(this.root, n);
    Object.assign(this.$, { tll: q(this.root, '.tl .line i'), tcl: q(this.root, '.tc .line i'), wnl: q(this.root, '.wn .line i'), bv: q(this.root, '.bust .v'), nb: q(this.root, '.near b'), tt: q(this.root, '.toast span'), oi: q(this.root, '.tc .row') });
    this.stars = [...this.root.querySelectorAll<HTMLElement>('.st i')];
    this.$.tr.append(this.radar.root); this.root.append(this.cluster.root, this.pace.root);
    this.$.pause.addEventListener('pointerdown', (e) => { e.preventDefault(); input.tap('pause'); });
    this.$.mute.addEventListener('pointerdown', (e) => { e.preventDefault(); input.mute = true; });
    this.wire(events);
  }

  // ------------------------------------------------------------------ events
  private wire(ev: Bus<GameEvents>) {
    ev.on('alert', (a) => this.toast(a.text, a.tone));
    ev.on('banner', (b) => {
      if ((b.big && this.t < this.goldUntil) || b.title === 'GO!') return;   // the jackpot and the start have their own picture
      this.moment(b.big ? { kind: 'big ' + b.tone, ms: 2600, prio: 2, html: `<em></em><h1>${esc(b.title)}</h1><p>${esc(b.sub)}</p><em></em>` } : { kind: 'small ' + b.tone, ms: 1900, prio: 1, html: `<h2>${esc(b.title)}</h2><p>${esc(b.sub)}</p>` });
    });
    ev.on('jackpot', ({ item }) => {
      this.goldUntil = this.t + 1; 
      const red = item.kind === 'relic';
      this.moment({ kind: 'jack ' + (red ? 'red' : 'gold'), ms: 3400, prio: 3, html: `<em></em><div class="jk">${lootArt(item.id)}<div><span>${red ? T('出大红了') : T('出传奇件了')}</span><h1>${esc(item.name)}</h1><p><b class="num">${money(item.value)}</b>${T('在后备箱里，成功撤离才归你')}</p></div></div><em></em>` });
    });
    ev.on('heat', (h) => { if (h.to >= 4.5 && h.from < 4.5) this.moment({ kind: 'big police lock', ms: 3000, prio: 2, html: `<em></em><h1>${T('全城封锁')}</h1><p>${T('4.5 星通缉 · 全城警察都来追你')}</p><em></em>` }); });
    ev.on('crash', (c) => { if (c.player && c.force > 3) this.crash = Math.max(this.crash, Math.min(1, c.force / 16)); });
    ev.on('nearMiss', (n) => { cls(this.$.near, 'l', n.side < 0); cls(this.$.near, 'r', n.side >= 0); text(this.$.nb, T('擦身而过，氮气 +22%')); replay(this.$.near, 'by'); });
    ev.on('dropoff', (d) => { this.toast(`${d.legal ? T('送达') : T('交接完成')}  +${money(d.pay)}${d.mult > 1 ? `  ×${d.mult.toFixed(2)}` : ''}`, 'good', true); replay(this.$.cash, 'pop'); });
    ev.on('countdown', (c) => { text(this.$.count, c.n > 0 ? String(c.n) : 'GO!'); this.$.count.classList.toggle('green', c.n <= 0); replay(this.$.count, 'on'); });
    ev.on('end', (e) => {
      const m = { extracted: ['good', T('成功撤离'), T('人、车、货，全都带出来了')], busted: ['police', T('被捕'), T('这一趟白跑了')], wrecked: ['bad', T('车撞毁了'), T('这台车开不动了')], towed: ['info', T('拖车回库'), ''], 'race-won': ['gold', T('你赢了'), T('他的车，现在归你')], 'race-lost': ['bad', T('你输了'), T('对手赢了这一场')] }[e.outcome];
      this.moments.length = 0; this.momentLeft = 0; this.moment({ kind: 'big ' + m[0], ms: 2600, prio: 9, html: `<em></em><h1>${m[1]}</h1><p>${m[2]}</p><em></em>` });
    });
  }
  /** What the driver just switched, as the rally game shows it: a small label over its new value, at the right. */
  slip(label: string, value: string) {
    const box = q(this.root, '.slips'), old = [...box.children].find((n) => (n as HTMLElement).dataset.l === label); old?.remove(); const n = el(`<div class="slip"><b>${label}</b><span>${value}</span></div>`); n.dataset.l = label; box.append(n); while (box.children.length > 3) box.firstElementChild!.remove(); setTimeout(() => n.remove(), 2400);
  }
  private camWas = -1; private skyWas = ''; private goal: Goal = { at: { x: 0, y: 0, z: 0 }, hue: '', firm: false };
  private switched(v: GameView) {
    const c = v.profile.settings.camera, w = v.weather, sky = WEATHER_NAMES[w.kind]; if (this.camWas >= 0 && c !== this.camWas) this.slip(T('镜头'), CAMERAS[c] ?? ''); this.camWas = c; if (this.skyWas && sky !== this.skyWas) this.slip(T('天气'), sky); this.skyWas = sky;
  }
  toast(s: string, tone: Tone, first = false) {
    if (this.toasts.some((t) => t.text === s) || (this.toastLeft > 0.4 && this.$.tt.textContent === s)) return;
    if (first) { this.toasts.unshift({ text: s, tone }); this.toastLeft = 0; } else this.toasts.push({ text: s, tone });
    if (this.toasts.length > 3) this.toasts.splice(1, 1);
  }
  private moment(m: Moment) { if (m.prio >= 3) { this.moments.unshift(m); this.momentLeft = Math.min(this.momentLeft, 0.12); } else if (this.moments.length < 2) this.moments.push(m); }
  private flow(dt: number) {
    const $ = this.$;
    if (this.toastLeft > 0) { this.toastLeft -= dt; if (this.toastLeft <= 0) cls($.toast, 'on', false); }
    else if (this.toasts.length) { const t = this.toasts.shift()!; text($.tt, t.text); $.toast.dataset.tone = t.tone; replay($.toast, 'on'); $.toast.$c = { on: true }; this.toastLeft = this.toasts.length ? 1.5 : 2.4; }
    if (this.momentLeft > 0) { this.momentLeft -= dt; if (this.momentLeft < 0.22) cls($.moment, 'out', true); if (this.momentLeft <= 0) { $.moment.className = 'moment'; cls(this.root, 'hush', false); } }
    else if (this.moments.length) { const m = this.moments.shift()!; $.moment.$c = {}; $.moment.className = 'moment on ' + m.kind; cls(this.root, 'hush', !m.kind.startsWith('small')); $.moment.innerHTML = m.html; this.momentLeft = m.ms / 1000; }
    if (this.crash > 0) { this.crash = Math.max(0, this.crash - dt * 2.2); style($.vig, 'opacity', (Math.round(this.crash * 20) / 20).toString()); }
  }
  /** Clears what belongs to the last run. */
  reset() { this.camWas = -1; this.skyWas = ''; this.cluster.reset(); this.toasts.length = this.moments.length = 0; this.toastLeft = this.momentLeft = 0; this.crash = 0; this.$.moment.className = 'moment'; cls(this.root, 'hush', false); cls(this.$.toast, 'on', false); this.$.count.classList.remove('on'); this.shownCash = 0; this.trunkKey = '-'; this.trunkN = 0; this.lootAt = -99; }

  // ------------------------------------------------------------------ every frame
  update(dt: number, v: GameView, cam: Projector) {
    this.t += dt; this.flow(dt);
    const $ = this.$, r = v.raid, race = v.race, s = v.survival, p = v.player, set = v.profile.settings, touch = this.input.touch;
    cls(this.root, 'touch', touch); cls(this.root, 'race', !!race); cls(this.root, 'stalled', !!s?.stalled);
    this.targets.update(v); const main = this.targets.main;
    this.marks.update(dt, this.targets, v, cam, touch);
    const G = this.goal; if (main) { G.at = main; G.hue = main.hue; G.firm = !!r?.active || main.icon === 'garage' || main.icon === 'hide'; } this.radar.update(v, main ? G : null, this.t, v.profile.turf.scanner, touch);
    if (r) this.raid(dt, r, main?.d ?? 0);
    if (race) {
      cls($.tl, 'chase', false); cls($.tl, 'cool', false); cls($.tl, 'race', true);
      text($.pos, race.position === 1 ? T('领先') : T('落后')); cls($.pos, 'behind', race.position === 2); text($.pur, T('对手 ') + race.bossName.split(' · ').pop()); text($.purp, '');
      text($.cash, runTime(race.time)); text($.mult, T`检查点 ${Math.min(race.next + 1, race.checkpoints.length)}/${race.checkpoints.length}`); html($.trunk, ''); cls($.mult, 'on', true); bar($.tll, race.next / race.checkpoints.length);
    } else { cls($.tl, 'race', false); }
    if (s) {
      const f = s.fuel / s.tank, d = s.durability / s.durabilityMax, l = s.reliability / 100, n = s.nitro / s.nitroMax;
      const c = this.cluster, mend = r?.repair?.state === 'work' ? r.repair.part : '';   // at a gas station: the part being worked on fills in the accent colour
      c.cell('fuel', f, f < 0.15 ? 2 : f < 0.28 ? 1 : 0); c.cell('nitro', n, 0, p.nitro); c.cell('body', d, d < 0.3 ? 2 : d < 0.6 ? 1 : 0, mend === 'body'); c.cell('engine', l, l < 0.4 ? 2 : l < 0.55 ? 1 : 0, mend === 'engine');
      this.warn(v, f, d);
      const job = r?.active, loose = r && r.safe.length < r.safeSlots && r.trunk.length > 0, n2 = r?.trunk.length ?? 0;
      if (n2 > this.trunkN) this.lootAt = this.t; this.trunkN = n2;
      const im = r?.impound; void job;
      this.input.sync({
        driving: !v.paused && v.phase !== 'result' && v.phase !== 'garage', stalled: s.stalled, crank: s.cranksNeeded ? s.cranks / s.cranksNeeded : 0, nitro: n, smokes: s.smokes,
        impound: im && im.near && !im.taken ? T`破门换传奇车  ${money(im.cost || IMPOUND_COST)}` : '',
        refuel: s.canRescue && s.refuel <= 0 ? T`应急送油  ${money(rescueCost(v.profile))}` : '', tow: s.canTow && s.refuel <= 0 ? T`拖车回库  ${money(TOW_COST)}` : '',
        stash: loose && !(im && im.near && !im.taken) && (this.t - this.lootAt < 14 || Math.abs(p.speed) < 2) ? T('存入车底暗格') : '',
      });
    }
    this.pace.update(dt, race, p.speed); this.cluster.update(dt, v, set.kmh, touch, s?.smokes ?? 0, set.camera === 2, !!race, set.gforce);
    this.muted(set.muted); this.switched(v);
  }
  private muted(m: boolean) { if (this.$.mute.dataset.m !== String(m)) { this.$.mute.dataset.m = String(m); this.$.mute.innerHTML = icon(m ? 'mute' : 'sound'); } }
  private oicon(n: Icon) { if (this.$.tc.dataset.i !== n) { this.$.tc.dataset.i = n; q(this.$.tc, '.oi').outerHTML = icon(n, 'oi'); } }
  private raid(dt: number, r: NonNullable<GameView['raid']>, d: number) {
    const $ = this.$;
    for (let i = 0; i < 5; i++) { const f = Math.round(Math.max(0, Math.min(1, r.heat - i)) * 10) / 10; style(this.stars[i], 'clip-path', `inset(0 ${100 - f * 100}% 0 0)`); }
    const st = r.pursuit === 'CHASE' ? (r.hidden ? T('躲藏中') : T('被追捕')) : r.pursuit === 'COOLDOWN' ? T('消星中') : r.heat > 0.05 ? T('低调行驶') : '';
    text($.pur, st); text($.purp, r.pursuit === 'COOLDOWN' ? Math.round(r.cooldown * 100) + '%' : ''); cls($.tl, 'chase', r.pursuit === 'CHASE'); cls($.tl, 'cool', r.pursuit === 'COOLDOWN'); cls($.tl, 'calm', r.pursuit === 'CLEAR' && r.heat < 0.05);
    bar($.tll, r.pursuit === 'CHASE' ? 1 : r.pursuit === 'COOLDOWN' ? r.cooldown : 0);
    if (this.lastPursuit && this.lastPursuit !== r.pursuit) replay($.pur, 'pop'); this.lastPursuit = r.pursuit;
    this.rate = r.earned - this.shownCash; if (Math.abs(this.rate) > 0.5) this.shownCash += Math.sign(this.rate) * Math.min(Math.abs(this.rate), Math.max(1, Math.abs(this.rate) * 6 * dt + 60 * dt)); else this.shownCash = r.earned;
    text($.cash, money(this.shownCash));
    cls($.mult, 'on', r.streak > 0); text($.mult, `×${(r.mult || 1 + STREAK_STEP * r.streak).toFixed(2)}`); cls($.mult, 'hot', r.mult >= 2);
    const key = r.trunk.map((l) => l.id).join() + '|' + r.safe.map((l) => l.id).join();
    if (key !== this.trunkKey) { this.trunkKey = key; $.trunk.innerHTML = r.trunk.map((l) => `<i class="${l.kind}">${lootArt(l.id)}</i>`).join('') + r.safe.map((l) => `<i class="${l.kind} safe">${lootArt(l.id)}</i>`).join(''); }
    // the objective: one line, the distance, the countdown; its underline shows whatever is being held or runs out
    const j = r.active, m = this.targets.main, fix = r.repair && r.repair.state !== 'offer' ? r.repair : null; text($.ob, r.objective); text($.od, m && !fix ? dist(d) : ''); this.oicon(fix ? 'wrench' : m?.icon ?? 'phone'); style($.tc, '--hue', !fix && m ? m.hue : 'var(--fg)');
    const timed = !!j && j.timeMax > 0 && !j.legal; text($.ot, timed ? clock(j!.timeLeft) : j?.legal ? '★'.repeat(Math.max(0, Math.round(j.stars))) : ''); cls($.ot, 'crit', timed && j!.timeLeft < 12); cls($.ot, 'cream', !!j?.legal);
    let hold = fix && fix.state !== 'broke' ? fix.progress : 0; for (const o of r.jobs) if (o.hold > hold && o.hold <= 1) hold = o.hold;
    if (r.atGarage > 0) { text($.ob, T('正在撤离，别动')); hold = r.atGarage; }
    cls($.tc, 'held', hold > 0); cls($.tc, 'timed', timed || hold > 0); bar($.tcl, hold > 0 ? hold : timed ? j!.timeLeft / j!.timeMax : 0);
    const b = Math.round(r.bust * 50) / 50; cls($.bust, 'on', b > 0.04); if (b > 0.04) style($.bv, 'stroke-dashoffset', String(100 - b * 100));
  }
  /** One line over the cluster: the worst thing first. */
  private warn(v: GameView, f: number, d: number) {
    const s = v.survival!, $ = this.$; let i: Icon | '' = '', t = '', lv = '', h = 0;
    if (s.refuel > 0) { i = 'fuel'; t = T('正在送油，停着别动'); h = s.refuel; }
    else if (s.fuel <= 0.05) { i = 'fuel'; t = T('没油了，叫应急送油'); lv = 'crit'; }
    else if (s.stalled) { i = 'engine'; t = this.input.touch ? T('熄火了，连点“点火”') : T('熄火了，连按 F 或 W'); lv = 'crit'; h = s.cranksNeeded ? s.cranks / s.cranksNeeded : 0; }
    else if (s.puncture > 0) { i = 'tire'; t = T`爆胎，${Math.ceil(s.puncture)} 秒后恢复`; lv = 'crit'; }
    else if (d < 0.3) { i = 'warn'; t = T('车快撞毁了，动力下降'); lv = 'crit'; }
    else if (s.misfire > 0) { i = 'engine'; t = T('发动机断火了'); lv = 'low'; }
    else if (f < 0.15) { i = 'fuel'; t = T('快没油了'); lv = 'low'; }
    else if (d < 0.4) { i = 'shield'; t = T('方向跑偏，去加油站或喷漆店修'); lv = 'low'; }
    cls($.wn, 'on', !!t); if (!t) return;
    html($.wi, icon(i as Icon)); text($.wt, t); cls($.wn, 'crit', lv === 'crit'); cls($.wn, 'low', lv === 'low'); bar($.wnl, h);
  }
}
const dist = (d: number) => (d < 1000 ? Math.round(d / 10) * 10 + ' m' : (d / 1000).toFixed(1) + ' km');
declare global { interface HTMLElement { $c?: Record<string, boolean> } }
