// The garage, the pause menu and the result: rebuilt from the profile after every action, never per frame.
import { LANG, T, setLang } from '../core/lang.ts';
import { WEATHER_KINDS, WEATHER_NAMES } from '../render/weather.ts';
import { CAMERAS } from './hud.ts';
import type { CarModel, CarSpecRow, Command, CommandResult, GameView, OwnedCar, PartId, RunResult, TierId, TurfKey, UpgradeKey } from '../core/types.ts';
import { BOSSES, FACTORY_PAINT, FATIGUE_FROM, LEGENDS, MAX_PARTS, PAINTS, PAINT_COST, PARTS, RELICS, SPECS, STALLS, TIERS, TURF, UPGRADES, carValue, effective, garageSlots, noUpgrades, part, refuelCost, repairCost, scrapValue, sellPrice, serviceCost, spec, upgradeCost } from '../game/data.ts';
import { cls, el, esc, hex, money, q } from './dom.ts';
import { controlsPage, type Device } from './controls.ts';
import { icon, lootArt, type Icon } from './icons.ts';

export interface Showroom { model: CarModel; paint: number; livery: string }
type Tab = 'garage' | 'dealer' | 'market' | 'turf' | 'slip';
type Sub = 'state' | 'tune' | 'parts' | 'paint';
export interface GarageHost { view: GameView; run(c: Command): CommandResult; sound(k: 'tap' | 'deny'): void; northUp(on?: boolean): boolean; trial(on?: boolean): boolean; photo(): void; device(): Device }
type Compared = Pick<CarSpecRow, 'model'> & { upgrades?: OwnedCar['upgrades']; parts?: PartId[]; raids?: number };

const TABS: [Tab, string, Icon][] = [['garage', T('车库'), 'car'], ['dealer', T('车行'), 'cart'], ['market', T('汽配黑市'), 'market'], ['turf', T('车厂扩建'), 'turf'], ['slip', 'Pink Slip', 'slip']];
const SUBS: [Sub, string][] = [['state', T('车况')], ['tune', T('改装')], ['parts', T('传奇件')], ['paint', T('涂装')]];
const UP_ICON: Record<UpgradeKey, Icon> = { engine: 'turbo', tires: 'tire', armor: 'shield', reliability: 'chip', fuel: 'tank', gadgets: 'smoke' };
const TURF_ICON: Record<TurfKey, Icon> = { bodyshop: 'spray', tank: 'fuel', scanner: 'radio', stash: 'safe', museum: 'museum' };
const DRIVE = { FWD: T('前驱'), RWD: T('后驱'), AWD: T('四驱') };
const short = (n: string) => n.replace(/^(★ )?(\d{4}) /, '$1');
/** What friends call it: short enough for the strip below. */
const NICK: Record<CarModel, string> = { altima: 'Altima 3.5', bmw: 'BMW 328i', s4: 'Audi S4 V8', mazda3: 'Mazda3 Turbo', s3: 'Audi S3', wrx: 'Subaru WRX', a3rally: 'A3 Rally' };
const year = (n: string) => n.match(/\d{4}/)?.[0] ?? '';

/** The figures a driver compares: label, share of the scale, text. */
function figures(c: Compared): [string, number, string][] {
  const s = spec(c.model), e = effective({ model: c.model, upgrades: c.upgrades ?? noUpgrades(), parts: c.parts ?? [], raids: c.raids ?? 0 });
  const a = s.accel * e.torque, h = s.handling * e.grip;
  return [[T('极速'), e.topKmh / 330, `${e.topKmh}`], [T('加速'), a / 13, a.toFixed(1)], [T('操控'), h / 12.5, h.toFixed(1)], [T('耐久'), e.durability / 420, `${e.durability}`], [T('可靠'), e.reliability / 100, `${Math.round(e.reliability)}%`], [T('油箱'), e.tank / 160, `${e.tank}L`]];
}
/** Fine bars; with a second car the difference is drawn on: green more, red less. */
function bars(c: Compared, than?: Compared) {
  const b = than && figures(than);
  return `<div class="figs">${figures(c).map(([l, v, t], i) => {
    v = Math.min(1, v); const w = b ? Math.min(1, b[i][1]) : v, d = v - w;
    return `<div><span>${l}</span><i><b style="width:${Math.min(v, w) * 100}%"></b>${Math.abs(d) > 0.004 ? `<u class="${d > 0 ? 'more' : 'less'}" style="left:${Math.min(v, w) * 100}%;width:${Math.abs(d) * 100}%"></u>` : ''}</i><em class="num ${d > 0.004 ? 'more' : d < -0.004 ? 'less' : ''}">${t}</em></div>`;
  }).join('')}</div>`;
}
const pips = (n: number, max: number) => `<span class="pips">${Array.from({ length: max }, (_, i) => `<i class="${i < n ? 'on' : ''}"></i>`).join('')}</span>`;
const btn = (act: string, label: string, o: { k?: string; off?: boolean; price?: number; poor?: boolean } = {}) => `<button class="b ${o.k ?? ''} ${o.poor ? 'poor' : ''}" data-act="${act}" ${o.off ? 'disabled' : ''}>${label}${o.price !== undefined ? `<b class="num">${money(o.price)}</b>` : ''}</button>`;

export class Garage {
  readonly root: HTMLElement;
  /** Sheets over everything (start, pause, result ...) and the one-line answer of a failed or finished action. */
  readonly over: HTMLElement; readonly note: HTMLElement;
  private head: HTMLElement; private turn: HTMLElement; private col: HTMLElement; private foot: HTMLElement;
  private tab: Tab = 'garage'; private sub: Sub = 'state';
  private pick = 'bmw'; private boss = -1; private tint = -1; private hold = 0; private noteT = 0; private resultT = 0;
  /** The sheet that is open, '' for none. */
  open = ''; private how: Device | '' = '';
  constructor(private h: GarageHost) {
    this.root = el('<div class="gar"><div class="shade"></div><div class="turnto"></div><header></header><section class="col"></section><footer></footer></div>');
    this.over = el('<div class="over"></div>'); this.note = el('<div class="note"></div>');
    this.head = q(this.root, 'header'); this.turn = q(this.root, '.turnto'); this.col = q(this.root, '.col'); this.foot = q(this.root, 'footer');
    for (const n of [this.root, this.over]) {
      n.addEventListener('click', (e) => { const b = (e.target as Element).closest<HTMLButtonElement>('[data-act]'); if (b && !b.disabled && !b.classList.contains('hold')) this.act(b.dataset.act!); else if (this.open === 'result') this.skip(); });
      n.addEventListener('pointerdown', (e) => { const b = (e.target as Element).closest<HTMLElement>('.hold'); if (b) this.press(b); });
      for (const t of ['pointerup', 'pointercancel', 'pointerleave']) n.addEventListener(t, () => this.letGo());
    }
    // the car itself: a swipe across it, or the arrow keys, bring the next one
    let from = NaN; this.turn.addEventListener('pointerdown', (e) => (from = e.clientX)); this.turn.addEventListener('pointercancel', () => (from = NaN));
    addEventListener('pointerup', (e) => { const d = e.clientX - from; from = NaN; if (Math.abs(d) > 45) this.next(d < 0 ? 1 : -1); });
    addEventListener('keydown', (e) => { if ((e.code === 'ArrowLeft' || e.code === 'ArrowRight') && !e.repeat) this.next(e.code === 'ArrowRight' ? 1 : -1); });
  }
  /** What the 3D showroom should show behind the panels. */
  get showroom(): Showroom {
    const c = this.car;
    if (this.tab === 'dealer') return LEGENDS.find((x) => 'L' + x.key === this.pick) ?? { model: this.pick as CarModel, paint: FACTORY_PAINT[this.pick as CarModel], livery: '' };
    if (this.tab === 'slip') return BOSSES[this.bossI];
    const trying = this.tab === 'garage' && this.sub === 'paint' && this.tint >= 0;
    return { model: c.model, paint: trying ? this.tint : c.paint, livery: trying ? '' : c.livery };
  }
  private get p() { return this.h.view.profile; }
  private get car(): OwnedCar { return this.p.cars.find((c) => c.uid === this.p.selected) ?? this.p.cars[0]; }
  private get bossI() { return this.boss >= 0 ? this.boss : Math.min(3, this.p.bosses); }

  /** The next car of the row, or the one before; round and round. */
  private next(by: number) {
    const l = this.p.cars; if (this.tab !== 'garage' || this.open || l.length < 2 || !this.root.classList.contains('on')) return;
    this.act('car:' + l[(l.indexOf(this.car) + by + l.length) % l.length].uid);
  }

  // ------------------------------------------------------------------ actions
  act(a: string) {
    const [k, x = '', y = ''] = a.split(':'), uid = this.car.uid, h = this.h;
    const go = (c: Command, done = '') => { const r = h.run(c); if (!r.ok) this.say(r.why, true); else if (done) this.say(done); this.render(); return r.ok; };
    const look = (top = false) => { h.sound('tap'); this.render(top); };
    switch (k) {
      case 'tab': this.tab = x as Tab; this.tint = -1; look(true); return;
      case 'sub': this.sub = x as Sub; this.tint = -1; look(true); return;
      case 'next': this.next(+x); return;
      case 'car': this.tint = -1; go({ t: 'select', uid: x }); return;
      case 'pick': this.pick = x; look(); return;
      case 'boss': this.boss = +x; look(); return;
      case 'tint': this.tint = +x; look(); return;
      case 'buy': if (go({ t: 'buy', model: x as CarModel }, T('新车入库'))) {
        const c = this.p.cars.filter((o) => o.model === x && !o.loaner && !o.trial).pop(); if (c && this.p.selected !== c.uid) h.run({ t: 'select', uid: c.uid });
        this.tab = 'garage'; this.sub = 'state'; this.render(true);
      } return;
      case 'repair': case 'refuel': case 'service': go({ t: k, uid }); return;
      case 'up': go({ t: 'upgrade', uid, key: x as UpgradeKey }); return;
      case 'fit': case 'unfit': go({ t: k, uid, part: x as PartId }); return;
      case 'paint': if (go({ t: 'paint', uid, color: this.tint }, T('喷漆完成'))) this.tint = -1; return;
      case 'sell': go({ t: 'sellPart', part: x as PartId }, T`已出手  +${money(sellPrice(x as PartId))}`); return;
      case 'offer': go({ t: 'buyOffer', i: +x }, T('已入仓库')); return;
      case 'turf': go({ t: 'turf', key: x as TurfKey }); return;
      case 'scrap': case 'race': case 'reset': case 'abandon': case 'start': case 'settings': h.sound('tap'); this.sheet(k); return;
      case 'tier': if (go({ t: 'start', tier: x as TierId })) this.sheet(''); return;
      case 'yes':
        this.sheet('');
        if (x === 'scrap') go({ t: 'scrap', uid }, T('已拆解回收')); else if (x === 'race') go({ t: 'race', boss: BOSSES[this.bossI].n });
        else if (x === 'abandon') h.run({ t: 'abandon' }); else if (x === 'reset') { h.run({ t: 'reset' }); this.boss = -1; this.render(true); }
        return;
      case 'close': h.sound('tap'); if (x === 'hint') localStorage.setItem('getaway.hint', '1'); this.sheet(this.h.view.phase === 'garage' ? '' : 'pause'); return;
      case 'resume': h.run({ t: 'pause', on: false }); this.sheet(''); return;
      case 'set': go(x === 'weather' ? { t: 'setting', key: x, value: WEATHER_KINDS[+y] } : { t: 'setting', key: x as 'kmh', value: x === 'camera' ? +y : y === '1' }); this.sheet('settings'); return;
      case 'free': h.trial(x === '1'); h.sound('tap'); this.sheet('settings'); return;
      case 'photo': h.photo(); return;
      case 'controls': h.sound('tap'); this.how = (x || this.how || h.device()) as Device; this.sheet('controls'); return;
      case 'lang': h.sound('tap'); setLang(x === '1' ? 'zh' : 'en'); return;
      case 'north': h.northUp(x === '1'); h.sound('tap'); this.sheet('settings'); return;
      case 'continue': h.run({ t: 'continue' }); this.sheet(''); this.tab = 'garage'; return;
    }
  }
  /** Irreversible things need a held button: its bar fills in 0.8 s. */
  private press(b: HTMLElement) { b.classList.add('on'); clearTimeout(this.hold); this.hold = setTimeout(() => this.act(b.dataset.act!), 800) as unknown as number; }
  private letGo() { clearTimeout(this.hold); this.over.querySelector('.hold.on')?.classList.remove('on'); }
  private say(s: string, bad = false) { this.note.textContent = s; this.note.className = 'note on' + (bad ? ' bad' : ''); clearTimeout(this.noteT); this.noteT = setTimeout(() => (this.note.className = 'note'), 2200) as unknown as number; }

  // ------------------------------------------------------------------ the five tabs
  show(on: boolean) { cls(this.root, 'on', on); if (on) { this.render(true); if (!this.p.stats.raids && !localStorage.getItem('getaway.hint')) this.sheet('hint'); } }
  render(top = false) {
    const p = this.p, keep = top ? 0 : (this.col.querySelector('.scroll')?.scrollTop ?? 0), fl = this.foot.querySelector('.fleet')?.scrollLeft ?? 0;
    this.head.innerHTML = `<nav>${TABS.map(([k, n, i]) => `<button class="${this.tab === k ? 'on' : ''}" data-act="tab:${k}">${icon(i)}${n}</button>`).join('')}</nav><b class="cashbox num">${money(p.cash)}</b><div class="tools"><button class="lang" data-act="lang:${LANG === 'zh' ? 0 : 1}"><b class="${LANG === 'en' ? 'on' : ''}">EN</b><b class="${LANG === 'zh' ? 'on' : ''}">中文</b></button><button class="how" data-act="controls">${icon('pad')}<span>${T('操作')}</span></button></div><button class="cog" data-act="settings" aria-label="${T('设置')}">${icon('sliders')}</button>`;
    this.root.dataset.tab = this.tab;
    [this.col.innerHTML, this.foot.innerHTML] = this.tab === 'garage' ? this.tGarage() : this.tab === 'dealer' ? this.tDealer() : this.tab === 'market' ? this.tMarket() : this.tab === 'turf' ? this.tTurf() : this.tSlip();
    const n = p.cars.length, some = this.tab === 'garage' && n > 1; cls(this.root, 'fresh', some && !p.chose);
    if (some !== !!this.turn.firstChild) this.turn.innerHTML = some ? `<button data-act="next:-1" aria-label="${T('上一辆')}">${icon('next')}</button><button data-act="next:1" aria-label="${T('下一辆')}">${icon('next')}</button>` : '';
    const s = this.col.querySelector('.scroll'); if (s) s.scrollTop = keep;
    const f = this.foot.querySelector('.fleet'), o = f?.querySelector<HTMLElement>('.on');
    if (f) { f.scrollLeft = fl; if (o && (o.offsetLeft < f.scrollLeft || o.offsetLeft + o.offsetWidth > f.scrollLeft + f.clientWidth)) f.scrollLeft = o.offsetLeft - 20; }
  }
  private tGarage(): [string, string] {
    const p = this.p, c = this.car, lent = c.loaner || !!c.trial, s = spec(c.model), e = effective(c), poor = (v: number) => p.cash < v;
    let body = '';
    if (this.sub === 'state') {
      const row = (ic: Icon, n: string, v: number, m: number, unit: string, act: string, verb: string, cost: number, warn: number) => {
        const f = v / m, does = lent ? '' : cost > 0 ? btn(act, verb, { price: cost, poor: poor(cost) }) : `<span class="ok">${icon('check')}</span>`;
        return `<div class="rw"><div class="cond ${f < warn ? 'bad' : ''}">${icon(ic)}<div><span>${n}<em class="num">${Math.round(v)}<small> / ${Math.round(m)}${unit}</small></em></span><i><b style="width:${f * 100}%"></b></i></div></div>${does}</div>`;
      };
      const worn = c.raids > FATIGUE_FROM ? T`底盘疲劳：出车 ${c.raids} 局，修车更贵` : T`出车 ${c.raids} 局 · 估值 ${money(carValue(c))}`;
      body = row('shield', T('耐久'), c.durability, e.durability, '', 'repair', T('修复'), repairCost(p, c), 0.45) + row('fuel', T('油量'), c.fuel, e.tank, 'L', 'refuel', T('加油'), refuelCost(p, c), 0.3) + row('gear', T('可靠性'), c.reliability, e.reliability, '%', 'service', T('保养'), serviceCost(p, c), 0.75)
        + (c.trial ? `<p class="fine">${T('试驾车：随便开。每次出车都是满状态，撞毁、被捕都不会丢。')}</p>` : c.loaner ? `<p class="fine">${T('免费借用车：每次出车都是满状态，丢了不心疼，但不能改装。')}</p>` : `<div class="rw thin"><p class="fine">${worn}</p>${btn('scrap', T('拆解'), { k: 'ghost' })}</div>`);
    } else if (this.sub === 'tune') {
      body = UPGRADES.map((u) => {
        const l = c.upgrades[u.key], full = l >= u.max, cost = full ? 0 : upgradeCost(u.key, l);
        return `<div class="rw"><div class="up">${icon(UP_ICON[u.key])}<div><h3>${u.name}${pips(l, u.max)}</h3><p>${u.desc}</p></div></div>${lent ? '' : full ? `<span class="ok">${T('满级')}</span>` : btn('up:' + u.key, '', { price: cost, poor: poor(cost) })}</div>`;
      }).join('') + (lent ? `<p class="fine">${T`${c.trial ? T('试驾车') : T('借来的车')}不能改装。去车行买一台自己的。`}</p>` : '');
    } else if (this.sub === 'parts') {
      const slot = (id?: PartId) => (id ? `<button class="slot full" data-act="unfit:${id}">${lootArt(id)}<span>${part(id).name}</span><small>${T('点按拆下')}</small></button>` : `<div class="slot">${icon('chip')}<span>${T('空槽位')}</span></div>`);
      const have = PARTS.filter((x) => (p.stashParts[x.id] ?? 0) > 0);
      body = `<div class="slots">${Array.from({ length: MAX_PARTS }, (_, i) => slot(c.parts[i])).join('')}</div>` + (have.length ? have.map((x) => {
        const on = c.parts.includes(x.id), full = c.parts.length >= MAX_PARTS;
        return `<div class="rw"><div class="up art">${lootArt(x.id)}<div><h3>${x.name}<em class="num">×${p.stashParts[x.id]}</em></h3><p>${x.desc}</p></div></div>${btn('fit:' + x.id, on ? T('已装') : full ? T('槽满') : T('装上'), { off: lent || on || full })}</div>`;
      }).join('') : `<p class="fine">${T('仓库是空的。送单有机会掉落传奇件，活着撤离才能带回来。')}</p>`);
    } else {
      const cur = this.tint < 0 ? c.paint : this.tint, same = cur === c.paint;
      body = `<div class="paints">${PAINTS.map((v) => `<button class="${cur === v ? 'on' : ''}" style="--c:${hex(v)}" data-act="tint:${v}" aria-label="${hex(v)}"></button>`).join('')}</div>${btn('paint', same ? T('选一个颜色') : T('喷上这个颜色'), { k: 'wide', off: c.loaner || same, ...(c.trial ? {} : { price: PAINT_COST, poor: poor(PAINT_COST) }) })}
        ${c.loaner ? `<p class="fine">${T('借来的车不能喷漆。')}</p>` : c.livery ? `<p class="fine">${T('传奇涂装会被新漆覆盖。')}</p>` : ''}`;
    }
    const kind = c.trial ? T('试驾') : c.loaner ? T('免费借用') : c.legendary ? `<b class="gold">${T('传奇')}</b>` : s.tag.split(' · ').pop()!;
    const col = `<div class="title"><h1>${esc(short(c.name))}</h1><p>${year(c.name)} · ${DRIVE[s.drive]} · ${kind}</p></div><div class="subs">${SUBS.map(([k, n]) => `<button class="${this.sub === k ? 'on' : ''}" data-act="sub:${k}">${n}</button>`).join('')}</div><div class="scroll">${body}</div>`;
    const chip = (o: OwnedCar) => {
      const m = effective(o), a = [o.durability / m.durability, o.fuel / m.tank, o.reliability / m.reliability];
      return `<button class="chip ${o.uid === c.uid ? 'on' : ''} ${o.legendary || o.uid.startsWith('try-legend') ? 'leg' : ''}" data-act="car:${o.uid}"><span><i style="background:${hex(o.paint)}"></i>${NICK[o.model]}</span><u>${a.map((v) => `<b class="${v < 0.4 ? 'bad' : ''}"><i style="width:${Math.round(v * 100)}%"></i></b>`).join('')}</u></button>`;
    };
    return [col + `<div class="own">${bars(c)}</div>`, `<div class="row"><h4>${p.cars.length > 1 ? `${T('选一辆车')}<b class="num">${p.cars.indexOf(c) + 1} / ${p.cars.length}</b>` : ''}</h4><div class="fleet scroll x">${p.cars.map(chip).join('')}${p.cars.some((o) => o.trial) ? '' : `<span class="room num">${p.cars.filter((o) => !o.loaner && !o.trial).length}/${garageSlots(p)}</span>`}</div></div><button class="go" data-act="start">${T`出车${icon('next')}`}</button>`];
  }
  private tDealer(): [string, string] {
    const p = this.p, own = (m: CarModel) => p.cars.some((c) => c.model === m && !c.loaner && !c.trial && !c.legendary), legend = (m: CarModel) => p.cars.some((c) => c.legendary && c.model === m);
    const L = LEGENDS.find((x) => 'L' + x.key === this.pick), s = spec(L ? L.model : this.pick as CarModel), cmp: Compared = L ? { model: L.model, upgrades: L.upgrades } : { model: s.model };
    const full = p.cars.filter((o) => !o.loaner && !o.trial).length >= garageSlots(p);
    const list = SPECS.filter((r) => r.buyable).map((r) => `<button class="it ${this.pick === r.model ? 'on' : ''}" data-act="pick:${r.model}"><div><h3>${short(r.name)}</h3><p>${r.tag.replace(T('免费借用'), T('入门'))} · ${DRIVE[r.drive]}</p></div>${own(r.model) ? `<small>${T('已拥有')}</small>` : ''}<b class="num ${p.cash < r.price ? 'poor' : ''}">${money(r.price)}</b></button>`).join('')
      + LEGENDS.map((l) => `<button class="it leg ${this.pick === 'L' + l.key ? 'on' : ''}" data-act="pick:L${l.key}"><div><h3>${short(l.name)}</h3><p>${T('警方扣押 · 非卖')}</p></div>${icon(legend(l.model) ? 'check' : 'lock')}</button>`).join('');
    const got = L && legend(L.model);
    const act = L ? `<div class="locked">${icon(got ? 'check' : 'lock')}<span>${got ? T('已经在你的车库里') : `${T('进城找金色扣押场')}<br>${T('破门 $1,000 开走它')}`}</span></div>` : btn('buy:' + s.model, full ? T('车位已满') : T('买下'), { k: 'big', off: full, price: s.price, poor: p.cash < s.price });
    return [`<div class="scroll list">${list}</div>`, `<div class="plate2 ${L ? 'leg' : ''}"><div class="what"><h2>${short(L ? L.name : s.name)}</h2><p>${L?.key === 's4' ? T('重甲 V8，预装防爆胎与三级防滚架，被警方扣着。') : s.blurb}</p><small>${T`对比当前：${esc(short(this.car.name))}`}</small></div>${bars(cmp, this.car)}<div class="do">${act}</div></div>`];
  }
  private tMarket(): [string, string] {
    const p = this.p, have = PARTS.filter((x) => (p.stashParts[x.id] ?? 0) > 0);
    const offers = p.market.map((o, i) => {
      const x = part(o.part), off = Math.round((1 - o.price / x.value) * 100), deal = off > 0 ? T`低于行情 ${off}%` : off < 0 ? T`高于行情 ${-off}%` : T('行情价');
      return `<div class="offer ${o.sold ? 'sold' : ''}">${lootArt(x.id)}<div><h3>${x.name}</h3><p>${x.desc}</p><small>${deal}</small></div>${o.sold ? `<span class="ok">${T('售出')}</span>` : btn('offer:' + i, T('买入'), { price: o.price, poor: p.cash < o.price })}</div>`;
    }).join('');
    const mine = have.map((x) => `<div class="offer">${lootArt(x.id)}<div><h3>${x.name}<em class="num">×${p.stashParts[x.id]}</em></h3><p>${x.desc}</p></div>${btn('sell:' + x.id, T('卖出'), { price: sellPrice(x.id) })}</div>`).join('');
    return [`<div class="scroll"><h4>${T('限量特惠')}<small>${T('每次撤离换新')}</small></h4>${offers || `<p class="fine">${T('今天没货。')}</p>`}<h4>${T('我的仓库')}<small>${T('出手抽成 10%')}</small></h4>${mine || `<p class="fine">${T('没有多余的传奇件。高危劫案最容易掉。')}</p>`}</div>`, ''];
  }
  private tTurf(): [string, string] {
    const p = this.p;
    const rows = TURF.map((t) => {
      const l = p.turf[t.key], full = l >= t.costs.length, cost = t.costs[l] ?? 0;
      return `<div class="rw"><div class="up">${icon(TURF_ICON[t.key])}<div><h3>${t.name}${pips(l, t.costs.length)}</h3><p>${t.desc}</p></div></div>${full ? `<span class="ok">${T('满级')}</span>` : btn('turf:' + t.key, '', { price: cost, poor: p.cash < cost })}</div>`;
    }).join('');
    const shown = RELICS.map((r) => { const n = p.museum[r.id] ?? 0; return `<figure class="${n ? '' : 'none'}">${lootArt(r.id)}<figcaption>${r.name.split(' · ')[0]}<b class="num">${n ? '×' + n : T('未得')}</b></figcaption></figure>`; }).join('');
    return [`<div class="scroll">${rows}</div>`, `<div class="mus"><h4>${T('私人展厅')}<small>${T('带出来过的绝密大红')}</small></h4><div>${shown}</div></div>`];
  }
  private tSlip(): [string, string] {
    const p = this.p, i = this.bossI, b = BOSSES[i], c = this.car, mine = c.loaner ? T('借来的车') : NICK[c.model];
    const list = BOSSES.map((o, k) => `<button class="it boss ${k === i ? 'on' : ''} ${k > p.bosses ? 'shut' : ''}" data-act="boss:${k}"><b class="rank num">#${o.n}</b><div><h3>${o.name}<small>${o.title}</small></h3><p>${short(o.car)}</p></div>${k < p.bosses ? `<small class="done">${T('已击败')}</small>` : k > p.bosses ? icon('lock') : ''}</button>`).join('');
    const why = i < p.bosses ? T('已击败') : c.loaner ? T('借来的车不能押') : i > p.bosses ? T('先赢下前一位') : '';
    return [`<div class="scroll list">${list}</div>`, `<div class="plate2"><div class="what"><h2>${b.route}</h2><p>${T('赢：')}<b class="win">${T`他的 ${NICK[b.model]}`}</b></p><p>${T('外加')} <b class="win num">${money(b.prize)}</b></p>${c.trial ? `<p>${T('输：试驾车不用交出去')}</p>` : `<p>${T('输：')}<b class="lose">${mine}</b> ${T('永久易主')}</p>`}</div>${bars({ model: b.model, upgrades: b.upgrades }, c)}<div class="do">${btn('race', why || T('押上产权证'), { k: 'big slip', off: !!why })}</div></div>`];
  }

  // ------------------------------------------------------------------ sheets over everything
  sheet(n: string) {
    this.open = n; clearTimeout(this.hold); const o = this.over, v = this.h.view; o.className = 'over' + (n ? ' on ' + n : ''); cls(this.root, 'under', !!n);
    if (!n) { o.innerHTML = ''; if (v.phase === 'garage') this.render(); return; }
    const p = this.p, c = this.car, x = `<button class="x" data-act="close" aria-label="${T('关闭')}">${icon('close')}</button>`;
    const ask = (title: string, text: string, act: string, verb: string) => `<div class="ask"><h1>${title}</h1><p>${text}</p><div>${btn('close', T('算了'), { k: 'ghost' })}<button class="b hold" data-act="yes:${act}"><i></i><span>${T`按住 · ${verb}`}</span></button></div></div>`;
    if (n !== 'controls') this.how = '';
    if (n === 'controls') o.innerHTML = x + controlsPage(this.how || this.h.device());
    else if (n === 'start') o.innerHTML = x + this.tiers(c);
    else if (n === 'settings') {
      const seg = (l: string, k: string, cur: number, opts: string[]) => `<div class="set"><span>${l}</span><div class="seg">${opts.map((t, i) => `<button class="${i === cur ? 'on' : ''}" data-act="${k}:${i}">${t}</button>`).join('')}</div></div>`, s = p.settings;
      o.innerHTML = `${x}<h1>${T('设置')}</h1><div class="sets">${v.phase === 'garage' ? seg(T('语言'), 'lang', LANG === 'zh' ? 1 : 0, ['English', '中文']) : ''}${seg(T('声音'), 'set:muted', s.muted ? 1 : 0, [T('开'), T('静音')])}${seg(T('速度'), 'set:kmh', s.kmh ? 1 : 0, ['mph', 'km/h'])}${seg(T('镜头'), 'set:camera', s.camera, CAMERAS)}${seg(T('天气'), 'set:weather', WEATHER_KINDS.indexOf(s.weather), WEATHER_KINDS.map((k) => WEATHER_NAMES[k]))}${seg(T('雷达'), 'north', this.h.northUp() ? 1 : 0, [T('随车转'), T('北朝上')])}${v.phase === 'garage' ? `${seg(T('选车'), 'free', this.h.trial() ? 1 : 0, [T('按进度'), T('全部可开')])}<div class="set"><span>${T('存档')}</span>${btn('reset', T('清空存档'), { k: 'ghost' })}</div>` : ''}</div><p class="credit">${T('地图 © OpenStreetMap contributors（ODbL）· 激光雷达 USGS / Utah UGRC · 航拍 USDA NAIP')}</p>`;
    } else if (n === 'pause') {
      const r = v.raid;
      const now = r ? T`本局 ${money(r.earned)}${r.trunk.length ? T` · 后备箱 ${r.trunk.length} 件` : ''}${r.streak ? T` · 连单 ×${r.mult.toFixed(2)}` : ''}` : v.race ? T`对手 ${v.race.bossName}` : '';
      o.innerHTML = `<div class="paused"><h1>${T('暂停')}</h1><p>${now}</p>${btn('resume', T('继续'), { k: 'big' })}${btn('photo', T('拍照'), { k: 'ghost' })}${btn('controls', T('操作说明'), { k: 'ghost' })}${btn('settings', T('设置'), { k: 'ghost' })}${btn('abandon', T('放弃这一局'), { k: 'ghost red' })}</div>`;
    } else if (n === 'scrap') o.innerHTML = ask(T('拆解 ') + esc(short(c.name)), T`回收 ${money(scrapValue(c))}。装在车上的传奇件一起报废，车不会回来。`, 'scrap', T('拆解'));
    else if (n === 'race') { const b = BOSSES[this.bossI]; o.innerHTML = ask(T`押上 ${esc(short(c.name))}`, T`对手 #${b.n} ${b.name}，${short(b.car)}。${c.trial ? T('您开的是试驾车，输了也不用交出去。') : T('输掉、被捕或撞毁，这台车就是他的。')}`, 'race', T('签字发车')); }
    else if (n === 'reset') o.innerHTML = ask(T('清空存档'), T('钱、车、改装和展厅全部归零，无法恢复。'), 'reset', T('清空'));
    else if (n === 'abandon') o.innerHTML = ask(T('放弃这一局'), v.race ? T('等于认输：押上的车归对手。') : (v.raid?.heat ?? 0) > 0 ? T('警察还在追，放弃等于被捕：车和后备箱都没了，只有车底暗格里的东西留下。') : T('车会拖回车库，但这一局的收入和后备箱作废。'), 'abandon', T('放弃'));
    else if (n === 'hint') {
      const cards: [Icon, string, string][] = [...(p.cars.length > 1 ? [['car', T('选一辆车'), T('点车两边的箭头，或下面的车名。每辆车都能开。')] as [Icon, string, string]] : []), ['person', T('接单'), T('白点是合法乘客，稳赚小费。黄点是限时劫案，钱多，警察也多。')], ['bag', T('见好就收'), T('每送一单，下一单加价 25%。掉出的大红在后备箱里，带出去才是你的。')], ['garage', T('活着回来'), T('甩掉警察，开进绿色车库撤离。车毁或被捕，车就没了。')]];
      o.innerHTML = `<h1>${T('第一次出车')}</h1><div class="hints">${cards.map(([i, t, d]) => `<div>${icon(i)}<h2>${t}</h2><p>${d}</p></div>`).join('')}</div>${btn('close:hint', T('知道了'), { k: 'big' })}`;
    } else if (n === 'result' && v.result) this.result(v.result);
  }
  private tiers(c: OwnedCar) {
    const p = this.p, e = effective(c), val = carValue(c), bad = [c.fuel < e.tank * 0.3 && T('油量偏低'), c.durability < e.durability * 0.45 && T('车身受损'), c.reliability < 65 && (STALLS ? T('容易熄火') : T('发动机不稳'))].filter(Boolean);
    const look: Record<TierId, [Icon, string]> = { day: ['sun', T('低危劫案为主')], midnight: ['moon', T('夜里开工，必有运钞车')], redalert: ['siren', T('路障遍地，必有联邦大劫案')] };
    const card = (id: TierId) => {
      const t = TIERS[id], rich = !!c.trial || val >= t.minValue, pays = !!c.trial || p.cash >= t.fee, li = (ok: boolean, l: string, r: string) => `<li class="${ok ? '' : 'no'}">${l}<b class="num">${r}</b></li>`;
      return `<div class="tier ${id} ${rich && pays ? '' : 'shut'}">${icon(look[id][0], 'big')}<h2>${t.name}</h2><p>${look[id][1]}</p><ul>${li(rich, T('车辆估值'), t.minValue ? '≥ ' + money(t.minValue) : T('不限'))}${li(pays, id === 'redalert' ? T('押金') : T('情报费'), t.fee && !c.trial ? money(t.fee) : T('免费'))}${li(true, T('起步警星'), T`${t.heat} 星`)}<li class="gold">${T('大红掉率')}<b class="num">×${t.loot.toFixed(1)}</b></li></ul>${btn('tier:' + id, !rich ? T('估值不够') : !pays ? T('钱不够') : T('出车'), { k: 'big', off: !rich || !pays })}</div>`;
    };
    return `<h1>${T('选择战局')}</h1><p class="sub">${esc(short(c.name))} · ${c.trial ? T('试驾车，哪一档都能去') : T`估值 ${c.loaner ? T('借用车') : money(val)}`}${bad.length ? ` · <b>${bad.join('，')}</b>` : ''}</p><div class="tiers">${card('day')}${card('midnight')}${card('redalert')}</div>`;
  }

  // ------------------------------------------------------------------ the story of the run, line by line
  private result(r: RunResult) {
    const good = r.outcome === 'extracted' || r.outcome === 'race-won', tow = r.outcome === 'towed', lost = r.lostCar && short(r.lostCar), got = r.newCar && short(r.newCar);
    let i = 0; const at = () => `style="--i:${i++}"`;
    const fate = (k: string, ic: Icon, small: string, big: string) => `<div class="fate ${k}" ${at()}>${icon(ic)}<div><small>${small}</small><h2>${esc(big)}</h2></div></div>`;
    this.over.classList.add(good ? 'good' : tow ? 'info' : 'bad');
    this.over.innerHTML = `<div class="story"><h1 ${at()}>${esc(r.title)}</h1><ol class="scroll">${r.lines.map((l) => `<li ${at()} class="${l.tone ?? ''}"><span>${esc(l.label)}</span><b class="num">${esc(l.value)}</b></li>`).join('')}</ol></div>
      <div class="spoils">${r.loot.length ? `<div class="haul">${r.loot.slice(0, 6).map((l) => `<figure ${at()} class="${l.kind}">${lootArt(l.id)}<figcaption>${esc(l.name.split(' · ')[0])}<b class="num">${money(l.value)}</b></figcaption></figure>`).join('')}</div>` : ''}
      ${got ? fate('won', 'slip', T('产权证到手'), got) : ''}${lost ? fate('lost', 'car', T('永久失去'), lost) : ''}${!r.loot.length && !got && !lost ? (good || tow ? fate('', 'garage', T('车回到了车库'), short(this.car.name)) : fate('', 'garage', T('两手空空'), T('下次再来'))) : ''}</div>
      <div class="total" ${at()}><span>${r.cash < 0 ? T('支出') : T('入账')}</span><b class="num">$0</b>${btn('continue', T('回车库'), { k: 'big' })}</div>`;
    this.resultT = performance.now();
    const n = q(this.over, '.total b'), start = this.resultT + i * 170;
    const step = (t: number) => {
      if (this.open !== 'result' || !n.isConnected) return;
      const k = this.over.classList.contains('all') ? 1 : Math.min(1, Math.max(0, (t - start) / 900)); n.textContent = money(r.cash * (1 - (1 - k) ** 3)); if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  /** A tap anywhere shows the whole story at once. */
  private skip() { if (performance.now() - this.resultT > 300) this.over.classList.add('all'); }
}
