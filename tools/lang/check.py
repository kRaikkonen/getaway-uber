# Texts without English, and Chinese left outside T(...): python -X utf8 tools/lang/check.py
import re, json
en = open('src/core/en.ts', encoding='utf8').read()
K = set(re.findall(r"'((?:[^'\\]|\\.)*)': '", en))
allk = {m for f in open('tools/lang/files.txt').read().split() for m in re.findall(r"\b(?:T|say)\('((?:[^'\\]|\\.)*)'\)", open(f, encoding='utf8').read())}   # the T`...` ones report themselves in the console
print('missing', [k for k in allk if k not in K and k.strip() not in K])
c = json.load(open('public/city/city.json', encoding='utf8'))
print('places', [n for n in {p.get('name', '') for p in c['pois']} if re.search('[一-鿿]', n) and n not in K])
for f in open('tools/lang/files.txt').read().split():
    for i, l in enumerate(open(f, encoding='utf8'), 1):
        l = re.sub(r'(^|\s)//.*$', '', l); l = re.sub(r'/\*.*?\*/', '', l)
        l = re.sub(r"(?:T|say)\('(?:[^'\\]|\\.)*'\)|(?:T|say)`[^`]*`", '', l)
        if re.search('[一-鿿]', l): print(f, i, re.findall('.{0,30}[一-鿿]+.{0,20}', l)[:3])
