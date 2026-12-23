// @ts-nocheck  Dev: the bot plays the real game in the page. await (await import('/src/dev/play.ts')).play({greed:3})
import { Bot } from '../game/bot';
import { Pilot } from '../game/tools/pilot';
export function play(plan = {}, skill = 0.75) {
  const g = window.__game, p = Object.create(Pilot.prototype); Object.assign(p, { steer: 0, throttle: 0, brake: 0, handbrake: 0, reverse: false, grip: 1, top: 60, surface: 1 }); p.r = g.player;
  const bot = new Bot(g.game, p, plan, skill), read = Object.getPrototypeOf(g.input).read;
  g.input.read = (dt, on) => { const c = read.call(g.input, dt, on); if (!on) return c; const b = bot.step(dt); Object.assign(g.input.controls, { steer: b.steer, throttle: b.throttle, brake: b.brake, handbrake: b.handbrake, nitro: b.nitro }); Object.assign(g.input.controls.press, b.press); return g.input.controls; };
  window.__bot = bot; return bot;
}
/** Simulated seconds, quickly (drawn at 60 Hz steps, not waited for in real time). */
export async function skip(s, until = () => false) { const g = window.__game; g.manual(true); let t = 0; for (; t < s && !until(); t += 1 / 60) { const v = g.view.render; if (Math.round(t * 60) % 20) g.view.render = () => {}; g.frame(1 / 60); g.view.render = v; if (Math.round(t * 60) % 60 === 0) await new Promise((r) => setTimeout(r)); } g.manual(false); return t; }
