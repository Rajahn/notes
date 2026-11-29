from shap import *
wrong=[o for o in permutations(N) if o.index(2)<o.index(1)]
for nm,f in [('geng',geng),('wu',wu)]:
    ph=shap(v_obs,f,x,wrong); print(nm,'asym wrong order q<p',[str(p) for p in ph],[round(float(p),4) for p in ph])
