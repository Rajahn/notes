exec(open('ex.py').read().split('names=')[0])
names='abp'
lam=1.2
def J(T): return coll(T)+lam*len(T)
U=J(()); inc=()
print('init',U)
# DFS stack of (I,E) with order a,b,p ; include first
open_nodes=[((),())]
log=[]
def lb(I,E):
    rest=tuple(sorted(set(range(3))-set(E)))
    return coll(rest)+lam*len(I)
evaluated=0
while open_nodes:
    I,E=open_nodes.pop()
    L=lb(I,E)
    glob=min([lb(*n) for n in open_nodes]+[L])
    dec=set(I)|set(E)
    lab='I='+''.join(names[i] for i in I)+' E='+''.join(names[i] for i in E)
    if L>=U-1e-12:
        print(lab,'LB',round(L,2),'>= U',U,'prune'); continue
    if len(dec)==3:
        evaluated+=1
        v=J(I); 
        if v<U: U=v; inc=I
        print(lab,'leaf',round(v,2),'U',round(U,2)); continue
    j=len(dec)
    print(lab,'LB',round(L,2),'branch on',names[j],'U',round(U,2),'globalL',round(min(glob,U),2))
    open_nodes.append((I,E+(j,)))
    open_nodes.append((I+(j,),E))
print('opt',inc,U,'evaluated',evaluated)
for r in range(4):
    import itertools
    for T in itertools.combinations(range(3),r): print(''.join(names[t] for t in T),round(J(T),2))
