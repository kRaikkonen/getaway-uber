# Wraps every Chinese text of the page's source in T(...) (src/core/lang.ts) and lists the keys. python wrap.py [--write] files...
import re,sys,json
ZH=re.compile(r'[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]'); HAN=re.compile(r'[\u4e00-\u9fff]')
class P:
    def __init__(s,t): s.t=t; s.i=0; s.keys=[]; s.odd=[]
    def code(s,end=None):            # code up to an unmatched `end`
        o=[]; t=s.t; depth=0; last=''
        while s.i<len(t):
            c=t[s.i]
            if end and c==end and depth==0: return ''.join(o)
            if t.startswith('//',s.i): j=t.find('\n',s.i); j=len(t) if j<0 else j; o.append(t[s.i:j]); s.i=j; continue
            if t.startswith('/*',s.i): j=t.index('*/',s.i)+2; o.append(t[s.i:j]); s.i=j; continue
            if c in '\'"':
                j=s.i+1
                while t[j]!=c: j+=2 if t[j]=='\\' else 1
                lit=t[s.i:j+1]; s.i=j+1
                if HAN.search(lit):
                    before=''.join(o)[-3:]; after=t[s.i:s.i+2]
                    if before.endswith('T('): o.append(lit)
                    elif re.match(r'\s*:',after) and re.search(r'[{,]\s*$',before): s.odd.append('KEY '+lit); o.append(lit)
                    elif '<' in lit: o.append(s.html([('s',lit[1:-1])],lit)); 
                    else: s.keys.append(lit[1:-1]); o.append('T('+lit+')')
                else: o.append(lit)
                last='x'; continue
            if c=='`': o.append(s.tpl(''.join(o)[-2:])); last='x'; continue
            if c=='/' and (last in '(,=:[!&|?{};\n' or last=='') :
                j=s.i+1; cls=False
                while t[j]!='/' or cls:
                    if t[j]=='\\': j+=1
                    elif t[j]=='[': cls=True
                    elif t[j]==']': cls=False
                    j+=1
                o.append(t[s.i:j+1]); s.i=j+1; last='x'; continue
            if c in '{': depth+=1
            if c in '}': depth-=1
            if not c.isspace(): last=c
            o.append(c); s.i+=1
        return ''.join(o)
    def tpl(s,before):
        t=s.t; s.i+=1; parts=[]; b=[]
        while t[s.i]!='`':
            if t[s.i]=='\\': b.append(t[s.i:s.i+2]); s.i+=2; continue
            if t.startswith('${',s.i):
                if b: parts.append(('s',''.join(b))); b=[]
                s.i+=2; parts.append(('e',s.code('}'))); s.i+=1; continue
            b.append(t[s.i]); s.i+=1
        s.i+=1
        if b: parts.append(('s',''.join(b)))
        raw=lambda ps:''.join(v if k=='s' else '${'+v+'}' for k,v in ps)
        if before.endswith('T') or not any(k=='s' and HAN.search(v) for k,v in parts): return '`'+raw(parts)+'`'
        return s.html(parts,None)
    def html(s,parts,lit):
        """split at tags; each text between them with Chinese in it becomes one message"""
        toks=[]; tag=False
        for k,v in parts:
            if k=='e': toks.append(('t' if tag else 'x',k,v)); continue
            for piece in re.split(r'(<[a-zA-Z/!]|>|&nbsp;)' if not tag else r'(>|<[a-zA-Z/!]|&nbsp;)',v):
                if piece=='' : continue
                if re.match(r'<[a-zA-Z/!]',piece): tag=True; toks.append(('t','s',piece))
                elif piece=='>' and tag: toks.append(('t','s',piece)); tag=False
                elif piece=='&nbsp;': toks.append(('t','s',piece))
                else: toks.append(('t' if tag else 'x','s',piece))
        out=[]; i=0; whole=all(z=='x' for z,_,_ in toks)
        while i<len(toks):
            z=toks[i][0]; j=i
            while j<len(toks) and toks[j][0]==z: j+=1
            run=toks[i:j]; i=j
            if z=='t':
                for _,k,v in run:
                    if k=='s' and HAN.search(v):
                        def f(m): s.keys.append(m.group(0)); return '${T(\''+m.group(0)+'\')}'
                        v=re.sub(r'[^"\'=<>]*[\u4e00-\u9fff][^"\'=<>]*',f,v)
                    out.append(v if k=='s' else '${'+v+'}')
                continue
            txt=''.join(v if k=='s' else '${'+v+'}' for _,k,v in run)
            if not any(k=='s' and HAN.search(v) for _,k,v in run): out.append(txt); continue
            n=0; key=''
            for _,k,v in run:
                if k=='s': key+=v
                else: key+='{%d}'%n; n+=1
            s.keys.append(key)
            if whole and n: return 'T`'+txt+'`'
            m=re.match(r'^(\s*)(.*?)(\s*)$',txt,re.S)
            s.keys[-1]=key.strip(); out.append(m[1]+('${T`'+m[2]+'`}' if n else "${T('"+m[2].replace("'","\\'")+"')}")+m[3])
        r='`'+''.join(out)+'`'
        return r
if __name__=='__main__':
    w='--write' in sys.argv; allk={}
    for f in [a for a in sys.argv[1:] if a!='--write']:
        s=open(f,encoding='utf8',newline='').read(); p=P(s); r=p.code()
        for k in p.keys: allk.setdefault(k,f.split('/')[-1])
        for k in p.odd: print(f,k)
        if w and r!=s: open(f,'w',encoding='utf8',newline='').write(r)
    print(len(allk)); json.dump(allk,open('shots/tmp/keys.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    last=''
    for k,f in allk.items():
        if f!=last: print('==',f); last=f
        print(k)
