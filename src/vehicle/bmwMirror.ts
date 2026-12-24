// The glass of the 328's door mirrors: the model has only the empty housings. Measured in their openings; the bake (tools/vehicle/build.mjs)
// puts it on the car, the cockpit into the driver's view.
const C = [0.897, 0.998], R = [0.0735, 0.0535], SLOPE = 0.58, Z = -0.36, N = 28;
/** Positions, normals and indices of one glass; side: +1 right, -1 left. Seen from behind the car. */
export function mirrorGlass(side: number): { pos: Float32Array; nrm: Float32Array; idx: Uint32Array } {
  const pos: number[] = [C[0] * side, C[1], Z], nrm: number[] = [], idx: number[] = [], l = Math.hypot(1, SLOPE);
  for (let i = 0; i < N; i++) { const a = (i / N) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), q = (v: number) => Math.sign(v) * Math.abs(v) ** 0.8, x = q(c) * R[0], y = q(s) * R[1]; pos.push((C[0] + x) * side, C[1] + y, Z + x * SLOPE); idx.push(0, ...(side > 0 ? [i + 1, ((i + 1) % N) + 1] : [((i + 1) % N) + 1, i + 1])); }
  for (let i = 0; i <= N; i++) { const x = i ? (pos[i * 3] * side - C[0]) / R[0] : 0, y = i ? (pos[i * 3 + 1] - C[1]) / R[1] : 0, nx = -SLOPE / l + x * 0.05, ny = y * 0.04, nz = 1 / l, k = Math.hypot(nx, ny, nz); nrm.push((nx / k) * side, ny / k, nz / k); }   // very slightly domed, as the real ones
  return { pos: Float32Array.from(pos), nrm: Float32Array.from(nrm), idx: Uint32Array.from(idx) };
}
