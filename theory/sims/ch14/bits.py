y = ['S','S','B','B','B','S','O','O']
F = {'a':[1,1,1,1,1,1,0,0],'b':[1,1,1,0,0,0,1,0],'p':[0,0,0,0,0,1,0,0],'r':[1,0,1,0,0,0,1,0],'s':[0,1,1,0,0,0,0,1],'g':[1,None,1,0,None,0,1,None]}
S=[1,2,6];B=[3,4,5];O=[7,8]
order=[(i,j) for i in S for j in B]+[(i,j) for i in S for j in O]+[(i,j) for i in B for j in O]
print(order)
def bits(t):
    v=F[t]; out=''
    for k,(i,j) in enumerate(order):
        vi,vj=v[i-1],v[j-1]
        out+= '1' if (vi is not None and vj is not None and vi!=vj) else '0'
        if k in (8,14): out+=' '
    return out
for t in F:
    print(t, ''.join(str(x) if x is not None else '?' for x in F[t]), bits(t), bits(t).count('1'))
# masks
for t in F:
    print(t,''.join('1' if x==1 else '0' for x in F[t]), ''.join('0' if x is None else '1' for x in F[t]))
# greedy with covered bitset display
cov=['0']*21
def tobits(t):
    return [c for c in bits(t) if c!=' ']
covered=[0]*21
for t in ['a','b','p','r','s']:
    bt=tobits(t)
    newb=[int(bt[k]=='1' and not covered[k]) for k in range(21)]
    covered=[covered[k] or int(bt[k]=='1') for k in range(21)]
    s=''.join(map(str,covered)); print(t,'new',sum(newb),'covered',s[:9],s[9:15],s[15:],sum(covered))
