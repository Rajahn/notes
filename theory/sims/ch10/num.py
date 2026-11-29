from math import log2
h={1:6,2:20,3:30,4:10,5:40,6:44,7:55,8:70}
y={1:'S',2:'S',3:'B',4:'B',5:'B',6:'S',7:'O',8:'O'}
def H(lst):
    n=len(lst); 
    return -sum(lst.count(k)/n*log2(lst.count(k)/n) for k in set(lst))
order=sorted(h,key=h.get); ys=[y[i] for i in order]; vs=[h[i] for i in order]
print(list(zip(vs,ys)))
H0=H(ys)
for k in range(1,8):
    thr=(vs[k-1]+vs[k])/2
    L=ys[:k]; R=ys[k:]
    ig=H0-(len(L)*H(L)+len(R)*H(R))/8
    print(thr, round(ig,4), 'boundary' if ys[k-1]!=ys[k] else 'nonboundary')
