import re,glob,os,sys,statistics as st
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from n3_slope_profile import wc
ROOT='notes/theory/src'
for n in range(29,49):
    f=glob.glob(f'{ROOT}/{n:02d}-*.md')[0]
    L=open(f).read().split('\n')
    stars={}
    for l in L:
        m=re.match(r'^\*\*练习\s*([0-9.]+)\*\*\s*(★+)',l)
        if m: stars[m.group(1)]=len(m.group(2))
    ans={}
    i=0
    while i<len(L):
        m=re.match(r'^<summary>\s*练习\s*([0-9.]+)',L[i])
        if m:
            j=i+1;b=[]
            while j<len(L) and not L[j].startswith('</details>'): b.append(L[j]);j+=1
            ans[m.group(1)]=wc('\n'.join(b)); i=j
        i+=1
    lens=[ans.get(k,0) for k in stars]
    s3=[ans.get(k,0) for k,v in stars.items() if v==3]
    print(os.path.basename(f), 'n=',len(stars),'★',sum(1 for v in stars.values() if v==1),'★★',sum(1 for v in stars.values() if v==2),'★★★',len(s3),
          'ans_len median',st.median(lens),'min',min(lens),'max',max(lens),'≥120:',sum(x>=120 for x in lens),'≥60:',sum(x>=60 for x in lens),'★★★len',s3)
