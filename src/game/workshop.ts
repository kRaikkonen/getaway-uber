// Repairs at a gas station or a paint shop during a run: tyre, body, engine, one after the other, paid for dollar by dollar as the work goes on. It works
// where a pump or a paint shop is (raid.ts), on a car that stands still. No officer is asked: who stands here can be arrested here.
import { T } from '../core/lang.ts';
import type { RepairPart, RepairView, Tone } from '../core/types.ts';
import { FLAT_TIME, type SurvivalSim } from './survival.ts';

/** m/s: faster than this nobody works on the car. */
export const STILL = 2;
/** Seconds for a fresh flat, for a body from wreck to whole, for 100 points of reliability. */
export const TYRE_TIME = 1, BODY_TIME = 9, ENGINE_TIME = 8;
/** What is not worth opening the bonnet for: 1 % of the body, 3 points of reliability. Once begun, everything is made whole. */
const BODY_MIN = 0.01, ENGINE_MIN = 3, ORDER: RepairPart[] = ['tyre', 'body', 'engine'];
const money = (n: number) => `$${Math.round(n).toLocaleString('en-US')}`, whole = (n: number) => Math.ceil(n - 1e-6);

/** The purse of the run, and $ per point of the car being driven. */
export interface Till { funds(): number; pay(n: number): boolean; rates(): Record<RepairPart, number> }

export class Workshop {
  /** null: nothing to do here */ view: RepairView | null = null;
  private v: RepairView = { state: 'offer', part: 'body', progress: 0, cost: 0, paid: 0, left: 0 };
  private open = false; private broke = false; private paid = 0; private owed = 0; private worked = 0;
  private surv: SurvivalSim; private till: Till; private say: (t: string, tone: Tone) => void; private ready: () => void;
  /** ready: heard when a part is whole again. */
  constructor(surv: SurvivalSim, till: Till, say: (t: string, tone: Tone) => void, ready: () => void) { this.surv = surv; this.till = till; this.say = say; this.ready = ready; }

  private speed(k: RepairPart) { return k === 'tyre' ? FLAT_TIME / TYRE_TIME : k === 'body' ? this.surv.s.durabilityMax / BODY_TIME : 100 / ENGINE_TIME; }
  private worth() { const S = this.surv; return S.missing('tyre') > 0 || S.missing('body') >= S.s.durabilityMax * BODY_MIN || S.missing('engine') >= ENGINE_MIN; }
  /** here: at a pump, slow enough for it; v: m/s. */
  update(dt: number, here: boolean, v: number) {
    if (!here) { if (this.open && this.paid + this.owed >= 1) { this.settle(); this.say(T`没修完就开走了，已付 ${money(this.paid)}`, 'info'); } this.close(); this.broke = false; return; }
    if (!this.open && !this.broke && !this.worth()) { this.view = null; return; }
    const rate = this.till.rates(), still = v < STILL;
    if (!this.open && !this.broke && still) {
      this.open = true; const cost = whole(this.rest(rate)), funds = this.till.funds();
      if (funds >= 1) this.say(funds < cost ? T`修车要 ${money(cost)}，钱不够，能修多少修多少` : T`开始修车，共 ${money(cost)}`, funds < cost ? 'bad' : 'info');
    }
    if (this.open && still) this.work(dt, rate);
    this.show(rate, still);
  }
  private work(dt: number, rate: Record<RepairPart, number>) {
    for (const k of ORDER) {
      const miss = this.surv.missing(k); if (miss <= 0) continue; if (dt <= 0) return;
      const r = rate[k], purse = this.till.funds() - this.owed; if (purse < 0.01) { this.stop(rate); return; }
      const n = Math.min(miss, dt * this.speed(k), purse / r); this.surv.mend(k, n); this.owed += n * r; const t = n / this.speed(k); dt -= t; this.worked += t;
      const d = Math.floor(this.owed + 1e-6); if (d >= 1 && this.till.pay(d)) { this.owed -= d; this.paid += d; }
      if (this.surv.missing(k) <= 0) this.ready();
    }
    if (ORDER.every((k) => this.surv.missing(k) <= 0)) { this.settle(); this.say(T`车修好了，花了 ${money(this.paid)}`, 'good'); this.close(); }
  }
  /** The money is gone: what is done is done, the rest is said. */
  private stop(rate: Record<RepairPart, number>) {
    this.settle(); const left = money(whole(this.rest(rate))), paid = this.paid; this.open = false; this.broke = true;
    this.say(paid ? T`钱花光了：修了 ${money(paid)}，还差 ${left}` : T`修车要 ${left}，钱不够`, 'bad');
  }
  private settle() { const d = Math.min(this.till.funds(), whole(this.owed)); if (d > 0 && this.till.pay(d)) this.paid += d; this.owed = 0; }
  private close() { this.open = false; this.paid = this.owed = this.worked = 0; this.view = null; }
  private rest(rate: Record<RepairPart, number>) { let c = 0; for (const k of ORDER) c += this.surv.missing(k) * rate[k]; return c; }
  private show(rate: Record<RepairPart, number>, still: boolean) {
    const part = ORDER.find((k) => this.surv.missing(k) > 0); if (!part || (!this.open && !this.broke && !this.worth())) { this.view = null; return; }
    const v = (this.view = this.v), rest = this.rest(rate); let t = 0; for (const k of ORDER) t += this.surv.missing(k) / this.speed(k);
    v.state = this.broke ? 'broke' : !this.open ? 'offer' : still ? 'work' : 'wait'; v.part = part; v.progress = this.worked / (this.worked + t); v.paid = this.paid; v.left = whole(rest); v.cost = whole(this.paid + this.owed + rest);
  }
  /** For the line of the objective; '' when there is nothing to say. */
  line(): string {
    const v = this.view; if (!v) return ''; const pct = Math.floor(v.progress * 100), cost = money(v.cost);
    if (v.state === 'offer') return T`停稳就能修车，${cost}`; if (v.state === 'wait') return T('停稳，接着修车'); if (v.state === 'broke') return T`钱不够，还差 ${money(v.left)} 没修`;
    return v.part === 'tyre' ? T`修轮胎 ${pct}% · 共 ${cost}` : v.part === 'body' ? T`修车身 ${pct}% · 共 ${cost}` : T`修发动机 ${pct}% · 共 ${cost}`;
  }
}
