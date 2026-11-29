import numpy as np, sim_final as M
# patch run to return final sel acc: re-implement by monkeypatching record? simpler: copy run logic
import types
src=open('sim_final.py').read()
src=src.replace("    return np.array(hist), acc_useful","    return np.array(hist), acc_useful, cur_sel")
src=src[:src.index("if __name__")]
ns={}; exec(src,ns)
for name,ms,ho,eta in [('C',0,1,0.01),('E',1,1,0.0)]:
    r=[ns['run'](s,ms,ho,eta=eta) for s in range(200)]
    print(name,'sel',np.mean([x[2] for x in r]),'test',np.mean([x[0][-1][3] for x in r]))
