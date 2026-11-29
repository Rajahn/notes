import re,sys
s=open(sys.argv[1]).read()
for m in re.finditer(r'\$([^$\n]+?)\$',s):
    if '|' in m.group(1): print('PIPE',m.group(1))
# details formatting
for m in re.finditer(r'<summary>.*?</summary>\n(.)',s):
    if m.group(1)!='\n': print('details no blank')
for m in re.finditer(r'(.)\n</details>',s):
    if m.group(1)!='\n': print('details end no blank')
# long display lines
for d in re.findall(r'\$\$\n(.*?)\n\$\$',s,re.S):
    for line in d.split('\n'):
        if len(line)>90 and 'aligned' not in d: print('LONG',len(line),line[:60])
