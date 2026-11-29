import re,glob,collections
files=sorted(glob.glob('[0-4][0-9]-*.md'))
res=re.compile(r'(?:定义|命题|定理|引理|推论)\s*(\d+)\.(\d+)')
sec=re.compile(r'(?<![\d.])(\d+)\.(\d+)(?:\.\d+)?\s*(?:–\s*\d+\.\d+(?:\.\d+)?\s*)?节')
chap=re.compile(r'第\s*(\d+)\s*(?:、\s*\d+\s*)*章')
def chs(text):
    out=collections.Counter()
    for m in res.finditer(text):
        c=int(m.group(1))
        out[c]+=1
    for m in sec.finditer(text):
        out[int(m.group(1))]+=1
    return out
def chs_all(text):
    s=set(chs(text))
    for m in re.finditer(r'第\s*([\d、\s–-]+)\s*章',text):
        for n in re.findall(r'\d+',m.group(1)): s.add(int(n))
    return s
for f in files:
    if f.startswith('00-'): 
        me=0
    else: me=int(f[:2])
    t=open(f,encoding='utf-8').read()
    pm=re.search(r'### 需要的预备知识\n(.*?)\n(?:---|## )',t,re.S)
    pre=pm.group(1) if pm else ''
    # body = from first '## N.' after guide until '## 练习'
    b0=t.find('\n## ',t.find('### 需要的预备知识')+1) if pm else 0
    b1=t.find('\n## 练习')
    body=t[b0:b1]
    prech=chs_all(pre)
    bc=chs(body)
    if me==0: continue
    miss={c:n for c,n in bc.items() if 0<c<me and c not in prech}
    print(f[:2], 'pre:',sorted(c for c in prech if c>0), '| body-cited earlier not in pre:', dict(sorted(miss.items())))
