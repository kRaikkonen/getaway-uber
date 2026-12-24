"""Many cars at once, then shots/imports/summary.txt:  python tools/vehicle/imports/all.py [--at-once 6] [--only-summary] [id ...]   (no ids: the whole list)
An id whose glb.py or look.py fails gets a line that says FAILED; the summary always covers the whole list, from the reports that are there."""
import sys, os, json, subprocess; from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.normpath(H + '/../../../shots/imports'); L = [k for k in json.load(open(H + '/list.json', encoding='utf-8')) if k != '_']; a = sys.argv[1:]; n = 6
if '--at-once' in a: i = a.index('--at-once'); n = int(a[i + 1]); del a[i:i + 2]
only = '--only-summary' in a; ids = [x for x in a if not x.startswith('--')] or L; bad = {}
def one(c):
    for t in ('glb.py', 'look.py'):
        r = subprocess.run([sys.executable, '-X', 'utf8', f'{H}/{t}', c], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode: bad[c] = f'{t}: ' + ((r.stderr or r.stdout).strip().split('\n') or ['?'])[-1]; print(c, 'FAILED', bad[c], flush=True); return
    print(c, 'ok', flush=True)
if not only:
    with ThreadPoolExecutor(n) as e: list(e.map(one, ids))
out = []
for c in L:
    f, g = f'{H}/out/{c}/info.json', 'with config' if os.path.exists(f'{H}/{c}.json') else 'no config'
    if c in bad or not os.path.exists(f): out.append(f'{c} ({g}): FAILED {bad.get(c, "never run")}'); continue
    j = json.load(open(f, encoding='utf-8')); out.append(f'{c} ({g}): ' + (' | '.join(j['warnings']) or 'no warnings'))
open(S + '/summary.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print(len(out), 'lines in', S + '/summary.txt;', len(bad), 'failed')
