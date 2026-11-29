import math
y = ['S','S','B','B','B','S','O','O']
F = {'a':[1,1,1,1,1,1,0,0],'b':[1,1,1,0,0,0,1,0],'p':[0,0,0,0,0,1,0,0],'r':[1,0,1,0,0,0,1,0],'s':[0,1,1,0,0,0,0,1],'g':[1,None,1,0,None,0,1,None]}
pairs=[(i,j) for i in range(8) for j in range(i+1,8) if y[i]!=y[j]]
def P(t): v=F[t]; return {(i,j) for (i,j) in pairs if v[i] is not None and v[j] is not None and v[i]!=v[j]}
for pr in pairs:
    print((pr[0]+1,pr[1]+1), y[pr[0]],y[pr[1]], [t for t in F if pr in P(t)])
u=set()
for t in 'bspr': u|=P(t)
print('missing w/o a', [(i+1,j+1) for i,j in set(pairs)-u])
print(math.sqrt((60*math.log(2)+math.log(2*61/0.05))/2000))
