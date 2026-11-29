import random, math
def H(n): return sum(1/i for i in range(1,n+1))
for n in [20,50]:
    print(n,'bound e n H(n)',math.e*n*H(n), 'en ln n',math.e*n*math.log(n))
rng=random.Random(1)
def run(n):
    x=[rng.randint(0,1) for _ in range(n)];f=sum(x);t=0
    while f<n:
        y=[b^(rng.random()<1/n) for b in x];t+=1
        if sum(y)>=f: x=y;f=sum(y)
    return t
for n in [20]:
    ts=[run(n) for _ in range(2000)]; print('mean',sum(ts)/len(ts))
# lower bound per level: prob improve from level i >= (n-i)/n*(1-1/n)^(n-1) >= (n-i)/(en)
n=20;print('(1-1/n)^(n-1)',(1-1/n)**(n-1),1/math.e)
# n^n bound for n=20 
print(20**20)
