from fractions import Fraction as F
# Simpson: b (rot) stratum, T (human review), Y (repeat complaint)
cells = {(1,1):(400,80),(1,0):(100,30),(0,1):(100,5),(0,0):(400,40)}  # (b,T): (n, complaints)
for k,(n,c) in cells.items(): print('b,T',k,'rate',c/n)
for t in (1,0):
    n=sum(cells[(b,t)][0] for b in (0,1)); c=sum(cells[(b,t)][1] for b in (0,1))
    print('T',t,'n',n,'c',c,'rate',c/n)
N=1000
Pb={1:F(500,N),0:F(500,N)}
q={k:F(c,n) for k,(n,c) in cells.items()}
for t in (1,0):
    print('do T=',t, float(sum(Pb[b]*q[(b,t)] for b in (0,1))))
# P(T=1|b)
for b in (0,1): print('P(T=1|b=%d)'%b, cells[(b,1)][0]/(cells[(b,1)][0]+cells[(b,0)][0]))
# story 2: M mediator, same numbers: P(M=1|T=1)=0.8 P(M=1|T=0)=0.2
PM={1:F(4,5),0:F(1,5)}
qY={(1,1):F(1,5),(0,1):F(1,20),(1,0):F(3,10),(0,0):F(1,10)} # (m,t)
for t in (1,0):
    print('story2 P(Y|do T=%d)'%t, float(sum((PM[t] if m else 1-PM[t])*qY[(m,t)] for m in (0,1))))
    print('story2 wrong adjust', float(sum(F(1,2)*qY[(m,t)] for m in (0,1))))
# unfaithful: change q(m=1,t=0) to 0.45
qU=dict(qY); qU[(1,0)]=F(9,20)
for t in (1,0):
    print('unfaith P(Y|T=%d)'%t, float(sum((PM[t] if m else 1-PM[t])*qU[(m,t)] for m in (0,1))))
# check dependence given M in unfaithful: P(Y|T,M) differ, yes. P(T|M)
for m in (0,1):
  for t in (0,1):
    print('unf P(Y=1|T=%d,M=%d)='%(t,m), float(qU[(m,t)]))
# P(T=1)=0.5 ; joint T,Y
