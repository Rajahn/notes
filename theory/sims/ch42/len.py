import re,sys
s=open(sys.argv[1]).read()
for m in re.findall(r'\$\$(.*?)\$\$',s,re.S):
    for l in m.strip().split('\n'):
        if len(l)>88: print(len(l),l)
