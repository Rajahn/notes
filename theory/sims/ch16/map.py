import numpy as np
def emmap(L, g, a=1.0, ap=0.0, iters=1000, tol=1e-6):
    n,m=L.shape; hist=[]
    for t in range(iters):
        pi=(g.sum(0)+ap)/(n+2*ap)
        th=np.zeros((m,2,2))
        for j in range(m):
            for k in range(2):
                for l in range(2):
                    th[j,k,l]=((g[:,k]*(L[:,j]==l)).sum()+a)/(g[:,k].sum()+2*a)
        lik=np.tile(pi,(n,1))
        for j in range(m): lik*=th[j][:,L[:,j]].T
        ll=np.log(lik.sum(1)).sum()
        gn=lik/lik.sum(1,keepdims=True)
        hist.append((pi,th,ll,gn))
        if np.abs(gn-g).max()<tol: g=gn;break
        g=gn
    return hist
def vote_init(L):
    f=L.mean(1); return np.stack([1-f,f],1)
designs={
'd1':[(1,1,1),(1,1,1),(1,0,1),(1,0,1),(0,0,1),(0,0,1),(0,1,1),(0,0,0),(0,0,0),(0,1,0)],
'd2':[(1,1,1),(1,1,1),(1,1,1),(1,0,1),(0,1,1),(0,0,1),(0,0,1),(0,1,0),(0,0,0),(0,0,0)],
'd4':[(1,1,1),(1,1,1),(1,1,0),(1,0,1),(0,1,1),(0,0,1),(0,0,1),(0,1,0),(0,0,0),(0,0,0)],
'd5':[(1,1,1),(1,1,1),(1,1,1),(1,0,1),(0,1,1),(0,1,1),(0,0,1),(0,0,1),(0,0,1),(0,1,0),(0,0,0),(0,0,0)],
}
if __name__=='__main__':
  for k,d in designs.items():
    L=np.array(d)
    h=emmap(L,vote_init(L))
    pi,th,ll,g=h[-1]
    print(k,len(h),'pi1',round(pi[1],3),'ll',round(ll,4))
    for j in range(3): print('  sens',round(th[j,1,1],3),'spec',round(th[j,0,0],3))
    print('  post',np.round(g[:,1],3))
