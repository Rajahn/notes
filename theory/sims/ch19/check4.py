import numpy as np, math
mass={'A':.25,'B1':.3,'B2':.05,'B3':.4}
ls={'A':0,'B1':.2,'B2':.1,'B3':.1}
R=sum(mass[k]*ls[k] for k in mass); E2=sum(mass[k]*ls[k]**2 for k in mass)
vs=E2-R*R; vh=R*(1-R); print('h2 R',R,'vs',vs,'vh',vh,'ratio',vh/vs)
# K=2 high-T: grad of CE wrt v1 -> (1/T)(r1-q1); r1 = sigmoid((v1-v2)/T)
# check limit T^2 grad -> (1/2)*((v1-v2)/2 ... ) compute
z=np.array([1.5,-0.5]); v=np.array([0.2,0.0])
def sm(x): e=np.exp(x-x.max()); return e/e.sum()
for T in [1,5,50,500]:
    g=(sm(v/T)-sm(z/T))/T; print(T,T*T*g)
u=(v-v.mean())-(z-z.mean()); print('limit',u/2, 'diff d_v - d_z',(v[0]-v[1])-(z[0]-z[1]))
# mismatch example
print('dis_P', 0.01*1, 'dis_Q', 0.05)
# teacher overconfident bias e.g. B1 q=(.99,.01)
