import math
H=254046; d=0.05; n=2400; m=3
base=math.sqrt((math.log(H)+math.log(2*m/d))/(2*n))
print('ln|H|',math.log(H),'ln(2m/d)',math.log(2*m/d),'base',base)
for C,name in [(3,'E'),(1,'A'),(6,'R')]:
    g=C*base; print(name,'gamma',g,'2gamma',2*g,'in /24 units',2*g*24)
# transcript
k=200
for V in [2401,2]:
    b=k*math.log2(V)
    print('V',V,'bits',b,'margin',math.sqrt((b*math.log(2)+math.log(2*k/d))/(2*n)))
print('nonadaptive k=200',math.sqrt(math.log(2*k/d)/(2*n)))
# NSGA ranks & crowding
P={'甲':(6,0),'乙':(5,4),'丙':(3,8),'丁':(2,12),'戊':(9,4),'己':(5,7),'庚':(10,0),'辛':(2,15)}
def dom(u,v): return all(x<=y for x,y in zip(u,v)) and u!=v
rem=dict(P); rank=1
while rem:
    F={k:v for k,v in rem.items() if not any(dom(w,v) for w in rem.values())}
    print('rank',rank,F); 
    # crowding
    ks=list(F); cd={k:0.0 for k in ks}
    for j in range(2):
        s=sorted(ks,key=lambda k:F[k][j]); lo,hi=F[s[0]][j],F[s[-1]][j]
        cd[s[0]]=cd[s[-1]]=float('inf')
        for i in range(1,len(s)-1):
            if hi>lo: cd[s[i]]+=(F[s[i+1]][j]-F[s[i-1]][j])/(hi-lo)
    print('  crowd',{k:round(v,3) for k,v in cd.items()})
    for k in F: del rem[k]
    rank+=1
