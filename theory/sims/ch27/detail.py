exec(open('policy.py').read().split('import sys')[0])
for q in [{'a':0.8,'b':0.5,'p':0.1},{'a':1.0,'b':0.55,'p':0.4}]:
    print('CASE',q,best(q))
    for j in 'abp':
        for v in (0,1):
            q2=dict(q);q2[j]=float(v); print('  ',j,'=',v,'pr',round(q[j] if v else 1-q[j],3),best(q2)[0],round(best(q2)[1],4),{k:round(x,4) for k,x in best(q2)[3].items()})
    # adaptive b then p
    for first,second in [('b','p'),('p','b')]:
        e=0; nq=0
        for v in (0,1):
            pr=q[first] if v else 1-q[first]; q2=dict(q); q2[first]=float(v)
            # then verify second always
            e2=0
            for u in (0,1):
                pr2=q[second] if u else 1-q[second]; q3=dict(q2); q3[second]=float(u); e2+=pr2*best(q3)[1]
            c_stop=best(q2)[1]
            print('   after',first,'=',v,'stop cost',round(c_stop,4),'verify',second,'cost',round(e2,4))
