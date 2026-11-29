from actual import *
for case in [{'a':1,'b':0,'p':1},{'a':1,'b':1,'p':0},{'a':1,'b':0,'p':0},{'a':0,'b':1,'p':1}]:
    S=lambda v:v['Y']==1
    tree=Model(case,{'N1':lambda v:int(v['a'] and v['b']),'N2':lambda v:int(v['a'] and not v['b'] and v['p']),'Y':lambda v:int(v['N1'] or v['N2'])},['a','b','p','N1','N2','Y'])
    # also output-is-B / O indicators
    tree2=Model(case,{'N1':lambda v:int(v['a'] and v['b']),'N2':lambda v:int(v['a'] and not v['b'] and v['p']),'NB':lambda v:int(v['a'] and not v['b'] and not v['p']),'NO':lambda v:int(not v['a'])},['a','b','p','N1','N2','NB','NO'])
    act=tree2.solve(); lab='S' if act['N1'] or act['N2'] else ('B' if act['NB'] else 'O')
    phi={'S':lambda v:v['N1']==1 or v['N2']==1,'B':lambda v:v['NB']==1,'O':lambda v:v['NO']==1}[lab]
    print(case,lab,'modified:',causes(tree2,phi,['a','b','p'],3),'updated:',[x for x in 'abp' if cause_updated(tree2,[x],phi)])
    flat=Model(case,{'Y':lambda v:int(v['a'] and (v['b'] or v['p']))},['a','b','p','Y'])
    if lab=='S': print('   flat modified',causes(flat,S,['a','b','p'],3),'updated',[x for x in 'abp' if cause_updated(flat,[x],S)])
