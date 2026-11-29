from scipy.stats import fisher_exact
n1,n2=1000,500
for b,targets in [(300,[0.00002]),(100,[0.0006]),(150,[0.0027]),(80,[0.006]),(200,[0.009]),(120,[0.012]),(250,[0.03])]:
    best=[]
    for a in range(0,n2+1):
        _,p=fisher_exact([[b,n1-b],[a,n2-a]])
        best.append((abs(p-targets[0])/targets[0],a,p))
    best.sort(); print(b,targets,best[:3])
