import json,sys,collections
h=json.load(open(sys.argv[1],encoding='utf8')); m=h['snapshot']['meta']; nf=m['node_fields']; N=h['nodes']; E=h['edges']; S=h['strings']; w=len(nf); ef=len(m['edge_fields']); types=m['node_types'][0]; et=m['edge_types'][0]
n=len(N)//w; tot=collections.Counter(); 
for i in range(n): tot[types[N[i*w]]]+=N[i*w+3]
print({k:round(v/1e6,1) for k,v in tot.most_common(8)})
big={i for i in range(n) if N[i*w+3]>400000}
par=collections.defaultdict(list); p=0
first=[0]*(n+1)
for i in range(n): first[i+1]=first[i]+N[i*w+nf.index('edge_count')]
for i in range(n):
    for e in range(first[i],first[i+1]):
        t=E[e*ef+2]//w; par[t].append((i,e))
def nm(i): return S[N[i*w+1]][:30]
def en(e): t=et[E[e*ef]]; x=E[e*ef+1]; return str(x) if t in('element','hidden') else S[x][:30]
rows=collections.Counter(); cnt=collections.Counter()
for i in big:
    path=[nm(i)]; c=i; seen={i}
    for _ in range(7):
        q=[x for x in par[c] if x[0] not in seen and et[E[x[1]*ef]]!='weak']
        if not q: break
        q.sort(key=lambda x:(nm(x[0]).startswith('system'),nm(x[0]).startswith('('))); c,e=q[0]; seen.add(c); path.append(f'.{en(e)} < {nm(c)}')
    k=' '.join(path); rows[k]+=N[i*w+3]; cnt[k]+=1
for k,v in rows.most_common(16): print(round(v/1e6,1),'MB x',cnt[k],k[:330])
