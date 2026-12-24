import sys,statistics as s
from collections import defaultdict
NAME={0:'one loose reader',1:'one reader, mixed scales',2:'two loose readers, must agree',3:'two mixed readers, disputes dropped',4:'two mixed readers, disputes undecided',5:'settled by the written standard',9:'parent, no new rules'}
for f in sys.argv[1:]:
    d=defaultdict(list)
    for l in open(f):
        x=l.split(); d[int(x[2])].append([float(v) for v in x[3:]])
    print(f,'seeds',len(d[9]))
    for j in (0,1,2,3,4,5,9):
        r=d[j]; c=list(zip(*r)); below=sum(v<.9 for v in c[2])/len(r)
        print(f'  {NAME[j]:38s} labelled liable {s.mean(c[5]):.1%} | reported P/R {s.mean(c[0]):.1%}/{s.mean(c[1]):.1%} | by the written standard P/R {s.mean(c[2]):.1%}/{s.mean(c[3]):.1%}, below 90% in {below:.0%} of runs | rules {s.mean(c[4]):.1f}')
