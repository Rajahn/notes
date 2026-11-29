import math
ln=math.log
# 命题 46.8：预算分配
d=0.05; a=math.sqrt(ln(3/d)/2); print('a',a)
kap=[1.0,3.0,0.1]; B=3000
s=sum(k**(1/3) for k in kap); c=B/s
nopt=[c*k**(-2/3) for k in kap]; print('n opt',[round(x,1) for x in nopt],'cost',sum(k*x for k,x in zip(kap,nopt)))
val=sum(a/math.sqrt(x) for x in nopt); print('val',val,'formula',a*s**1.5/math.sqrt(B))
neq=[B/3/k for k in kap]; print('equal spend n',neq,'val',sum(a/math.sqrt(x) for x in neq))
# 只花在测试与裁决上、锚定 400
# 1/n 型（CP 对罕见事件近似 ~ ln(1/δ)/n）: n_i ∝ (a_i/κ_i)^{1/2}
A=ln(3/d); s2=sum(math.sqrt(A*k) for k in kap)
n2=[math.sqrt(A/k)*B/s2 for k in kap]; print('1/n type n opt',[round(x,1) for x in n2],'val',sum(A/x for x in n2),'formula',s2**2/B)
# 码长取小的例子
n=3000
def marg(bits): return math.sqrt((bits*ln(2)+ln(1/d))/(2*n))
G=8*math.log2(3)
for T in (8,40):
    tr=T*math.log2(5)+G+1; pr=30+1+G+1
    print('T',T,'transcript bits',round(tr,2),marg(tr),'prior bits',round(pr,2),marg(pr))
# 练习 46.10: 加入 u
lnG4=16*ln(3); e4=math.sqrt((lnG4+8*ln(5)+ln(2/d))/(2*n)); e3=math.sqrt((8*ln(3)+8*ln(5)+ln(2/d))/(2*n))
print('m=4 2eps',2*e4,'m=3 2eps',2*e3,'diff',2*e4-2*e3)
# 因果例子
pA=0.08; pB=0.1*0.8+0.9*0.08; print('do(p=0) S prob in b=0 cell: A',pA,'B',pB)
