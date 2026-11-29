import re,glob,os
os.chdir('/home/user/notes/theory/src')
files=sorted(glob.glob('[0-9]*.md'))
defined={}  # (kind,num) -> file
pat_def=re.compile(r'\*\*(定义|命题|定理|引理|推论)\s*([0-9]+(?:\.[0-9]+)+)')
for f in files:
    for k,n in pat_def.findall(open(f,encoding='utf-8').read()):
        defined.setdefault((k if k=='定义' else 'R',n),[]).append(f)
# duplicates
for key,fs in defined.items():
    if len(fs)>1 or False: pass
dups={k:v for k,v in defined.items() if len(v)>1}
print('dups', dups)
pat_ref=re.compile(r'(定义|命题|定理|引理|推论)\s*([0-9]+(?:\.[0-9]+)+)')
bad=[]
for f in files:
    txt=open(f,encoding='utf-8').read()
    for k,n in set(pat_ref.findall(txt)):
        key=(k if k=='定义' else 'R',n)
        if key not in defined: bad.append((f,k,n))
for b in sorted(bad): print('MISSING',b)
# kind mismatch: referenced as 定理 but defined as 命题
kinds={}
for f in files:
    for k,n in pat_def.findall(open(f,encoding='utf-8').read()): kinds[n if k!='定义' else 'D'+n]=k
mm=[]
for f in files:
    for k,n in set(pat_ref.findall(open(f,encoding='utf-8').read())):
        if k!='定义' and n in kinds and kinds[n]!=k: mm.append((f,k,n,kinds[n]))
for x in sorted(mm): print('KIND',x)
