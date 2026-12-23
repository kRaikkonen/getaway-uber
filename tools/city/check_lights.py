"""Every signal and street lamp of the map must stand in the game. python tools/city/check_lights.py"""
import json,math,glob
K=111319.5*math.cos(math.radians(40.7642)); f=lambda n:((n['lon']+111.87)*K,-(n['lat']-40.7642)*111052); S={};L={};ways=[];N={}
for g in glob.glob('D:/rally/geodata/slc/osm*/*.json'):
  try: d=json.load(open(g,encoding='utf8'))
  except Exception: continue
  for e in d.get('elements',[]) if isinstance(d,dict) else []:
    t=e.get('tags',{})
    if e['type']=='node' and 'lat' in e:
      if t.get('highway')=='traffic_signals': S[e['id']]=(f(e),t)
      if t.get('highway')=='street_lamp': L[e['id']]=(f(e),t)
    if e['type']=='way' and t.get('highway') and t.get('name'): ways.append((t['name'],[f(p) for p in e.get('geometry',[]) if p]))
b=json.load(open('public/city/city.json',encoding='utf8'))['bounds']; b=b if isinstance(b,list) else [b.get(k) for k in ('x0','z0','x1','z1')]
print('bounds',b); B=lambda p:-2064<p[0]<2186 and -892<p[1]<686
F=json.load(open('public/city/scene.json',encoding='utf8'))['furn']
def miss(A,R,d): return [(p,t) for p,t in A.values() if B(p) and min(math.hypot(p[0]-r[0],p[1]-r[2]) for r in R)>d]
def names(p): return sorted({n for n,g in ways if any(math.hypot(p[0]-q[0],p[1]-q[1])<22 for q in g)})
C=[]
for p,t in miss(S,F['signals'],35):
  for c in C:
    if math.hypot(c[0][0]-p[0],c[0][1]-p[1])<45: c[1].append(t); break
  else: C.append((p,[t]))
print('signals',sum(B(p) for p,_ in S.values()),'missing',sum(len(c[1]) for c in C))
for p,t in C: print('  ',round(p[0]),round(p[1]),len(t),names(p),{k:v for q in t for k,v in q.items() if k!='highway'})
m=miss(L,F['lamps'],6); print('lamps',sum(B(p) for p,_ in L.values()),'missing',len(m),[(round(p[0]),round(p[1])) for p,_ in m])
