// The garage, the pause menu and the result: rebuilt from the profile after every action, never per frame.
import { MORE, MORE_CREDITS } from '../vehicle/more';
import { LANG, T, setLang } from '../core/lang.ts';
import { WEATHER_KINDS, WEATHER_NAMES } from '../render/weather.ts';
import { CAMERAS } from './hud.ts';
import type { CarModel, CarSpecRow, Command, CommandResult, GameView, OwnedCar, PartId, RunResult, TierId, TurfKey, UpgradeKey } from '../core/types.ts';
import { BOSSES, LADDER, thumbOf, bossOpen, rankOf, FACTORY_PAINT, FATIGUE_FROM, LEGENDS, MAX_PARTS, PAINTS, PAINT_COST, RIM_COST, WHEELS, FINISHES, MAKES, PARTS, RELICS, SPECS, STALLS, TIERS, TURF, UPGRADES, carValue, effective, garageSlots, noUpgrades, part, refuelCost, repairCost, scrapValue, sellPrice, serviceCost, spec, upgradeCost } from '../game/data.ts';
import { asset } from '../vehicle/carData';
import { cls, el, esc, hex, money, q } from './dom.ts';
import { controlsPage, type Device } from './controls.ts';
import { icon, lootArt, type Icon } from './icons.ts';

/** One car as the lists show it. act: what a tap does; keep: it stays under "only what I can have". */
interface Item { act: string; model: CarModel; livery: string; rim: string; make: string; order: number; tier: string; name: string; sub?: string; art: string; top: number; pull: number; price: number; right: string; tone: string; on: boolean; keep: boolean; dot?: number }
export interface Showroom { model: CarModel; paint: number; livery: string; rim?: string }
type Tab = 'garage' | 'dealer' | 'market' | 'turf' | 'slip';
type Sub = 'state' | 'tune' | 'parts' | 'paint' | 'rims';
export interface GarageHost { view: GameView; run(c: Command): CommandResult; sound(k: 'tap' | 'deny'): void; northUp(on?: boolean): boolean; trial(on?: boolean): boolean; photo(): void; device(): Device }
type Compared = Pick<CarSpecRow, 'model'> & { upgrades?: OwnedCar['upgrades']; parts?: PartId[]; raids?: number; livery?: string; legendary?: boolean };

const TABS: [Tab, string, Icon][] = [['garage', T('车库'), 'car'], ['dealer', T('车行'), 'cart'], ['market', T('汽配黑市'), 'market'], ['turf', T('车厂扩建'), 'turf'], ['slip', 'Pink Slip', 'slip']];
/** The tabs with a car to choose. */
const PICKS: Tab[] = ['garage', 'dealer', 'slip'];
const makeName = (m: string) => (!m ? T('全部') : m === 'Police' ? T('警车') : m);
const SUBS: [Sub, string][] = [['state', T('车况')], ['tune', T('改装')], ['parts', T('传奇件')], ['paint', T('涂装')], ['rims', T('轮毂')]];
const UP_ICON: Record<UpgradeKey, Icon> = { engine: 'turbo', tires: 'tire', armor: 'shield', reliability: 'chip', fuel: 'tank', gadgets: 'smoke' };
const TURF_ICON: Record<TurfKey, Icon> = { bodyshop: 'spray', tank: 'fuel', scanner: 'radio', stash: 'safe', museum: 'museum' };
const DRIVE = { FWD: T('前驱'), RWD: T('后驱'), AWD: T('四驱') };
const short = (n: string) => n.replace(/^(★ )?(\d{4}) /, '$1');
/** What friends call it: short enough for the strip below. */
const NICK: Record<CarModel, string> = { altima: 'Altima 3.5', bmw: 'BMW 328i', s4: 'Audi S4 V8', mazda3: 'Mazda3 Turbo', s3: 'Audi S3', wrx: 'Subaru WRX', m5: 'BMW M5', a7l: 'Audi A7L', a3rally: 'A3 Rally', ...Object.fromEntries(Object.entries(MORE).map(([k, m]) => [k, m.nick])) };
const year = (n: string) => n.match(/\d{4}/)?.[0] ?? '';

/** The figures a driver compares: label, share of the scale, text. */
function figures(c: Compared): [string, number, string][] {
  const s = spec(c.model), e = effective({ model: c.model, upgrades: c.upgrades ?? noUpgrades(), parts: c.parts ?? [], raids: c.raids ?? 0, livery: c.livery, legendary: c.legendary });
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
  private pick = 'bmw'; private boss = -1; private tint = -1; private rim: string | null = null; private f = { make: '', by: 'make', only: false }; private hold = 0; private noteT = 0; private resultT = 0;
  /** The sheet that is open, '' for none. */
  open = ''; private how: Device | '' = '';
  constructor(private h: GarageHost) {
    this.root = el('<div class="gar"><div class="shade"></div><div class="turnto"></div><header></header><section class="col"></section><footer></footer></div>');
    this.wait = el(`<div class="coming"><span>${T('车辆进场')}</span><b class="num"></b><i></i></div>`); this.root.append(this.wait);
    this.over = el('<div class="over"></div>'); this.note = el('<div class="note"></div>');
    this.head = q(this.root, 'header'); this.turn = q(this.root, '.turnto'); this.col = q(this.root, '.col'); this.foot = q(this.root, 'footer');
    for (const n of [this.root, this.over]) {
      n.addEventListener('click', (e) => { const b = (e.target as Element).closest<HTMLButtonElement>('[data-act]'); if (b && !b.disabled && !b.classList.contains('hold')) this.act(b.dataset.act!); else if (this.open === 'result') this.skip(); });
      n.addEventListener('pointerover', (e) => { const a = (e.target as Element).closest<HTMLElement>('[data-act]')?.dataset.act; if (a) this.eyed = a.replace(/^take:/, ''); });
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
    const rim = this.tab === 'garage' && this.sub === 'rims' && this.rim !== null ? this.rim : c.rim ?? '';
    return { model: c.model, rim, paint: trying ? this.tint : c.paint, livery: trying && c.livery !== 'wide' ? '' : c.livery };
  }
  /** The car under the mouse or the finger. */ private eyed = '';
  /** The cars that may be wanted next, the likeliest first: the one pointed at, then those before and after the one shown, as the arrows go. */
  get coming(): Showroom[] {
    if (!PICKS.includes(this.tab) || !this.root.classList.contains('on')) return []; const L = this.stock(), i = Math.max(0, L.findIndex((x) => x.on)), o: Item[] = [], e = L.find((x) => x.act === this.eyed); if (e) o.push(e);
    const n = L.length, at = (k: number) => L[(((i + k * this.way) % n) + n) % n]; for (let k = 1; k <= n >> 1; k++) o.push(at(2 * k - 1), at(2 * k), at(-k)); return [...new Set(o)].filter((x) => !x.on).map((x) => ({ model: x.model, paint: 0, livery: x.livery, rim: x.rim }));
  }
  /** How much of the next car is here (0..1) while one waits for it; -1: nobody waits. */
  waiting(p: number) { const t = p < 0 ? '' : `${Math.round(p * 100)}%`; if (t === this.waited) return; this.waited = t; this.wait.classList.toggle('on', p >= 0); if (p >= 0) { this.wait.querySelector('b')!.textContent = t; (this.wait.querySelector('i') as HTMLElement).style.transform = `scaleX(${p})`; } }
  private way = 1;   // the way one last went through the cars
  private waited = ''; private wait: HTMLElement;
  private get p() { return this.h.view.profile; }
  private get car(): OwnedCar { return this.p.cars.find((c) => c.uid === this.p.selected) ?? this.p.cars[0]; }
  private get bossI() { return this.boss >= 0 ? this.boss : Math.max(0, BOSSES.slice(0, LADDER).findIndex((b) => !this.p.beaten.includes(b.livery))); }

  /** The next car of the row, or the one before; round and round. */
  private next(by: number) {
    if (!PICKS.includes(this.tab) || this.open || !this.root.classList.contains('on')) return;
    this.way = by; const l = this.stock(); if (l.length < 2) return; this.act(l[(l.findIndex((x) => x.on) + by + l.length) % l.length].act);
  }

  // ------------------------------------------------------------------ every car of a tab, sorted and filtered
  private stock(all = false): Item[] {
    const p = this.p, F = this.f, tab = this.tab;
    const of = (model: CarModel, o: Partial<OwnedCar>, x: Pick<Item, 'act' | 'price' | 'right' | 'tone' | 'on' | 'keep'> & Partial<Item>): Item => {
      const s = spec(model), e = effective({ model, upgrades: o.upgrades ?? noUpgrades(), parts: o.parts ?? [], raids: o.raids ?? 0, livery: o.livery, legendary: o.legendary }), make = o.livery?.startsWith('cop:') ? 'Police' : s.make!, i = MAKES.indexOf(make);
      return { name: NICK[model], ...x, model, livery: o.livery ?? '', rim: o.rim ?? '', make, order: i < 0 ? 99 : i, tier: s.tag.split(' · ')[0].replace(T('免费借用'), T('入门')), top: e.topKmh, pull: s.accel * e.torque, art: thumbOf(o.livery ?? '', model) };
    };
    const L = tab === 'dealer' ? [
      ...SPECS.filter((s) => s.buyable).map((s) => { const own = p.cars.some((c) => c.model === s.model && !c.loaner && !c.trial && !c.legendary); return of(s.model, {}, { act: 'pick:' + s.model, price: s.price, right: own ? T('已拥有') : money(s.price), tone: own ? 'own' : p.cash < s.price ? 'poor' : '', on: this.pick === s.model, keep: !own && p.cash >= s.price }); }),
      ...LEGENDS.map((l) => { const got = p.cars.some((c) => c.legendary && c.model === l.model); return of(l.model, { ...l, legendary: true }, { act: 'pick:L' + l.key, sub: T('警方扣押'), price: l.value, right: got ? T('已拥有') : T('非卖'), tone: got ? 'leg own' : 'leg', on: this.pick === 'L' + l.key, keep: false }); }),
    ] : tab === 'slip' ? BOSSES.map((b, i) => {
      const won = p.beaten.includes(b.livery), open = won || bossOpen(p.beaten, i); return of(b.model, { livery: b.livery, upgrades: b.upgrades }, { act: 'boss:' + i, name: b.name, sub: `${i < LADDER ? rankOf(b) + ' · ' : ''}${NICK[b.model]}`, price: b.prize, right: won ? T('已击败') : open ? money(b.prize) : T('未解锁'), tone: won ? 'own' : open ? '' : 'shut', on: i === this.bossI, keep: !won && open });
    }) : p.cars.map((c) => {
      const m = effective(c), low = !c.loaner && (c.durability < m.durability * 0.45 || c.fuel < m.tank * 0.3), leg = c.legendary || c.uid.startsWith('try-legend'); return of(c.model, { ...c, legendary: leg }, { act: 'car:' + c.uid, price: carValue(c), right: low ? T('要保养') : c.trial ? T('试驾') : c.loaner ? T('借用') : T('可出车'), tone: `${leg ? 'leg ' : ''}${low ? 'poor' : ''}`, on: c === this.car, keep: !low, dot: c.livery && c.livery !== 'wide' ? undefined : c.paint });
    });
    if (all) return L;
    const by = (a: Item, b: Item) => (F.by === 'price' ? a.price - b.price : F.by === 'top' ? b.top - a.top : F.by === 'go' ? b.pull - a.pull : tab === 'slip' ? 0 : a.order - b.order);
    return L.filter((x) => (!F.make || x.make === F.make) && (!F.only || x.keep)).sort(by);
  }
  private art(x: Item) { return `<img src="${asset(`thumbs/${x.art}.webp`)}" alt="" loading="lazy" decoding="async">`; }
  /** The button to the page with all of them; it says what is filtered. */
  private allCars() { const L = this.stock(), m = this.f.make; return `<button class="allcars" data-act="cars">${icon('grid')}<span>${this.tab === 'slip' ? T('全部对手') : T('全部车辆')}</span>${m ? `<small>${makeName(m)}</small>` : ''}<b class="num">${L.length}</b></button>`; }
  private rows() { const L = this.stock(); return `${this.allCars()}<div class="scroll list">${L.map((x) => `<button class="it pic ${x.on ? 'on' : ''} ${x.tone}" data-act="${x.act}">${this.art(x)}<div><h3>${x.name}</h3><p>${x.sub ?? `${x.tier} · ${x.top} km/h`}</p></div><b class="num">${x.right}</b></button>`).join('') || `<p class="fine">${T('没有符合的车。')}</p>`}</div>`; }
  private picker() {
    const F = this.f, slip = this.tab === 'slip', all = this.stock(true), L = this.stock(), makes = MAKES.filter((m) => all.some((x) => x.make === m));
    const sorts = [['make', slip ? T('排名') : T('品牌')], ['price', slip ? T('奖金') : T('价格')], ['top', T('极速')], ['go', T('加速')]];
    return `<div class="pkh"><h1>${slip ? T('挑一个对手') : this.tab === 'dealer' ? T('挑一辆买') : T('选一辆车')}<small class="num">${L.length}</small></h1><button class="tick ${F.only ? 'on' : ''}" data-act="only"><i>${F.only ? icon('check') : ''}</i>${this.tab === 'dealer' ? T('买得起') : slip ? T('还没赢') : T('可出车')}</button><div class="seg">${sorts.map(([k, n]) => `<button class="${F.by === k ? 'on' : ''}" data-act="by:${k}">${n}</button>`).join('')}</div></div>
      <div class="pkb"><div class="pkm scroll">${['', ...makes].map((m) => `<button class="${F.make === m ? 'on' : ''}" data-act="mk:${m}">${makeName(m)}<small class="num">${m ? all.filter((x) => x.make === m).length : all.length}</small></button>`).join('')}</div>
      <div class="pkg scroll">${L.map((x) => `<button class="card ${x.on ? 'on' : ''} ${x.tone}" data-act="take:${x.act}">${this.art(x)}<b>${x.dot === undefined ? '' : `<i style="background:${hex(x.dot)}"></i>`}${x.name}</b><p><span>${x.sub ?? `${x.tier} · ${x.top} km/h`}</span><u class="num">${x.right}</u></p></button>`).join('') || `<p class="fine">${T('没有符合的车。')}</p>`}</div></div>`;
  }

  // ------------------------------------------------------------------ actions
  act(a: string) {
    const [k, x = '', y = ''] = a.split(':'), uid = this.car.uid, h = this.h;
    const go = (c: Command, done = '') => { const r = h.run(c); if (!r.ok) this.say(r.why, true); else if (done) this.say(done); this.render(); return r.ok; };
    const look = (top = false) => { h.sound('tap'); this.render(top); };
    switch (k) {
      case 'tab': this.tab = x as Tab; this.f = { make: '', by: 'make', only: false }; this.tint = -1; this.rim = null; look(true); return;
      case 'sub': this.sub = x as Sub; this.tint = -1; this.rim = null; look(true); return;
      case 'next': this.next(+x); return;
      case 'car': this.tint = -1; this.rim = null; go({ t: 'select', uid: x }); return;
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
      case 'cars': h.sound('tap'); this.sheet('cars'); return;
      case 'by': this.f.by = x; h.sound('tap'); this.sheet('cars'); return;
      case 'only': this.f.only = !this.f.only; h.sound('tap'); this.sheet('cars'); return;
      case 'mk': this.f.make = x; h.sound('tap'); this.sheet('cars'); return;
      case 'take': this.sheet(''); this.act(a.slice(5)); return;
      case 'rim': this.rim = x ? `${x}.${(this.rim ?? this.car.rim ?? '').split('.')[1] ?? 'silver'}` : ''; look(); return;
      case 'finish': this.rim = `${(this.rim ?? this.car.rim ?? '').split('.')[0] || 'star'}.${x}`; look(); return;
      case 'wheels': if (this.rim !== null && go({ t: 'wheels', uid, rim: this.rim }, this.rim ? T('轮毂换好了') : T('换回原厂轮毂'))) this.rim = null; return;
      case 'body': go({ t: 'body', uid, wide: x === '1' }, x === '1' ? T('宽体装好了') : T('换回原厂车身')); return;
      case 'sell': go({ t: 'sellPart', part: x as PartId }, T`已卖出  +${money(sellPrice(x as PartId))}`); return;
      case 'offer': go({ t: 'buyOffer', i: +x }, T('已入仓库')); return;
      case 'turf': go({ t: 'turf', key: x as TurfKey }); return;
      case 'scrap': case 'race': case 'reset': case 'abandon': case 'start': case 'settings': h.sound('tap'); this.sheet(k); return;
      case 'tier': if (go({ t: 'start', tier: x as TierId })) this.sheet(''); return;
      case 'yes':
        this.sheet('');
        if (x === 'scrap') go({ t: 'scrap', uid }, T('已拆解')); else if (x === 'race') go({ t: 'race', boss: BOSSES[this.bossI].n });
        else if (x === 'abandon') h.run({ t: 'abandon' }); else if (x === 'reset') { h.run({ t: 'reset' }); this.boss = -1; this.render(true); }
        return;
      case 'close': h.sound('tap'); if (x === 'hint') localStorage.setItem('getaway.hint', '1'); this.sheet(this.h.view.phase === 'garage' ? '' : 'pause'); return;
      case 'resume': h.run({ t: 'pause', on: false }); this.sheet(''); return;
      case 'set': go(x === 'weather' ? { t: 'setting', key: x, value: WEATHER_KINDS[+y] } : { t: 'setting', key: x as 'kmh', value: x === 'camera' || x === 'hour' ? +y : y === '1' }); this.sheet('settings'); return;
      case 'free': h.trial(x === '1'); h.sound('tap'); this.sheet('settings'); return;
      case 'photo': h.photo(); return;
      case 'credits': h.sound('tap'); this.sheet('credits'); return;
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
    const n = p.cars.length, some = this.tab === 'garage' ? n > 1 : PICKS.includes(this.tab); cls(this.root, 'fresh', this.tab === 'garage' && some && !p.chose);
    if (some !== !!this.turn.firstChild) this.turn.innerHTML = some ? `<button data-act="next:-1" aria-label="${T('上一辆')}">${icon('next')}</button><button data-act="next:1" aria-label="${T('下一辆')}">${icon('next')}</button>` : '';
    const s = this.col.querySelector<HTMLElement>('.scroll'); if (s) s.scrollTop = keep;
    if (s?.classList.contains('list')) { const o = s.querySelector<HTMLElement>('.on'), y = o ? o.offsetTop - s.offsetTop : 0; if (o && (y < s.scrollTop || y + o.offsetHeight > s.scrollTop + s.clientHeight - 24)) s.scrollTop = Math.max(0, y - s.clientHeight / 3); }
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
      const worn = c.raids > FATIGUE_FROM ? T`旧车：出车 ${c.raids} 局，修车更贵` : T`出车 ${c.raids} 局 · 估值 ${money(carValue(c))}`;
      body = row('shield', T('耐久'), c.durability, e.durability, '', 'repair', T('修车'), repairCost(p, c), 0.45) + row('fuel', T('油量'), c.fuel, e.tank, 'L', 'refuel', T('加油'), refuelCost(p, c), 0.3) + row('gear', T('可靠性'), c.reliability, e.reliability, '%', 'service', T('保养'), serviceCost(p, c), 0.75)
        + (c.trial ? `<p class="fine">${T('试驾车：随便开。每次出车都是满状态，撞毁、被捕都不会丢。')}</p>` : c.loaner ? `<p class="fine">${T('借来的车：每次出车都是满状态，丢了不用赔，但不能改装。')}</p>` : `<div class="rw thin"><p class="fine">${worn}</p>${btn('scrap', T('拆解'), { k: 'ghost' })}</div>`);
    } else if (this.sub === 'tune') {
      body = UPGRADES.map((u) => {
        const l = c.upgrades[u.key], full = l >= u.max, cost = full ? 0 : upgradeCost(u.key, l);
        return `<div class="rw"><div class="up">${icon(UP_ICON[u.key])}<div><h3>${u.name}${pips(l, u.max)}</h3><p>${u.desc}</p></div></div>${lent ? '' : full ? `<span class="ok">${T('满级')}</span>` : btn('up:' + u.key, '', { price: cost, poor: poor(cost) })}</div>`;
      }).join('') + (lent ? `<p class="fine">${T`${c.trial ? T('试驾车') : T('借来的车')}不能改装。去车行买一台自己的。`}</p>` : '');
    } else if (this.sub === 'parts') {
      const slot = (id?: PartId) => (id ? `<button class="slot full" data-act="unfit:${id}">${lootArt(id)}<span>${part(id).name}</span><small>${T('点击拆下')}</small></button>` : `<div class="slot">${icon('chip')}<span>${T('空位')}</span></div>`);
      const have = PARTS.filter((x) => (p.stashParts[x.id] ?? 0) > 0);
      body = `<div class="slots">${Array.from({ length: MAX_PARTS }, (_, i) => slot(c.parts[i])).join('')}</div>` + (have.length ? have.map((x) => {
        const on = c.parts.includes(x.id), full = c.parts.length >= MAX_PARTS;
        return `<div class="rw"><div class="up art">${lootArt(x.id)}<div><h3>${x.name}<em class="num">×${p.stashParts[x.id]}</em></h3><p>${x.desc}</p></div></div>${btn('fit:' + x.id, on ? T('已装') : full ? T('已满') : T('装上'), { off: lent || on || full })}</div>`;
      }).join('') : `<p class="fine">${T('仓库是空的。送完单可能掉传奇件，成功撤离才能带回来。')}</p>`);
    } else if (this.sub === 'rims') {
      const mine = c.rim ?? '', now = this.rim ?? mine, [w, f] = now.split('.'), same = now === mine;
      body = `<div class="rims"><button class="${now ? '' : 'on'}" data-act="rim:">${T('原厂')}</button>${WHEELS.map(([k, n]) => `<button class="${w === k ? 'on' : ''}" data-act="rim:${k}">${n}</button>`).join('')}</div><div class="paints fin">${FINISHES.map(([k, n, v]) => `<button class="${now && f === k ? 'on' : ''}" style="--c:${v}" data-act="finish:${k}" aria-label="${n}" title="${n}"></button>`).join('')}</div>${btn('wheels', same ? T('选一套轮毂') : now ? T('装上这套轮毂') : T('换回原厂轮毂'), { k: 'wide', off: c.loaner || same, ...(c.trial || !now ? {} : { price: RIM_COST, poor: poor(RIM_COST) }) })}${c.loaner ? `<p class="fine">${T('借来的车不能换轮毂。')}</p>` : ''}`;
    } else {
      const cur = this.tint < 0 ? c.paint : this.tint, same = cur === c.paint;
      body = `${c.model === 'altima' ? btn(c.livery === 'wide' ? 'body:0' : 'body:1', c.livery === 'wide' ? T('换回原厂车身') : T('装上宽体套件'), { k: 'wide' }) : ''}<div class="paints">${PAINTS.map((v) => `<button class="${cur === v ? 'on' : ''}" style="--c:${hex(v)}" data-act="tint:${v}" aria-label="${hex(v)}"></button>`).join('')}</div>${btn('paint', same ? T('选一个颜色') : T('喷这个颜色'), { k: 'wide', off: c.loaner || same || !!MORE[c.model]?.fixedPaint || (!c.trial && !!c.livery && c.livery !== 'wide'), ...(c.trial ? {} : { price: PAINT_COST, poor: poor(PAINT_COST) }) })}
        ${c.loaner ? `<p class="fine">${T('借来的车不能喷漆。')}</p>` : c.livery && c.livery !== 'wide' ? `<p class="fine">${T('专属涂装仅试驾车能改。')}</p>` : ''}`;
    }
    const kind = c.trial ? T('试驾') : c.loaner ? T('免费借用') : c.legendary ? `<b class="gold">${T('传奇')}</b>` : s.tag.split(' · ').pop()!;
    const col = `<div class="title"><h1>${esc(short(c.name))}</h1><p>${year(c.name) ? year(c.name) + ' · ' : ''}${DRIVE[s.drive]} · ${kind}</p></div><div class="subs">${SUBS.map(([k, n]) => `<button class="${this.sub === k ? 'on' : ''}" data-act="sub:${k}">${n}</button>`).join('')}</div><div class="scroll">${body}</div>`;
    const chip = (o: OwnedCar) => {
      const m = effective(o), a = [o.durability / m.durability, o.fuel / m.tank, o.reliability / m.reliability];
      return `<button class="chip ${o.uid === c.uid ? 'on' : ''} ${o.legendary || o.uid.startsWith('try-legend') ? 'leg' : ''}" data-act="car:${o.uid}"><span><i style="background:${hex(o.paint)}"></i>${NICK[o.model]}</span><u>${a.map((v) => `<b class="${v < 0.4 ? 'bad' : ''}"><i style="width:${Math.round(v * 100)}%"></i></b>`).join('')}</u></button>`;
    };
    // many cars: those next to the chosen one, in the order and under the filter of the page of all cars
    const many = p.cars.length > 6, L = this.stock(), at = L.findIndex((x) => x.on), shown = many ? (at < 0 ? [c] : L.slice(Math.max(0, at - 6), at + 9).map((x) => p.cars.find((o) => 'car:' + o.uid === x.act)!)) : p.cars;
    return [col + `<div class="own">${bars(c)}</div>`, `<div class="row"><h4>${many ? this.allCars() : p.cars.length > 1 ? T('选一辆车') : ''}${p.cars.length > 1 && !many ? `<b class="num">${p.cars.indexOf(c) + 1} / ${p.cars.length}</b>` : ''}</h4><div class="fleet scroll x">${shown.map(chip).join('')}${p.cars.some((o) => o.trial) ? '' : `<span class="room num">${p.cars.filter((o) => !o.loaner && !o.trial).length}/${garageSlots(p)}</span>`}</div></div><button class="go" data-act="start">${T`出车${icon('next')}`}</button>`];
  }
  private tDealer(): [string, string] {
    const p = this.p, legend = (m: CarModel) => p.cars.some((c) => c.legendary && c.model === m);
    const L = LEGENDS.find((x) => 'L' + x.key === this.pick), s = spec(L ? L.model : this.pick as CarModel), cmp: Compared = L ? { model: L.model, upgrades: L.upgrades, livery: L.livery, legendary: true } : { model: s.model };
    const full = p.cars.filter((o) => !o.loaner && !o.trial).length >= garageSlots(p);
    const got = L && legend(L.model);
    const act = L ? `<div class="locked">${icon(got ? 'check' : 'lock')}<span>${got ? T('已经在你的车库里') : `${T('进城找金色扣押场')}<br>${T('破门 $1,000 开走它')}`}</span></div>` : btn('buy:' + s.model, full ? T('车位已满') : T('买下'), { k: 'big', off: full, price: s.price, poor: p.cash < s.price });
    return [this.rows(), `<div class="plate2 ${L ? 'leg' : ''}"><div class="what"><h2>${short(L ? L.name : s.name)}</h2><p>${L?.livery.startsWith('cop:') ? T('警队自己的宽体车：涂装没撕，马力、抓地和车身都远超巡逻版。') : L?.key === 's4' ? T('重甲 V8，预装防爆胎与三级防滚架，被警方扣着。') : s.blurb}</p><small>${T`对比当前：${esc(short(this.car.name))}`}</small></div>${bars(cmp, this.car)}<div class="do">${act}</div></div>`];
  }
  private tMarket(): [string, string] {
    const p = this.p, have = PARTS.filter((x) => (p.stashParts[x.id] ?? 0) > 0);
    const offers = p.market.map((o, i) => {
      const x = part(o.part), off = Math.round((1 - o.price / x.value) * 100), deal = off > 0 ? T`低于行情 ${off}%` : off < 0 ? T`高于行情 ${-off}%` : T('行情价');
      return `<div class="offer ${o.sold ? 'sold' : ''}">${lootArt(x.id)}<div><h3>${x.name}</h3><p>${x.desc}</p><small>${deal}</small></div>${o.sold ? `<span class="ok">${T('已买')}</span>` : btn('offer:' + i, T('买入'), { price: o.price, poor: p.cash < o.price })}</div>`;
    }).join('');
    const mine = have.map((x) => `<div class="offer">${lootArt(x.id)}<div><h3>${x.name}<em class="num">×${p.stashParts[x.id]}</em></h3><p>${x.desc}</p></div>${btn('sell:' + x.id, T('卖出'), { price: sellPrice(x.id) })}</div>`).join('');
    return [`<div class="scroll"><h4>${T('黑市现货')}<small>${T('撤离后换新货')}</small></h4>${offers || `<p class="fine">${T('今天没货。')}</p>`}<h4>${T('我的仓库')}<small>${T('卖出抽成 10%')}</small></h4>${mine || `<p class="fine">${T('仓库里没有传奇件。劫案越大越容易掉。')}</p>`}</div>`, ''];
  }
  private tTurf(): [string, string] {
    const p = this.p;
    const rows = TURF.map((t) => {
      const l = p.turf[t.key], full = l >= t.costs.length, cost = t.costs[l] ?? 0;
      return `<div class="rw"><div class="up">${icon(TURF_ICON[t.key])}<div><h3>${t.name}${pips(l, t.costs.length)}</h3><p>${t.desc}</p></div></div>${full ? `<span class="ok">${T('满级')}</span>` : btn('turf:' + t.key, '', { price: cost, poor: p.cash < cost })}</div>`;
    }).join('');
    const shown = RELICS.map((r) => { const n = p.museum[r.id] ?? 0; return `<figure class="${n ? '' : 'none'}">${lootArt(r.id)}<figcaption>${r.name.split(' · ')[0]}<b class="num">${n ? '×' + n : T('暂无')}</b></figcaption></figure>`; }).join('');
    return [`<div class="scroll">${rows}</div>`, `<div class="mus"><h4>${T('私人展厅')}<small>${T('你带出来过的大红')}</small></h4><div>${shown}</div></div>`];
  }
  private tSlip(): [string, string] {
    const p = this.p, i = this.bossI, b = BOSSES[i], c = this.car, won = (k: number) => p.beaten.includes(BOSSES[k].livery), shut = (k: number) => !won(k) && !bossOpen(p.beaten, k), mine = c.loaner ? T('借来的车') : NICK[c.model];
    const why = won(i) ? T('已击败') : c.loaner ? T('借来的车不能押') : shut(i) ? T('先赢下前一位') : '';
    return [this.rows(), `<div class="plate2"><div class="what"><h2>${b.route}</h2><p>${T('赢：')}<b class="win">${T`他的 ${NICK[b.model]}`}</b></p><p>${T('外加')} <b class="win num">${money(b.prize)}</b></p>${c.trial ? `<p>${T('输：试驾车不用交')}</p>` : `<p>${T('输：')}<b class="lose">${mine}</b> ${T('归他')}</p>`}</div>${bars({ model: b.model, upgrades: b.upgrades }, c)}<div class="do">${btn('race', why || T('押车开赛'), { k: 'big slip', off: !!why })}</div></div>`];
  }

  // ------------------------------------------------------------------ sheets over everything
  sheet(n: string) {
    this.open = n; clearTimeout(this.hold); const o = this.over, v = this.h.view; o.className = 'over' + (n ? ' on ' + n : ''); cls(this.root, 'under', !!n);
    if (!n) { o.innerHTML = ''; if (v.phase === 'garage') this.render(); return; }
    const p = this.p, c = this.car, x = `<button class="x" data-act="close" aria-label="${T('关闭')}">${icon('close')}</button>`;
    const ask = (title: string, text: string, act: string, verb: string) => `<div class="ask"><h1>${title}</h1><p>${text}</p><div>${btn('close', T('算了'), { k: 'ghost' })}<button class="b hold" data-act="yes:${act}"><i></i><span>${T`按住 · ${verb}`}</span></button></div></div>`;
    if (n !== 'controls') this.how = '';
    if (n === 'cars') {
      const was = o.querySelector('.pkm')?.scrollTop ?? 0; o.innerHTML = this.picker() + x; o.querySelector('.pkm')!.scrollTop = was;
      const g = o.querySelector<HTMLElement>('.pkg')!, on = g.querySelector<HTMLElement>('.on'); if (on) g.scrollTop = Math.max(0, on.offsetTop - g.offsetTop - g.clientHeight / 3);
    } else if (n === 'controls') o.innerHTML = x + controlsPage(this.how || this.h.device());
    else if (n === 'start') o.innerHTML = x + this.tiers(c);
    else if (n === 'credits') {
      o.innerHTML = `${x}<h1>${T('车模署名')}</h1><div class="credits scroll">${MORE_CREDITS.map((c) => `<p><a href="${esc(c.link)}" target="_blank" rel="noopener">${esc(c.title)}</a><span>${esc(c.by)} · ${esc(c.licence)}</span></p>`).join('')}</div><p class="credit">${T('都有改动：减面、材质和车灯重做。本游戏免费，不作商业用途。')}</p>`;
    } else if (n === 'settings') {
      const seg = (l: string, k: string, cur: number, opts: string[]) => `<div class="set"><span>${l}</span><div class="seg">${opts.map((t, i) => `<button class="${i === cur ? 'on' : ''}" data-act="${k}:${i}">${t}</button>`).join('')}</div></div>`, s = p.settings;
      o.innerHTML = `${x}<h1>${T('设置')}</h1><div class="sets">${v.phase === 'garage' ? seg(T('语言'), 'lang', LANG === 'zh' ? 1 : 0, ['English', '中文']) : ''}${seg(T('声音'), 'set:muted', s.muted ? 1 : 0, [T('开'), T('静音')])}${seg(T('速度'), 'set:kmh', s.kmh ? 1 : 0, ['mph', 'km/h'])}${this.h.device() === 'touch' ? '' : seg(T('G 力表'), 'set:gforce', s.gforce ? 1 : 0, [T('关'), T('开')])}${seg(T('镜头'), 'set:camera', s.camera, CAMERAS)}${seg(T('天气'), 'set:weather', WEATHER_KINDS.indexOf(s.weather), WEATHER_KINDS.map((k) => WEATHER_NAMES[k]))}${seg(T('白天场时段'), 'set:hour', s.hour ?? 0, [T('轮换'), T('正午'), T('傍晚')])}${seg(T('雷达'), 'north', this.h.northUp() ? 1 : 0, [T('随车转'), T('北在上')])}${v.phase === 'garage' ? `${seg(T('选车'), 'free', this.h.trial() ? 1 : 0, [T('按进度'), T('全部可开')])}<div class="set"><span>${T('存档')}</span>${btn('reset', T('清空存档'), { k: 'ghost' })}</div>` : ''}</div><p class="credit">${T('地图 © OpenStreetMap contributors（ODbL）· 激光雷达 USGS / Utah UGRC · 航拍 USDA NAIP')}<br>${T('BMW M5 (G90) 车模：')}<a href="https://sketchfab.com/3d-models/bmw-g90-m5-9dc9e5c88bec4faa94552fdd0b76ed21" target="_blank" rel="noopener">BMW G90 M5</a>, JUST GAME, <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>${T('，有改动')}<br>${T('奥迪 A7L 车模：')}<a href="https://sketchfab.com/3d-models/audi-a7-l-7a3381323e18403ba80c8f4b595dc944" target="_blank" rel="noopener">Audi A7 L</a>, Nieve5677, <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>${T('，有改动')}${MORE_CREDITS.length ? `<br>${btn('credits', T`其余 ${MORE_CREDITS.length} 辆车模的作者与许可`, { k: 'ghost' })}` : ''}</p>`;
    } else if (n === 'pause') {
      const r = v.raid;
      const now = r ? T`本局 ${money(r.earned)}${r.trunk.length ? T` · 后备箱 ${r.trunk.length} 件` : ''}${r.streak ? T` · 连单 ×${r.mult.toFixed(2)}` : ''}` : v.race ? T`对手 ${v.race.bossName}` : '';
      o.innerHTML = `<div class="paused"><h1>${T('暂停')}</h1><p>${now}</p>${btn('resume', T('继续'), { k: 'big' })}${btn('photo', T('拍照'), { k: 'ghost' })}${btn('controls', T('操作说明'), { k: 'ghost' })}${btn('settings', T('设置'), { k: 'ghost' })}${btn('abandon', T('放弃这一局'), { k: 'ghost red' })}</div>`;
    } else if (n === 'scrap') o.innerHTML = ask(T('拆解 ') + esc(short(c.name)), T`拆掉得 ${money(scrapValue(c))}。车上的传奇件退回仓库，车不会回来。`, 'scrap', T('拆解'));
    else if (n === 'race') { const b = BOSSES[this.bossI]; o.innerHTML = ask(T`押上 ${esc(short(c.name))}`, T`对手 ${rankOf(b)} ${b.name}，${short(b.car)}。${c.trial ? T('你开的是试驾车，输了也不用交。') : T('输了、被捕或撞毁，这台车就归他。')}`, 'race', T('确认开赛')); }
    else if (n === 'reset') o.innerHTML = ask(T('清空存档'), T('钱、车、改装和展厅全部归零，无法恢复。'), 'reset', T('清空'));
    else if (n === 'abandon') o.innerHTML = ask(T('放弃这一局'), v.race ? T('等于认输：自己的车归对手。') : (v.raid?.heat ?? 0) > 0 ? T('警察还在追，放弃等于被捕：自己的车、收入和后备箱全没，只留暗格里的。') : T('车会拖回车库，但这一局的收入和后备箱作废。'), 'abandon', T('放弃'));
    else if (n === 'hint') {
      const cards: [Icon, string, string][] = [...(p.cars.length > 1 ? [['car', T('选一辆车'), T('点车两边的箭头，或下面的车名。每辆车都能开。')] as [Icon, string, string]] : []), ['person', T('接单'), T('白色是乘客，开得稳有小费。黄色是限时劫案，钱多，警察也多。')], ['bag', T('见好就收'), T('每送一单，下一单加价 25%。掉落的宝物在后备箱里，撤离了才归你。')], ['garage', T('活着回来'), T('甩掉警察，开进绿色车库。撞毁或被捕会失去自己的车。')]];
      o.innerHTML = `<h1>${T('第一次出车')}</h1><div class="hints">${cards.map(([i, t, d]) => `<div>${icon(i)}<h2>${t}</h2><p>${d}</p></div>`).join('')}</div>${btn('close:hint', T('知道了'), { k: 'big' })}`;
    } else if (n === 'result' && v.result) this.result(v.result);
  }
  private tiers(c: OwnedCar) {
    const p = this.p, e = effective(c), val = carValue(c), bad = [c.fuel < e.tank * 0.3 && T('油量偏低'), c.durability < e.durability * 0.45 && T('车身受损'), c.reliability < 65 && (STALLS ? T('容易熄火') : T('发动机不稳'))].filter(Boolean);
    const look: Record<TierId, [Icon, string]> = { day: ['sun', T('低危劫案为主')], midnight: ['moon', T('至少一单高危劫案')], redalert: ['siren', T('路障多，必有联邦大劫案')] };
    const card = (id: TierId) => {
      const t = TIERS[id], rich = !!c.trial || val >= t.minValue, pays = !!c.trial || p.cash >= t.fee, li = (ok: boolean, l: string, r: string) => `<li class="${ok ? '' : 'no'}">${l}<b class="num">${r}</b></li>`;
      return `<div class="tier ${id} ${rich && pays ? '' : 'shut'}">${icon(look[id][0], 'big')}<h2>${t.name}</h2><p>${look[id][1]}</p><ul>${li(rich, T('车辆估值'), t.minValue ? '≥ ' + money(t.minValue) : T('不限'))}${li(pays, T('入场费'), t.fee && !c.trial ? money(t.fee) : T('免费'))}${li(true, T('起步警星'), T`${t.heat} 星`)}<li class="gold">${T('掉率')}<b class="num">×${t.loot.toFixed(1)}</b></li></ul>${btn('tier:' + id, !rich ? T('估值不够') : !pays ? T('钱不够') : T('出车'), { k: 'big', off: !rich || !pays })}</div>`;
    };
    return `<h1>${T('选择场次')}</h1><p class="sub">${esc(short(c.name))} · ${c.trial ? T('试驾车，哪一场都能去') : T`估值 ${c.loaner ? T('无（借来的车）') : money(val)}`}${bad.length ? ` · <b>${bad.join(LANG === 'zh' ? '，' : ', ')}</b>` : ''}</p><div class="tiers">${card('day')}${card('midnight')}${card('redalert')}</div>`;
  }

  // ------------------------------------------------------------------ the story of the run, line by line
  private result(r: RunResult) {
    const good = r.outcome === 'extracted' || r.outcome === 'race-won', tow = r.outcome === 'towed', lost = r.lostCar && short(r.lostCar), got = r.newCar && short(r.newCar);
    let i = 0; const at = () => `style="--i:${i++}"`;
    const fate = (k: string, ic: Icon, small: string, big: string) => `<div class="fate ${k}" ${at()}>${icon(ic)}<div><small>${small}</small><h2>${esc(big)}</h2></div></div>`;
    this.over.classList.add(good ? 'good' : tow ? 'info' : 'bad');
    this.over.innerHTML = `<div class="story"><h1 ${at()}>${esc(r.title)}</h1><ol class="scroll">${r.lines.map((l) => `<li ${at()} class="${l.tone ?? ''}"><span>${esc(l.label)}</span><b class="num">${esc(l.value)}</b></li>`).join('')}</ol></div>
      <div class="spoils">${r.loot.length ? `<div class="haul">${r.loot.slice(0, 6).map((l) => `<figure ${at()} class="${l.kind}">${lootArt(l.id)}<figcaption>${esc(l.name.split(' · ')[0])}<b class="num">${money(l.value)}</b></figcaption></figure>`).join('')}</div>` : ''}
      ${got ? fate('won', 'slip', T('新车到手'), got) : ''}${lost ? fate('lost', 'car', T('永久失去'), lost) : ''}${!r.loot.length && !got && !lost ? (good || tow ? fate('', 'garage', T('车回到了车库'), short(this.car.name)) : fate('', 'garage', T('两手空空'), T('下次再来'))) : ''}</div>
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
