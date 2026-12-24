// @ts-nocheck
import test from 'node:test';
import assert from 'node:assert/strict';
import { Keys, Pedal } from './keys.ts';

const hold = (k: Keys, dir: number, s: number, v: number) => { for (let i = 0; i < Math.round(s * 60); i++) k.step(1 / 60, dir, v); return k.kb; };
test('keyboard steering: a held key reaches full lock, sooner at town speed than on the freeway', () => {
  const slow = new Keys(), fast = new Keys(); hold(slow, 1, 0.08, 5); hold(fast, 1, 0.08, 45); assert.ok(slow.kb > fast.kb, `${slow.kb} ${fast.kb}`);
  assert.equal(hold(new Keys(), 1, 0.6, 45), 1); assert.equal(hold(new Keys(), -1, 0.6, 10), -1);
});
test('keyboard steering: letting go straightens at once and never swings past the middle', () => {
  const k = new Keys(); hold(k, 1, 1, 30); for (let i = 0; i < 6; i++) { k.step(1 / 60, 0, 30); assert.ok(k.kb >= 0); } assert.equal(k.kb, 0);
});
test('keyboard steering: the other key takes over without a pause', () => { const k = new Keys(); hold(k, 1, 1, 30); assert.ok(hold(k, -1, 0.12, 30) < 0); });
test('keyboard steering: a tap is a small correction, smaller at speed', () => { const at = (v: number) => hold(new Keys(), 1, 0.05, v); assert.ok(at(45) < 0.35 && at(10) < 0.5 && at(45) < at(10), `${at(10)} ${at(45)}`); });
test('pedals under keys: down in a tenth of a second or so, up sooner, a tap is a dab', () => {
  const press = (s: number, p = new Pedal(), down = true) => { for (let i = 0; i < Math.round(s * 60); i++) p.step(1 / 60, down); return p; };
  assert.equal(press(0.13).v, 1); assert.ok(press(0.05).v < 0.5); assert.equal(press(0.08, press(1), false).v, 0);
});
