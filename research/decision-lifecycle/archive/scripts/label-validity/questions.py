# How many tickets does one question settle? Same readings, opposite labels, from the published frequency table (older system)
import re,subprocess
t=subprocess.run(['git','-C',__import__('os').environ['ENGINE_REPO'],'show','190fbbb:tasks/lemma-iteration/BOTTLENECK_REVIEW.md'],capture_output=True,text=True).stdout
for role,name in (('dev','P.L2'),('dev','Ao.L2'),('dev','Bo.L2'),('review','P.L2')):
    row=next(l for l in t.splitlines() if l.startswith(f'|{role}|{name}|')).strip('|').split('|')
    sig=[]
    for part in row[2].split():
        a,b,n=map(int,part.split('/')); sig+=[(a,b)]*n
    M=sum(a for a,_ in sig); X=sum(b for _,b in sig); mix=sorted((s for s in sig if s[0] and s[1]),key=lambda s:-min(s))
    print(f'{role} {name}: {len(sig)} reading patterns, {M} liable + {X} other; mixed {len(mix)} patterns = {sum(map(sum,mix))} tickets with {sum(a for a,_ in mix)} liable')
    big=sorted(mix,key=lambda s:-sum(s))
    for k in (3,5,10,15,20,len(big)):
        if k<=len(big): print(f'   top {k:2d} by size: {sum(map(sum,big[:k])):3d} tickets ({sum(map(sum,big[:k]))/(M+X):.0%}), {sum(a for a,_ in big[:k]):2d} liable ({sum(a for a,_ in big[:k])/M:.0%})')
    print('   largest:',big[:10])
