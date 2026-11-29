def obs(pi,se,sp,e1,e0):
    p1=pi*se+(1-pi)*(1-sp)   # Pr(read 1)
    ppv=pi*se/p1; npv=(1-pi)*sp/(1-p1)
    et1=ppv*e1+(1-ppv)*e0
    et0=(1-npv)*e1+npv*e0
    return p1,ppv,npv,et1,et0
for se,sp in [(1,1),(0.95,0.95),(0.8,0.8),(0.9,0.95),(0.6,0.95)]:
    p1,ppv,npv,et1,et0=obs(0.5,se,sp,0.85,0.15)
    # cost: rule read1->S, read0->B: cost = Pr(Y=S,read0)*3+Pr(Y=B,read1)*1
    c_rule=(1-p1)*et0*3+p1*(1-et1)*1
    c_allS=p1*(1-et1)+(1-p1)*(1-et0)
    err_rule=(1-p1)*et0+p1*(1-et1)
    print(se,sp,'p1=%.4f ppv=%.4f npv=%.4f et1=%.4f et0=%.4f diff=%.4f factor=%.4f'%(p1,ppv,npv,et1,et0,et1-et0,ppv+npv-1),'cost rule %.4f allS %.4f err %.4f'%(c_rule,c_allS,err_rule))
# base rate S
print('base S',0.5*0.85+0.5*0.15)
