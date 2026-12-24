// Everything drawn over the picture. main.ts makes one and calls update() every frame.
import { T } from '../core/lang.ts';
import type { Bus } from '../core/events.ts';
import type { CarSpecRow, CityQuery, Command, CommandResult, GameEvents, GameView, Phase } from '../core/types.ts';
import type { Input, InputContext } from '../input/input.ts';
import { addCss, cls, el, wireScale } from './dom.ts';
import { icon } from './icons.ts';
import { Garage, type Showroom } from './garage.ts';
import { Hud } from './hud.ts';
import type { Projector } from './markers.ts';
import hudCss from './hud.css?raw';
import garageCss from './garage.css?raw';

/** What the UI uses of Game (src/game/game.ts). */
export interface UiGame { readonly view: GameView; readonly events: Bus<GameEvents>; readonly specs: CarSpecRow[]; cmd(c: Command): CommandResult; trial?(on?: boolean): boolean }
const IDLE: InputContext = { driving: false, stalled: false, crank: 0, nitro: 0, smokes: 0, impound: '', refuel: '', tow: '', stash: '' };
/** How long the last picture of a run stays, under its banner, before the result opens. */
const CURTAIN = 2.3;

export class Ui {
  readonly root: HTMLElement; readonly hud: Hud; readonly garage: Garage;
  /** The pause menu's way into the photo mode. */
  onPhoto: (() => void) | null = null;
  private phase: Phase | '' = ''; private paused = false; private held = 0; private uiSounds = 0; private turn: HTMLElement;
  constructor(host: HTMLElement, private game: UiGame, city: CityQuery, private input: Input) {
    wireScale(); addCss(hudCss, 'css-hud'); addCss(garageCss, 'css-garage');
    this.root = el('<div class="gu"></div>'); host.append(this.root);
    this.hud = new Hud(city, input, game.events); this.hud.radar.northUp = localStorage.getItem('getaway.north') === '1';
    game.events.on('ui', () => { this.uiSounds++; });
    this.garage = new Garage({
      get view() { return game.view; },
      run: (c) => { const n = this.uiSounds, r = game.cmd(c); if (this.uiSounds === n) game.events.emit('ui', { kind: r.ok ? 'tap' : 'deny' }); return r; },
      sound: (kind) => game.events.emit('ui', { kind }), photo: () => this.onPhoto?.(), device: () => input.device,
      trial: (on) => { if (on !== undefined) localStorage.setItem('getaway.free', on ? '1' : '0'); return !!game.trial?.(on); },
      northUp: (on) => { if (on !== undefined) { this.hud.radar.northUp = on; localStorage.setItem('getaway.north', on ? '1' : '0'); } return this.hud.radar.northUp; },
    });
    this.turn = el(`<div class="turn">${T`${icon('phone')}横过来玩更顺手`}</div>`);
    this.root.append(this.hud.root, this.garage.root, this.garage.over, this.turn, this.garage.note);
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.pause(true); });
  }
  /** The car the garage's 3D showroom should show now (the dealer's choice, a rival's car, a colour being tried). */
  get showroom(): Showroom { return this.garage.showroom; }
  get coming(): Showroom[] { return this.garage.coming; }
  waiting(p: number) { this.garage.waiting(p); }
  private get driving() { const p = this.game.view.phase; return p === 'raid' || p === 'race'; }
  private pause(on: boolean) { if (this.driving && this.game.view.paused !== on) this.game.cmd({ t: 'pause', on }); }

  update(dt: number, camera: Projector) {
    const v = this.game.view, press = this.input.controls.press, g = this.garage;
    if (this.input.mute) { this.input.mute = false; this.game.cmd({ t: 'setting', key: 'muted', value: !v.profile.settings.muted }); if (g.open === 'settings') g.sheet('settings'); }
    if (press.pause && this.driving) { press.pause = false; this.pause(!v.paused); }
    if (v.phase !== this.phase) {
      const from = this.phase; this.phase = v.phase; this.held = v.phase === 'result' && from !== '' ? CURTAIN : 0;
      if (v.phase !== 'result') g.sheet('');
      if (v.phase === 'garage') this.hud.reset(); else if (this.driving) this.input.start();
      g.show(v.phase === 'garage');
      if (v.phase === 'result' && !this.held) g.sheet('result');
    }
    if (this.held > 0 && (this.held -= dt) <= 0 && v.phase === 'result') g.sheet('result');
    if (v.paused !== this.paused) { this.paused = v.paused; if (v.paused && this.driving) g.sheet('pause'); else if (['pause', 'abandon', 'settings', 'controls'].includes(g.open)) g.sheet(''); }
    const hud = this.driving || (v.phase === 'result' && this.held > 0);
    cls(this.hud.root, 'on', hud); cls(this.hud.root, 'ended', v.phase === 'result');
    if (hud && !v.paused) this.hud.update(dt, v, camera); else this.input.sync(IDLE);
    cls(this.turn, 'on', this.input.touch && innerHeight > innerWidth && this.driving && !v.paused);
  }
}
