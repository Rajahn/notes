import json,os,sys
def prog(b_expr, a_expr):
    return {"authoring":"v5-author/1","dsl":"5","id":"monotone-probe",
      "types":{"V":{"Enum":["SELLER","BUYER","MANUAL"]}},
      "inputs":{"a":"Bool"},
      "features":{"a2":a_expr,"r":b_expr},
      "decisions":{"v":{"$expr":{"$default":{"$if":"=features.a2 and features.r","then":"SELLER","else":"BUYER"},
                                 "if_absent":"BUYER","if_unknown":"MANUAL"},"type":"V"}},
      "outputs":{"v":{"type":"V","value":"=decisions.v"},
                 "conj":{"type":"Bool","value":"=features.a2 and features.r"}}}
cases={
 # a 缺失(absent)，r 为模型 unknown
 "s1_absent_unknown": (prog({"$unknown":"choice_threshold:r","type":"Bool"},"=inputs.a"),{}),
 # 仅细化 r: unknown -> true（a 仍缺失）
 "s2_absent_true": (prog({"$expr":"=true","type":"Bool"},"=inputs.a"),{}),
 # 再细化 a: absent -> false
 "s3_false_true": (prog({"$expr":"=true","type":"Bool"},"=inputs.a"),{"a":False}),
}
for k,(p,inp) in cases.items():
    json.dump({"program":p,"inputs":inp},open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"{k}.json"),"w"),ensure_ascii=False,indent=1)
