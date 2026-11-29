from scipy.stats import beta
rows=[(0.95,800,8),(0.90,1100,22),(0.85,1350,41),(0.80,1550,62),(0.75,1720,95),(0.70,1850,130)]
def U(k,n,d): return 1.0 if k==n else beta.ppf(1-d,k+1,n-k)
for t,n,k in rows:
    print(t,n,k,round(k/n,4),'U(.05)=%.4f'%U(k,n,0.05),'U(.05/6)=%.4f'%U(k,n,0.05/6))
# scenario where first fails
