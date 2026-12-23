// The largest things in a heap snapshot (tools/shot.mjs --heap) with a path of names to who holds them: node tools/heaptop.mjs file [n]
import fs from 'node:fs';
const S = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), top = +(process.argv[3] ?? 40), m = S.snapshot.meta, NF = m.node_fields, EF = m.edge_fields, N = S.nodes, E = S.edges, T = m.node_types[0], ET = m.edge_types[0], W = NF.length, X = EF.length;
const f = (k) => NF.indexOf(k), nt = f('type'), nn = f('name'), ns = f('self_size'), nc = f('edge_count'), n = N.length / W, par = new Int32Array(n).fill(-1), pe = new Int32Array(n), first = new Int32Array(n + 1); let e = 0; for (let i = 0; i < n; i++) { first[i] = e; e += N[i * W + nc]; } first[n] = e;
const q = [0]; par[0] = 0; for (let h = 0; h < q.length; h++) { const i = q[h]; for (let k = first[i]; k < first[i + 1]; k++) { if (ET[E[k * X]] === 'weak') continue; const j = E[k * X + 2] / W; if (par[j] < 0) { par[j] = i; pe[j] = k; q.push(j); } } }
const nm = (i) => S.strings[N[i * W + nn]].slice(0, 40), en = (k) => { const t = ET[E[k * X]], v = E[k * X + 1]; return t === 'element' || t === 'hidden' ? `[${v}]` : S.strings[v]; };
const path = (i) => { const o = []; for (let k = 0; k < 9 && i && par[i] >= 0; k++) { o.push(`${nm(par[i])}.${en(pe[i])}`.slice(0, 46)); i = par[i]; } return o.join(' < '); };
const by = new Map(); let sum = 0; for (let i = 0; i < n; i++) { const s = N[i * W + ns]; sum += s; const k = T[N[i * W + nt]] + ' ' + nm(i); by.set(k, (by.get(k) ?? 0) + s); }
const mb = (x) => (x / 2 ** 20).toFixed(1); console.log('all', mb(sum), 'MB'); for (const [k, v] of [...by].sort((a, b) => b[1] - a[1]).slice(0, 12)) console.log('  ', mb(v), k);
const L = [...Array(n).keys()].filter((i) => N[i * W + ns] > 4e5).sort((a, b) => N[b * W + ns] - N[a * W + ns]).slice(0, top); for (const i of L) console.log(mb(N[i * W + ns]), path(i));
