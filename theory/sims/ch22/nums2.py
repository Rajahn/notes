from math import *
# Prop 22.2 variance
w=[0.8,0.2]; eta=[0.05,0.6]
m=sum(a*b for a,b in zip(w,eta)); e2=sum(a*b*b for a,b in zip(w,eta))
vl=m*(1-m); ve=e2-m*m; print('mean',m,'var label',vl,'var eta',ve,'ratio',ve/vl,'ess x',vl/ve, 'E[eta(1-eta)]',sum(a*b*(1-b) for a,b in zip(w,eta)))
n=70; print('sd label mean',sqrt(vl/n),'sd eta mean',sqrt(ve/n))
# miscalibrated teacher: reports 0.5*eta+0.25 ? -> mean
tm=sum(a*(0.5*b+0.25) for a,b in zip(w,eta)); print('miscal mean',tm,'bias',tm-m)
# teacher overconfident: reports 0 for 0.05 and 1 for 0.6?
# critic
good_common=6650; good_rare=350; bad=3000
kc=good_common*0.8; kr=good_rare*0.4; kb=bad*0.2
kept=kc+kr+kb; print('kept',kept,'precision',(kc+kr)/kept,'rare share before',good_rare/7000,'after',kr/(kc+kr), 'good lost',7000-kc-kr)
print('raw precision',7000/10000)
# gold set
conf={'S':{'S':104,'B':14,'O':2},'B':{'S':16,'B':102,'O':2},'O':{'S':1,'B':1,'O':58}}
tot=sum(sum(v.values()) for v in conf.values()); corr=sum(conf[k][k] for k in conf)
print('gold',tot,'teacher acc',corr/tot,'err',1-corr/tot)
for k in conf: print(k,'recall',conf[k][k]/sum(conf[k].values()))
# predicted columns
for l in 'SBO': 
    col=sum(conf[k][l] for k in conf); print('teacher says',l,col,'precision',conf[l][l]/col)
print('hoeff two-sided m=300',sqrt(log(40)/600))
# triangle
errT=36/300; dis=15/300; a=6/300; b=4/300
print('student err',errT+dis-a-b,(errT+dis-a-b)*300,'upper',errT+dis,'lower',errT-dis)
# groups
print('short',18/60,'other',18/240)
# drift
print('fid v2',181/200,'bound',0.95-14/200)
# audit size
for eps,d in [(0.03,0.05),(0.02,0.05),(0.02,0.01),(0.05,0.05)]:
    print(eps,d,'n>=',log(1/d)/(2*eps*eps))
# rationales
print('flip',55/100)
# cost
print('facts cost', 5*0.05)
