"""Report 01 spot checks (independent re-computation of literature-team numbers used in the report)."""
import math
from math import comb, log, sqrt, erf

def phi(x): return 0.5*(1+erf(x/sqrt(2)))
def phinv(p):
    lo,hi=-10,10
    for _ in range(200):
        m=(lo+hi)/2
        if phi(m)<p: lo=m
        else: hi=m
    return (lo+hi)/2

print("== S3: five-vote histogram ==")
n=[534,25,31,14,16,140]; N=sum(n)
print("N",N,"disputed",sum(n[1:5]))
# exchangeable single rater vs majority
num=sum(n[k]*k/5 for k in range(3,6)); den=sum(n[k]*k/5 for k in range(6))
print("exchangeable precision vs majority %.4f (%.1f/%.1f)"%(num/den,num,den))
maj_pos=sum(n[k] for k in range(3,6)); rec=num/maj_pos
print("exchangeable recall vs majority %.4f"%rec)
# P(rater positive & majority negative | disputed)
p=(n[1]*1/5+n[2]*2/5)/sum(n[1:5]); print("p(pos & maj neg | disputed) %.4f"%p, "expected of 26: %.2f"%(26*p))
tail=sum(comb(26,k)*p**k*(1-p)**(26-k) for k in range(13,27)); print("P(>=13 of 26) %.2e"%tail)

# two-class homogeneous conditional-independence model via EM
pi,s,t=0.2,0.9,0.95
for it in range(5000):
    # E
    r=[]
    for k in range(6):
        a=pi*comb(5,k)*s**k*(1-s)**(5-k); b=(1-pi)*comb(5,k)*(1-t)**k*t**(5-k)
        r.append(a/(a+b))
    # M
    w1=sum(n[k]*r[k] for k in range(6)); w0=N-w1
    pi=w1/N
    s=sum(n[k]*r[k]*k for k in range(6))/(5*w1)
    t=sum(n[k]*(1-r[k])*(5-k) for k in range(6))/(5*w0)
exp=[N*(pi*comb(5,k)*s**k*(1-s)**(5-k)+(1-pi)*comb(5,k)*(1-t)**k*t**(5-k)) for k in range(6)]
G2=2*sum(n[k]*log(n[k]/exp[k]) for k in range(6))
X2=sum((n[k]-exp[k])**2/exp[k] for k in range(6))
print("2-class: pi %.4f s %.4f t %.4f"%(pi,s,t)); print(" expected",[round(e,2) for e in exp]); print(" G2 %.2f X2 %.2f"%(G2,X2))
# chi2 df=2 survival = exp(-x/2)
print(" p(df=2) %.2e"%math.exp(-G2/2))
# 3-class free EM
w=[0.7,0.2,0.1]; a=[0.01,0.98,0.4]
for it in range(20000):
    R=[]
    for k in range(6):
        v=[w[c]*comb(5,k)*a[c]**k*(1-a[c])**(5-k) for c in range(3)]
        z=sum(v); R.append([x/z for x in v])
    for c in range(3):
        wc=sum(n[k]*R[k][c] for k in range(6))
        w[c]=wc/N
        a[c]=min(max(sum(n[k]*R[k][c]*k for k in range(6))/(5*wc),1e-12),1-1e-12)
exp3=[N*sum(w[c]*comb(5,k)*a[c]**k*(1-a[c])**(5-k) for c in range(3)) for k in range(6)]
G3=2*sum(n[k]*log(n[k]/exp3[k]) for k in range(6))
print("3-class: w",[round(x,4) for x in w],"a",[round(x,4) for x in a]); print(" expected",[round(e,1) for e in exp3]," G2 %.2f"%G3)
amb=a[2]; pmaj=sum(comb(5,k)*amb**k*(1-amb)**(5-k) for k in range(3,6)); print(" P(majority positive | ambiguous) %.4f"%pmaj, " ambiguous count %.1f"%(w[2]*N))

print("== S3: n_eff and AUC of averaged correlated readings ==")
rho=0.683
print("n_eff(2) %.3f  limit %.3f"%(2/(1+rho),1/rho))
d=sqrt(2)*phinv(0.606); print("d' for AUC .606: %.3f"%d)
# AUC_avg = Phi( d / sqrt(1+rho) ) with AUC_single = Phi(d/sqrt2)
for r in (0,0.2,0.4,0.6,0.683,0.8,0.9,1.0):
    print(" rho %.3f AUC_avg %.3f gain %+.3f"%(r,phi(d/sqrt(1+r)),phi(d/sqrt(1+r))-0.606))
# Hanley-McNeil SE
def hm(auc,npos,nneg):
    q1=auc/(2-auc); q2=2*auc*auc/(1+auc)
    return sqrt((auc*(1-auc)+(npos-1)*(q1-auc*auc)+(nneg-1)*(q2-auc*auc))/(npos*nneg))
print(" SE(AUC=.606) npos=60: %.3f npos=140: %.3f (nneg=390)"%(hm(0.606,60,390),hm(0.606,140,390)))
print(" d2/d1 threshold %.3f"%(sqrt(2*(1+rho))-1))

print("== S3: one-bit quantization keeps 2/pi of Fisher information ==")
def fisher_ratio(c):
    pdf=math.exp(-c*c/2)/sqrt(2*math.pi); F=phi(c)
    return pdf*pdf/(F*(1-F))
for c in (0,0.5,1,2): print(" |c-theta| %.1f ratio %.4f"%(c,fisher_ratio(c)))
print(" 2/pi %.4f  dB %.2f"%(2/math.pi,10*math.log10(math.pi/2)))

print("== S3: correlated majority vote (Beta-Binomial) ==")
# p=0.7, rho=0.683 -> kappa=1/rho-1
def bb_majority(nv,p,rho,grid=20000):
    if rho==0:
        return sum(comb(nv,k)*p**k*(1-p)**(nv-k) for k in range(nv//2+1,nv+1))
    kap=1/rho-1; al=p*kap; be=(1-p)*kap
    # integrate over q ~ Beta(al,be) using midpoint in transformed space
    lg=math.lgamma
    lB=lg(al)+lg(be)-lg(al+be)
    tot=0.0
    for k in range(nv//2+1,nv+1):
        tot+=comb(nv,k)*math.exp(lg(al+k)+lg(be+nv-k)-lg(al+be+nv)-lB)
    return tot
for nv in (5,25):
    print(" n=%d independent %.3f correlated %.3f"%(nv,bb_majority(nv,0.7,0),bb_majority(nv,0.7,0.683)))

print("== S4: small-sample intervals and certificates ==")
def binom_sf(k,n,p):  # P(X>=k)
    return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
def binom_cdf(k,n,p): return 1-binom_sf(k+1,n,p)
def cp(k,n,alpha=0.05):
    def solve(f,lo,hi):
        for _ in range(200):
            m=(lo+hi)/2
            if f(m): lo=m
            else: hi=m
        return (lo+hi)/2
    lo=0.0 if k==0 else solve(lambda p: binom_sf(k,n,p)<alpha/2,0,1)
    hi=1.0 if k==n else solve(lambda p: binom_cdf(k,n,p)>alpha/2,0,1)
    return lo,hi
for k,n_ in ((22,44),(22,27),(26,44),(18,44)):
    lo,hi=cp(k,n_); print(" CP %d/%d [%.3f, %.3f] halfwidth %.3f"%(k,n_,lo,hi,(hi-lo)/2))
for n_ in (44,27):
    k=min(k for k in range(n_+1) if binom_sf(k,n_,0.8)<=0.05); print(" certify >=0.80 one-sided 95%% with n=%d needs k>=%d (tail %.4f; k-1 tail %.4f)"%(n_,k,binom_sf(k,n_,0.8),binom_sf(k-1,n_,0.8)))
print(" one positive = %.2f pp recall; one of 27 = %.2f pp precision"%(100/44,100/27))

print("== S4: Occam widths ==")
def occam(bits,n_,delta=0.05): return sqrt((bits*math.log(2)+math.log(1/delta))/(2*n_))
for Kb in (4928,4840,88): print(" K=%d bytes width %.3f"%(Kb,occam(8*Kb,450)))
print(" zero-bit floor %.4f"%occam(0,450))
for w in (0.10,0.20):
    bits=(2*450*w*w-math.log(20))/math.log(2); print(" max bits for width %.2f: %.1f"%(w,bits))
for Kb in (4928,88,8):
    n_=(8*Kb*math.log(2)+math.log(20))/(2*0.1**2); print(" n needed for width .10 at K=%d bytes: %.0f"%(Kb,n_))
print(" MDL exchange: one more error costs %.2f bits; 1 byte = %.1f errors; 88 bytes = %.0f errors"%(math.log2((450-65)/66),8/math.log2((450-65)/66),88*8/math.log2((450-65)/66)))

print("== S4: exact sign test minimal fixes ==")
for h in range(0,5):
    row=[]
    for a in (0.05,0.10):
        f=h
        while True:
            D=f+h
            pv=sum(comb(D,k) for k in range(f,D+1))/2**D if D>0 else 1.0
            if pv<=a: break
            f+=1
        row.append(f)
    print(" harms %d: one-sided .05 -> %d fixes, .10 -> %d fixes"%(h,row[0],row[1]))
print(" +4/+1: one-sided p = %.4f ; 4/0: %.4f"%(sum(comb(5,k) for k in range(4,6))/32, 1/16))

print("== S4: Thresholdout Thm 25 sample sizes (m=12, beta=.05) ==")
def thr_n(B,tau,m=12,beta=0.05):
    sig=tau/(96*math.log(4*m/beta)); t=tau/8; b=beta/(2*m)
    n0=max(2*B/(sig*t), math.log(6/b)/t**2)
    n1=80*sqrt(B*math.log(1/(t*b)))/(t*sig)
    return min(n0,n1)
for B,tau in ((1,1/44),(1,4/44),(1,0.2),(1,1.0),(3,4/44)):
    print(" B=%d tau=%.4f n>=%.3g"%(B,tau,thr_n(B,tau)))

print("== S4: winner's curse on visible recall (m iid null candidates, 96 positives, r=38/96) ==")
import random
random.seed(7)
r=38/96
def emax(m,reps=20000):
    tot=0
    for _ in range(reps):
        best=0
        for _ in range(m):
            x=sum(1 for _ in range(96) if random.random()<r)
            if x>best: best=x
        tot+=best
    return tot/reps/96-r
for m in (10,50): print(" m=%d bias %+.2f pp"%(m,100*emax(m, 4000 if m==50 else 20000)))
