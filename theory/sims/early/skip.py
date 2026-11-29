import re,glob
A=open('appendix-b-reading-routes.md',encoding='utf-8').read()
tbl=A[A.find('| 章 | 先修章节'):A.find('**怎么读这张表**')]
for row in tbl.split('\n')[2:]:
    c=[x.strip() for x in row.split('|')]
    if len(c)<5: continue
    ch=int(c[1]); skip=c[4]
    f=glob.glob(f'{ch:02d}-*.md')[0]; t=open(f,encoding='utf-8').read()
    toks=re.findall(r'(?<![\d.])(\d+\.\d+(?:\.\d+)?)(?:–(\d+\.\d+))?',skip)
    secs=[]
    for a,b in toks:
        if b:
            pre=a.rsplit('.',1)[0]; secs+= [f'{pre}.{i}' for i in range(int(a.rsplit('.',1)[1]),int(b.rsplit('.',1)[1])+1)]
        else: secs.append(a)
    for s in secs:
        if not s.startswith(f'{ch}.'): continue
        # labels defined in s
        m=re.search(r'^#{2,3} '+re.escape(s)+r'(?![\d.]).*$',t,re.M)
        if not m: continue
        start=m.start(); lvl=len(m.group(0).split()[0])
        nxt=re.search(r'^#{2,%d} (?!%s)'%(lvl,re.escape(s)),t[m.end():],re.M)
        end=m.end()+(nxt.start() if nxt else len(t))
        labels=re.findall(r'^\*\*((?:定义|命题|定理|引理|推论) \d+\.\d+)',t[start:end],re.M)
        stop=re.search(r"^## \d+\.\d+ (这一章在全书中的位置|本章小结)",t,re.M); rest=t[end:(stop.start() if stop else len(t))]
        hits=[]
        for L in labels:
            n=len(re.findall(re.escape(L)+r'(?![\d.])',rest))
            if n: hits.append(f'{L}x{n}')
        n2=len(re.findall(r'(?<![\d.])'+re.escape(s)+r'(?:\.\d+)? ?节',rest))
        if n2: hits.append(f'"{s}节"x{n2}')
        if hits: print(ch,s,hits)
