from mt import *
n1,n2=1000,500
# (name, before count, after count)
facts=[('腐烂',300,206),('包装破损',100,82),('冰袋融化',150,47),('图片模糊',80,63),('描述含照片',600,320),
('买家催促',200,130),('提及海鲜',120,84),('提及物流延误',250,152),('重量不足',50,30),('异味',90,56),
('多次申诉',40,26),('提及发票',70,38),('退款金额高',150,80),('包装完好',500,240),('提及冷链',60,33),
('夜间下单',220,108),('首单',180,95),('提及赠品',30,17),('提及颜色',110,52),('提及保质期',130,66)]
ps=[]
for nm,b,a in facts:
    _,p=fisher_exact([[b,n1-b],[a,n2-a]])
    ps.append(p)
a=0.05
r_b=bonf(ps,a); r_s,ts=sidak(ps,a); r_h=holm(ps,a); r_hc=hoch(ps,a); r_bh,kbh=bh(ps,a); r_by,kby=bh(ps,a,True)
o=np.argsort(ps)
for rank,i in enumerate(o,1):
    nm,b,aa=facts[i]
    print(f"{rank:2d} {nm:6s} {b/n1:.3f} {aa/n2:.3f} p={ps[i]:.5f} holmthr={a/(20-rank+1):.5f} bhthr={rank*a/20:.4f} byth={rank*a/20/sum(1/k for k in range(1,21)):.5f}",
      int(r_b[i]),int(r_s[i]),int(r_h[i]),int(r_hc[i]),int(r_bh[i]),int(r_by[i]))
print('sidak thr',ts,'bonf thr',a/20,'H20',sum(1/k for k in range(1,21)))
print('counts',sum(r_b),sum(r_s),sum(r_h),sum(r_hc),kbh,kby)
print('unadjusted <0.05:',sum(p<=0.05 for p in ps))
print('1-0.95^20',1-0.95**20)
