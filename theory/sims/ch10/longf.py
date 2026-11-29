import re,sys
s=open(sys.argv[1]).read()
for m in re.finditer(r'\$\$(.*?)\$\$',s,re.S):
    for line in m.group(1).strip().split('\n'):
        if len(line)>75: print(len(line),line)
