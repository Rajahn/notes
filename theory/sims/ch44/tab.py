import re,sys
for i,l in enumerate(open(sys.argv[1],encoding='utf-8'),1):
    if l.startswith('|'):
        for m in re.findall(r'\$([^$]+)\$',l):
            if '|' in m: print(i,m)
