import math
# 命题 47.3 two reads posterior range
pi,s,f=0.2,0.9,0.05
post=lambda q1,q0: pi*q1/(pi*q1+(1-pi)*q0)
print("single",post(s,f))
print("CI",post(s*s,f*f))
print("nonneg lower",post(s*s,f),"upper",post(s,f*f))
print("frechet lower",post(max(0,2*s-1),f),"upper",post(s,max(0,2*f-1)) if max(0,2*f-1)>0 else 1.0)
# reproduce rate rho0=Pr(T2=1|T1=1,Rc): q0=rho0*f
for r0 in [0.05,0.3,0.6,1.0]:
    for r1 in [0.9,1.0]:
        print("r0",r0,"r1",r1,post(r1*s,r0*f))
# observed agreement under CI
print("agree CI",pi*s*s+(1-pi)*f*f, "agree lower-endpoint", pi*s*s+(1-pi)*f, "upper-endpoint", pi*s+(1-pi)*f*f)
# drift
print("drift",12*0.02)
# PPI
N,n=20000,200
pz=pi; pt=pi*s+(1-pi)*f
vz=pz*(1-pz); vt=pt*(1-pt)
p_plus=pi*(1-s); p_minus=(1-pi)*f
m=p_plus-p_minus; v_res=p_plus+p_minus-m*m
print("pt",pt,"bias",pt-pz,"vz",vz,"vt",vt,"res mean",m,"v_res",v_res)
sd_gold=math.sqrt(vz/n); sd_ppi=math.sqrt(vt/N+v_res/n)
print("sd gold",sd_gold,"sd ppi",sd_ppi,"eff n",vz/(vt/N+v_res/n))
print("sd readonly (bias 0.02)",math.sqrt(vt/N))
# sealed test lifetime: margin sqrt((b ln2+ln(2k/delta))/(2n)) with k=b
for n in [2000,10000]:
  for eps in [0.05,0.03]:
    best=0
    for b in range(1,100000):
        if math.sqrt((b*math.log(2)+math.log(2*b/0.05))/(2*n))<=eps: best=b
        else: break
    print("n",n,"eps",eps,"bits",best)
# non-adaptive k with same margin
for n in [2000]:
    k=math.floor(0.05*math.exp(2*n*0.05**2)/2); print("nonadaptive k",k)
# screening cost
print(100*200+10*4000, 100*4000)
