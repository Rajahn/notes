import json, math
D=json.load(open('B.json')); n=1000
M={}
for i in range(3):
    for j in range(3):
        M[i,j]=sum(c*p[i]*p[j] for p,c,s in D)/n
        if i<j: print("M",i,j,M[i,j], sum(c*p[i]*p[j] for p,c,s in D))
be=[sum(c for p,c,s in D if p[j]!=0)/n for j in range(3)]
for i,j,k in [(0,1,2),(1,0,2),(2,0,1)]:
    a=math.sqrt(M[i,j]*M[i,k]/M[j,k])
    print("a",i,a, "alpha", (a/be[i]+1)/2)
# emp a_i = E[lambda_i y]
for i in range(3):
    ai=sum((s-(c-s))*p[i] for p,c,s in D)/n
    print("emp a",i,ai,(ai/be[i]+1)/2)
print("true a", [0.35*(2*.92-1),1*(2*.72-1),0.8*(2*.85-1)])
# brier
from em import post
