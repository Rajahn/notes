import re,sys
for i,l in enumerate(open(sys.argv[1]),1):
    if l.startswith('|'):
        for m in re.findall(r'\$([^$]+)\$',l):
            if '|' in m: print('PIPE',i,m)
s=open(sys.argv[1]).read()
for m in re.finditer(r'\$\$\n(.*?)\n\$\$',s,re.S):
    t=m.group(1)
    for line in t.split('\n'):
        if len(line)>95: print('LONG',len(line),line[:80])
    if 'aligned' not in t and len(t)>95: print('LONGDISP',len(t),t[:80])
# details blocks
for m in re.finditer(r'<summary>.*?</summary>\n(.)',s): 
    if m.group(1)!='\n': print('details missing blank',m.group(0)[:40])
for m in re.finditer(r'(.)\n</details>',s):
    if m.group(1)!='\n': print('details end missing blank')
