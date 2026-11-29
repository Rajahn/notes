import re,glob,collections
def fileof(num):
    p=num.split('.')
    if p[0]=='0': return glob.glob(f'00-{p[1]}-*.md')[0]
    return glob.glob(f'{int(p[0]):02d}-*.md')[0]
cache={}
def secof(kind,num):
    f=fileof(num)
    if f not in cache: cache[f]=open(f,encoding='utf-8').read().split('\n')
    L=cache[f]
    pat=re.compile(r'^\*\*'+kind+' '+re.escape(num)+r'(?![\d.])')
    for i,l in enumerate(L):
        if pat.match(l):
            for j in range(i,-1,-1):
                m=re.match(r'^## (\d+\.\d+(?:\.\d+)?)',L[j])
                if m: return m.group(1)
    return None
used=collections.defaultdict(lambda: collections.defaultdict(set))
for f in sorted(glob.glob('[0-4][0-9]-*.md')):
    t=open(f,encoding='utf-8').read()
    pm=re.search(r'### 需要的预备知识\n(.*?)\n(?:---|## )',t,re.S)
    if not pm: continue
    pre=pm.group(1)
    user=f[:2] if not f.startswith('00') else '0.'+f[3]
    for k,n in re.findall(r'(定义|命题|定理|引理|推论) ?(\d+(?:\.\d+)+)',pre):
        s=secof(k,n)
        if s: 
            ch=s.split('.')[0] if not s.startswith('0.') else '0.'+s.split('.')[1]
            used[ch][s].add(user)
    for a in re.findall(r'(?<![\d.])(\d+\.\d+(?:\.\d+)?)(?:–\d+\.\d+(?:\.\d+)?)? ?节',pre):
        if a.count('.')==1 and a.startswith('0.'): continue
        p=a.split('.')
        s='.'.join(p[:3]) if a.startswith('0.') else '.'.join(p[:2])
        ch=s.split('.')[0] if not s.startswith('0.') else '0.'+p[1]
        used[ch][s].add(user)
def key(x):
    return [int(v) for v in x.split('.')]
for ch in sorted(used,key=key):
    print(ch,':',' '.join(f"{s}<{','.join(sorted(u))}>" for s,u in sorted(used[ch].items(),key=lambda kv:key(kv[0]))))
