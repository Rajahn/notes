"""Q1: 对照引擎四态 and/or 规则（engine/docs/semantics.md:16,26-27）与 Kleene K3、Belnap FDE。"""
import itertools
T,F='T','F'
# ---- 引擎规则（按文档逐字实现）----
RANK={'absent':1,'unknown':2,'error':3}
def eng_and(*xs):
    if F in xs: return F
    bad=[x for x in xs if x not in (T,F)]
    if bad: return max(bad,key=RANK.get)
    return T
def eng_or(*xs):
    if T in xs: return T
    bad=[x for x in xs if x not in (T,F)]
    if bad: return max(bad,key=RANK.get)
    return F
def eng_not(x): return {T:F,F:T}.get(x,x)
# 文档例子核对
assert eng_and(F,'unknown')==F and eng_and('error',F)==F and eng_and(T,'unknown')=='unknown' and eng_and('unknown','absent')=='unknown'
assert eng_or('error',T)==T and eng_or('absent','unknown')=='unknown' and eng_or('absent','error')=='error'
print('引擎文档例子全部复现')
# ---- Kleene 强三值：把 absent/unknown/error 都塌缩成 U ----
def col(x): return x if x in (T,F) else 'U'
def k3_and(a,b):
    if F in (a,b): return F
    if 'U' in (a,b): return 'U'
    return T
def k3_or(a,b):
    if T in (a,b): return T
    if 'U' in (a,b): return 'U'
    return F
S=[T,F,'absent','unknown','error']
ok=all(col(eng_and(a,b))==k3_and(col(a),col(b)) and col(eng_or(a,b))==k3_or(col(a),col(b)) for a in S for b in S)
print('引擎 and/or 在“非 known 一律视作 U”的投影下 == Kleene 强三值:',ok)
# ---- 单调性（信息序：U ⊑ T, U ⊑ F；同时检验严重度标签）----
def leq_k3(x,y): return x==y or x=='U'
mono=all(leq_k3(k3_and(a,b),k3_and(c,d)) for a,b,c,d in itertools.product([T,F,'U'],repeat=4) if leq_k3(a,c) and leq_k3(b,d))
print('K3 and 关于信息序单调:',mono)
# 把非 known 状态按 absent<unknown<error 也当作信息序的一部分（都在 T/F 之下）
def leq_eng(x,y):
    if x==y: return True
    if x in (T,F): return False
    if y in (T,F): return True   # 任何非 known 都可被细化为 known
    return RANK[x]<=RANK[y]
viol=[(a,b,c,d) for a,b,c,d in itertools.product(S,repeat=4) if leq_eng(a,c) and leq_eng(b,d) and not leq_eng(eng_and(a,b),eng_and(c,d))]
print('若把 absent<unknown<error 也视作信息递增，引擎 and 的单调性反例数:',len(viol), viol[:3])
# ---- Belnap FDE: 值为 (支持真, 支持假) ----
B={'N':(0,0),'T':(1,0),'F':(0,1),'B':(1,1)}
inv={v:k for k,v in B.items()}
def b_and(x,y): (t1,f1),(t2,f2)=B[x],B[y]; return inv[(t1&t2,f1|f2)]
def b_or(x,y): (t1,f1),(t2,f2)=B[x],B[y]; return inv[(t1|t2,f1&f2)]
def b_not(x): t,f=B[x]; return inv[(f,t)]
print('Belnap: N∧B =',b_and('N','B'),' N∨B =',b_or('N','B'),' ¬B =',b_not('B'),' B∧F =',b_and('B','F'))
# 尝试映射 error->B, absent/unknown->N
m={T:'T',F:'F','absent':'N','unknown':'N','error':'B'}
mism=[(a,b,eng_and(a,b),b_and(m[a],m[b])) for a in S for b in S if m.get(eng_and(a,b))!=b_and(m[a],m[b])]
print('映射 error→B、absent/unknown→N 后与 Belnap ∧ 不一致的组合:',mism)
m2={T:'T',F:'F','absent':'N','unknown':'N','error':'N'}
mism2=[(a,b) for a in S for b in S if m2[eng_and(a,b)]!=b_and(m2[a],m2[b]) or m2[eng_or(a,b)]!=b_or(m2[a],m2[b])]
print('映射全部非 known→N 后不一致组合数:',len(mism2),'（即引擎 = FDE 限制在 {N,T,F} 上 = K3）')
