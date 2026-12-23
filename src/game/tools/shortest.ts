// @ts-nocheck
/** the shortest way along the streets, driving either way in each of them */
export function shortest({ nodes, edges }, a, b) { const d = new Float64Array(nodes.length).fill(Infinity), done = new Uint8Array(nodes.length), A = edges[a.edge], B = edges[b.edge]; d[A.a] = a.s; d[A.b] = Math.min(d[A.b], A.len - a.s);
  for (;;) { let u = -1; for (let i = 0; i < d.length; i++) if (!done[i] && d[i] < Infinity && (u < 0 || d[i] < d[u])) u = i; if (u < 0) break; done[u] = 1; for (const e of nodes[u].edges) { const E = edges[e], v = E.a === u ? E.b : E.a; d[v] = Math.min(d[v], d[u] + E.len); } }
  return Math.min(a.edge === b.edge ? Math.abs(a.s - b.s) : Infinity, d[B.a] + b.s, d[B.b] + B.len - b.s); }
