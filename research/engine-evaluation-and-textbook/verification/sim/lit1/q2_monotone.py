"""Q2: 三种“没有 true”的东西 —— ⊥(缺回执/待答)、U(模型答 unknown/未达阈)、F(已知假) —— 混同即非单调。
程序: verdict = $if r then SELLER else BUYER；外加 guard g = not r。信息序: ⊥ ⊑ U ⊑ {T,F}（U 对“概念真值”仍是未定）。"""
def kleene_if(c,t,e):
    if c=='T': return t
    if c=='F': return e
    return t if t==e else 'U'          # 引擎语义: 条件未定时只有两支同值才给值
def run(r, collapse):
    c = collapse.get(r, r)
    return kleene_if(c,'SELLER','BUYER')
sem={'正确(⊥,U 都保持未定)':{}, '把缺回执当 false (CWA)':{'⊥':'F'}, '把模型 unknown 当 false':{'U':'F'}}
for name,col in sem.items():
    trace=[run(r,col) for r in ['⊥','U','T']]
    flips=len({x for x in trace if x!='U'})>1
    print(f'{name:<24} r: ⊥ -> U -> T  ==> verdict: {" -> ".join(trace)}   已知结论被推翻: {flips}')
# 解码器“胶着”(glut) 区域: yes_no_at_least@1 先判 yes 再判 no（ChoiceDecoder.java:331-336）
def yes_no(py,pn,ty,tn): return 'T' if py>=ty else ('F' if pn>=tn else 'U')
import itertools
for ty,tn in [(0.8,0.8),(0.2,0.8),(0.2,0.3)]:
    glut=[(py,pn) for py in [i/20 for i in range(21)] for pn in [i/20 for i in range(21)] if py+pn<=1+1e-9 and py>=ty and pn>=tn]
    print(f'tau_yes={ty}, tau_no={tn}: 同时满足 P(yes)>=tau_yes 且 P(no)>=tau_no 的格点数 = {len(glut)}'+(f'，例 {glut[0]} 解码为 {yes_no(*glut[0],ty,tn)}' if glut else ''))
