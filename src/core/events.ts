export class Bus<M extends object> {
  private m = new Map<keyof M, Set<(p: any) => void>>();
  on<K extends keyof M>(k: K, f: (p: M[K]) => void) { let s = this.m.get(k); if (!s) this.m.set(k, (s = new Set())); s.add(f); return () => { s!.delete(f); }; }
  emit<K extends keyof M>(k: K, p: M[K]) { for (const f of this.m.get(k) ?? []) f(p); }
}
