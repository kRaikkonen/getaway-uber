// The car's body and wheels from its Unity prefab (car/carModel). The body parts keep their prefab placement in the
// car frame (the Unity car root: on the ground between the axles); everything under Wheel_XX spins and steers with the
// wheel, everything under Caliper_XX steers only (BrakeCaliperFollower), both about the wheel centre of the prefab,
// moved to where the physics puts the wheel (suspension travel).

import * as THREE from 'three/webgpu';
import { LoadedCar, ModelPart } from './carModel';
import { mergeRigid } from './meshMerge';

const Z = new THREE.Vector3(0, 0, 1);
const WHEELS = ['FL', 'FR', 'RL', 'RR'];

export class CarVisual {
  readonly root = new THREE.Group();
  readonly body = new THREE.Group();
  private wheelGroups: THREE.Group[] = [];
  private wheelSpin: THREE.Group[] = [];
  private pivots: THREE.Vector3[] = [];

  constructor(readonly model: LoadedCar) {
    this.root.name = 'Car_' + model.name;
    this.root.add(this.body);
    for (let i = 0; i < 4; i++) {
      const tag = WHEELS[i];
      const own = model.parts.find((p) => p.info.path === 'Wheel_' + tag)
        ?? model.parts.find((p) => p.info.path.startsWith('Wheel_' + tag + '/'));
      const pivot = own ? new THREE.Vector3(own.info.m[12], own.info.m[13], -own.info.m[14]) : new THREE.Vector3();
      this.pivots.push(pivot);
      const g = new THREE.Group(), spin = new THREE.Group();
      g.add(spin);
      this.wheelGroups.push(g); this.wheelSpin.push(spin);
      this.root.add(g);
    }
    const toPivot = (p: ModelPart, i: number) => {
      p.group.matrix.premultiply(new THREE.Matrix4().makeTranslation(-this.pivots[i].x, -this.pivots[i].y, -this.pivots[i].z));
    };
    for (const p of model.parts) {
      const path = p.info.path;
      const wi = WHEELS.findIndex((t) => path === 'Wheel_' + t || path.startsWith('Wheel_' + t + '/'));
      const ci = WHEELS.findIndex((t) => path === 'Caliper_' + t || path.startsWith('Caliper_' + t + '/'));
      if (wi >= 0) { toPivot(p, wi); this.wheelSpin[wi].add(p.group); }
      else if (ci >= 0) { toPivot(p, ci); this.wheelGroups[ci].add(p.group); }
      else this.body.add(p.group);
    }
    this.splitSteering();
    this.splitWipers();
    this.root.matrixAutoUpdate = false;
  }

  /** The steering wheel: a group at the hub (z = the column towards the driver, y up the wheel), turned by setSteering. */
  readonly steering = new THREE.Group();
  private steerRest = new THREE.Quaternion();

  /** Takes the wheel's triangles (model.steer) out of the body's meshes into the steering group. */
  private splitSteering() {
    const m = this.model, st = m.steer;
    this.steering.name = 'Steering';
    this.root.add(this.steering);
    if (!st) return;
    const z = new THREE.Vector3(st.axis[0], st.axis[1], -st.axis[2]).normalize();
    const x = new THREE.Vector3(0, 1, 0).cross(z).normalize(), y = new THREE.Vector3().crossVectors(z, x);
    this.steering.position.set(st.centre[0], st.centre[1], -st.centre[2]);
    this.steering.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
    this.steerRest.copy(this.steering.quaternion);
    this.steering.updateMatrix();
    const inv = this.steering.matrix.clone().invert();
    for (const e of st.parts) this.takeOut(this.steering, inv, e.r, e.s, e.runs);
  }

  /** Per wiper: the head's, the arm's and the blade's groups, still where they are modelled (their matrices are car/wipers' to set). */
  readonly wipers: { head: THREE.Group; arm: THREE.Group; blade: THREE.Group }[] = [];
  private splitWipers() {
    const both = new Map<THREE.Material, THREE.Material>();
    for (const w of this.model.wipers?.wipers ?? []) {
      const g = [w.head, w.arm, w.blade].map((list, k) => {
        const o = new THREE.Group();
        o.name = ['WiperHead', 'WiperArm', 'WiperBlade'][k];
        o.matrixAutoUpdate = false;
        this.root.add(o);
        for (const [r, s, runs] of list) this.takeOut(o, new THREE.Matrix4(), r, s, runs);
        // seen from the driver's seat they show the side towards the glass, which the models leave open: both sides drawn
        o.traverse((c) => {
          const mesh = c as THREE.Mesh, m = mesh.material as THREE.Material | undefined;
          if (!m || m.side === THREE.DoubleSide) return;
          let d = both.get(m);
          if (!d) { d = m.clone(); d.side = THREE.DoubleSide; both.set(m, d); }
          mesh.material = d;
        });
        return o;
      });
      this.wipers.push({ head: g[0], arm: g[1], blade: g[2] });
    }
  }

  /** Moves triangles (runs of [first, count]) of a renderer's sub-mesh into group (inv: car frame -> group). The dirt
   *  overlay drawn over the same triangles loses them too. */
  private takeOut(group: THREE.Object3D, inv: THREE.Matrix4, r: number, s: number, runs: number[]) {
    const m = this.model, part = m.parts[r], subs = m.geometries[part.info.mesh], src = subs[s], n = src.index!.count;
    // the runs count the model's own triangles: a sub-mesh that gave some away already remembers which it still has
    const ids = (src.userData.tris as Uint32Array | undefined) ?? Uint32Array.from({ length: n / 3 }, (_, t) => t);
    const taken = new Uint8Array(n / 3);
    for (let k = 0; k < runs.length; k += 2) for (let t = 0; t < ids.length; t++) if (ids[t] >= runs[k] && ids[t] < runs[k] + runs[k + 1]) taken[t] = 1;
    const cut = (g0: THREE.BufferGeometry, keep: number) => {
      const ix = g0.index!, out: number[] = [];
      for (let t = 0; t < taken.length; t++) if (taken[t] === keep) out.push(ix.getX(3 * t), ix.getX(3 * t + 1), ix.getX(3 * t + 2));
      const g = new THREE.BufferGeometry();
      for (const k in g0.attributes) g.setAttribute(k, g0.attributes[k]);
      g.setIndex(new THREE.BufferAttribute(new (ix.array as any).constructor(out), 1));
      if (!keep) g.userData.tris = ids.filter((_, t) => !taken[t]);
      g.computeBoundingSphere();
      return g;
    };
    const holder = new THREE.Group();
    holder.matrixAutoUpdate = false;
    holder.matrix.multiplyMatrices(inv, part.group.matrix);
    group.add(holder);
    const isDirt = (k: number) => m.dirtSlots.some(([p, sl]) => p === part && Math.min(sl, subs.length - 1) === k);
    subs.forEach((g0, k) => {
      if (k !== s && !(isDirt(k) && g0.index?.count === n)) return;
      const piece = k === s ? cut(g0, 1) : null, rest = cut(g0, 0);
      part.slots.forEach((mesh, q) => {
        if (!mesh || mesh.geometry !== g0) return;
        if (piece) {
          const w = new THREE.Mesh(piece, mesh.material);
          w.castShadow = mesh.castShadow; w.receiveShadow = mesh.receiveShadow; w.renderOrder = mesh.renderOrder;
          holder.add(w);
        }
        if (rest.index!.count) mesh.geometry = rest;
        else { mesh.removeFromParent(); part.slots[q] = null; }
      });
      subs[k] = rest;
    });
  }

  /** Turns the steering wheel; radians, + clockwise as the driver sees it. */
  setSteering(a: number) { this.steering.quaternion.setFromAxisAngle(Z, -a).premultiply(this.steerRest); }

  /** One draw per material for the body, each wheel and each caliper set (after the lamps and the dirt took their
   *  meshes: they are told which merged mesh replaced theirs). */
  merge(...users: { remap(map: Map<THREE.Mesh, THREE.Mesh>): void }[]) {
    const map = mergeRigid(this.body);
    for (const g of [this.steering, ...this.wipers.flatMap((w) => [w.head, w.arm, w.blade])]) for (const [a, b] of mergeRigid(g)) map.set(a, b);
    for (let i = 0; i < 4; i++) {
      for (const [a, b] of mergeRigid(this.wheelSpin[i])) map.set(a, b);
      for (const [a, b] of mergeRigid(this.wheelGroups[i], new Set([this.wheelSpin[i]]))) map.set(a, b);
    }
    for (const u of users) u.remap(map);
  }

  /** steer: the front wheels, radians, + right; spin, lift: per wheel (radians forwards, metres up from rest). */
  wheels(steer: number, spin: ArrayLike<number>, lift: ArrayLike<number>) {
    for (let i = 0; i < 4; i++) { const g = this.wheelGroups[i], p = this.pivots[i]; g.position.set(p.x, p.y + lift[i], p.z); g.rotation.set(0, i < 2 ? -steer : 0, 0); this.wheelSpin[i].rotation.x = -spin[i]; }
  }

  dispose() {
    this.root.traverse((o) => { if ((o as THREE.Mesh).isMesh) (o as THREE.Mesh).geometry.dispose(); });
  }
}
