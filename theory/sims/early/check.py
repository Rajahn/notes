import re,glob,sys
A=open('appendix-b-reading-routes.md',encoding='utf-8').read()
def fileof(num):
    p=num.split('.')
    if p[0]=='0': 
        g=glob.glob(f'00-{p[1]}-*.md')
    else: g=glob.glob(f'{int(p[0]):02d}-*.md')
    return g[0] if g else None
texts={}
def T(f):
    if f not in texts: texts[f]=open(f,encoding='utf-8').read()
    return texts[f]
bad=[]
# remove B.x refs
A2=re.sub(r'B\.\d+(\.\d+)?','',A)
# exercises: after ★ markers, sequences of numbers until a non-number word
stars={}
for f in glob.glob('[0-4][0-9]-*.md'):
    for m in re.finditer(r'^\*\*练习 ([0-9.]+)\*\* *(★+)',T(f),re.M): stars[m.group(1)]=len(m.group(2))
exref=set()
for m in re.finditer(r'(★+)\s*((?:\d+\.\d+(?:\.\d+)?(?:–\d+\.\d+(?:\.\d+)?)?[、，]?\s*)+)',A2):
    k=len(m.group(1))
    for tok in re.findall(r'\d+\.\d+(?:\.\d+)?(?:–\d+\.\d+(?:\.\d+)?)?',m.group(2)):
        ends=tok.split('–')
        if len(ends)==2:
            a,b=ends; pre=a.rsplit('.',1)[0]; lo=int(a.rsplit('.',1)[1]); hi=int(b.rsplit('.',1)[1])
            items=[f'{pre}.{i}' for i in range(lo,hi+1)]
        else: items=ends
        for e in items:
            exref.add((m.start(),tok))
            if e not in stars: bad.append(('EX missing',e))
            elif stars[e]!=k: bad.append(('EX stars',e,stars[e],'claimed',k))
# table column of key ★★ in B.2.2 (no star marker inline) -> check separately
sec22=A2[A2.find('| 卷 | 关键'):A2.find('**合计**（粗估）：约 410')]
for e in re.findall(r'(?<![\d.])(\d+\.\d+(?:\.\d+)?)(?![\d.])',sec22):
    if e not in stars: bad.append(('EX22 missing',e))
    elif stars[e]!=2: bad.append(('EX22 stars',e,stars[e]))
sec23=A2[A2.find('| 章 | 精读重点'):A2.find('**合计**（粗估）：系统路线之外')]
for row in sec23.split('\n')[2:]:
    cells=row.split('|')
    if len(cells)>4:
        for tok in re.findall(r'\d+\.\d+(?:–\d+\.\d+)?',cells[3]):
            ends=tok.split('–'); 
            if len(ends)==2:
                pre=ends[0].rsplit('.',1)[0]; items=[f'{pre}.{i}' for i in range(int(ends[0].rsplit('.',1)[1]),int(ends[1].rsplit('.',1)[1])+1)]
            else: items=ends
            for e in items:
                if stars.get(e)!=3: bad.append(('EX3',e,stars.get(e)))
# results
for k,n in set(re.findall(r'(定义|命题|定理|引理|推论) ?(\d+\.\d+(?:\.\d+)?)',A2)):
    f=fileof(n)
    if not f or not re.search(r'\*\*'+k+' '+re.escape(n)+r'(?![\d.])',T(f)): bad.append(('RES',k,n))
# sections: strip exercise segments and result refs and the B.2.2/B.2.3 exercise cells
A3=re.sub(r'(★+)\s*((?:\d+\.\d+(?:\.\d+)?(?:–\d+\.\d+(?:\.\d+)?)?[、，]?\s*)+)','',A2)
A3=re.sub(r'(定义|命题|定理|引理|推论|练习) ?\d+\.\d+(?:\.\d+)?','',A3)
A3=A3.replace(sec22,'')
A3=re.sub(r'\| (2[0-9]|3[0-9]) 小时 \|','|',A3)
A3=re.sub(r'(13\.9|13\.10|28\.9|28\.10|30\.9|30\.10|44\.9|44\.10|47\.8–47\.10|48\.8–48\.10)(、(13\.10|28\.10|30\.10|44\.10))? \|','|',A3) if False else A3
secs=set()
for tok in re.findall(r'(?<![\d.\w])(\d+\.\d+(?:\.\d+)?(?:–\d+\.\d+(?:\.\d+)?)?)(?![\d.])',A3):
    for e in tok.split('–'):
        secs.add(e)
for e in sorted(secs,key=lambda s:[int(x) for x in s.split('.')]):
    f=fileof(e)
    if not f: bad.append(('NOFILE',e)); continue
    t=T(f)
    p=e.split('.')
    if p[0]=='0' and len(p)==2: continue
    if not re.search(r'^#{2,4} '+re.escape(e)+r'(?![\d.])',t,re.M): bad.append(('SEC',e))
print('sections checked',len(secs)); print('\n'.join(map(str,bad)) or 'ALL OK')
