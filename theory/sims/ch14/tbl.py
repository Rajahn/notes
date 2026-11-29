import re,sys
lines=open(sys.argv[1]).read().split('\n')
for n,l in enumerate(lines,1):
    if l.startswith('|'):
        for m in re.findall(r'\$([^$]*)\$',l):
            if '|' in m: print('PIPE',n,m)
for n,l in enumerate(lines,1):
    if '<summary>' in l and lines[n]!='': print('SUMMARY no blank',n)
    if l.strip()=='</details>' and lines[n-2]!='': print('details no blank',n)
