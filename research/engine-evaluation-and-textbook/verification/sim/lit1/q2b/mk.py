import json,os,sys
def jev(q):
    return {"$read":"jev@1","binding":{"request":{"model":"example-model@1",
      "questions":{q:{"type":"choice","instructions":"判断 "+q,"criteria":{"yes":"是","no":"否","unknown":"无法判断"}}},
      "state":{"d":{"$expr":"=inputs.d"}}},
      "decode":{"mode":"yes_no_at_least@1","thresholds":{"tau_yes":0.8,"tau_no":0.8}}},"returns":"Bool"}
def prog(with_aux):
    p={"authoring":"v5-author/1","dsl":"5","id":"agree-probe","inputs":{"d":"Text"},
       "effects":{"c":jev("c"),"y":jev("y"),"n":jev("n")},
       "decisions":{"v":{"$expr":{"$if":"=effects.c","then":"=effects.y","else":"=effects.n"},"type":"Bool"}},
       "outputs":{"v":{"type":"Bool","value":"=decisions.v"}}}
    if with_aux: p["outputs"]["aux"]={"type":"Bool","value":"=effects.y and effects.n"}
    return p
def raw(q,py,pn,pu):
    return {"port":f"inline:/effects/{q}/expr","required":{"arg_a77816e860a53368":"案例"},"answers":{q:{"probabilities":{"yes":py,"no":pn,"unknown":pu}}}}
rs=[raw("c",0.4,0.4,0.2),raw("y",0.9,0.05,0.05),raw("n",0.9,0.05,0.05)]
for aux in (False,True):
    json.dump({"program":prog(aux),"inputs":{"d":"案例"},"raw_scores":rs},open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"aux_{aux}.json"),"w"),ensure_ascii=False,indent=1)
