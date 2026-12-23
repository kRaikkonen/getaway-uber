#   python build.py ids...    (or the word: all)    models landmarks, writes public/city/landmarks/<id>.bin.gz, index.json, outlines.json
import sys, os, json, glob, importlib, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/defs']
import kit
ALL = []
for f in sorted(glob.glob(D + '/defs/*.py')):
    try: ALL += importlib.import_module(os.path.basename(f)[:-3]).LANDMARKS
    except Exception as e: print('SKIPPED', os.path.basename(f), type(e).__name__, e)   # a colleague's half-saved file must not stop the others
if __name__ == '__main__':
    want = sys.argv[1:]; ids = {L['id'] for L in ALL}
    if not want: sys.exit(f'build.py: no ids given, nothing built. Name the landmarks, or say "all" to build all {len(ids)} of them, everybody\'s.')
    if want == ['all']: want = sorted(ids)
    if (no := [i for i in want if i not in ids]): print('no such landmark:', *no)
    if len(no) == len(want): sys.exit('build.py: nothing built.')
    for L in ALL:
        if L['id'] in want: t = time.time(); kit.export(L['id'], L['name'], L['at'], L['ground'], L['fn'], L.get('flood', (0, 0, 0)), L.get('refs'))
    have = [L for L in ALL if os.path.exists(kit.OUT + L['id'] + '.bin.gz')]
    json.dump([L['id'] for L in have], open(kit.OUT + 'index.json', 'w')); json.dump([[round(v, 1) for p in o for v in p] for L in have for o in ([L['outline']] if isinstance(L['outline'][0][0], (int, float)) else L['outline'])], open(kit.OUT + 'outlines.json', 'w'))
    import evidence; O = {b['id']: b['p'] for b in evidence.osm()}           # houses of the city that stand where a landmark stands, beyond those docs/landmarks.json names
    json.dump([dict(id=L['id'], osm=[f'way/{i}' for i in L.get('skip', [])], areas=[[[round(v, 1) for v in p] for p in O[i]] for i in L.get('skip', []) if i in O] + L.get('clear', [])) for L in have if L.get('skip') or L.get('clear')], open(kit.OUT + 'skip.json', 'w'))
    print(len(have), 'landmarks', round(sum(os.path.getsize(kit.OUT + L['id'] + '.bin.gz') for L in have) / 1e6, 2), 'MB')
