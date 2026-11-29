"""Reiter's HS-tree with pruning (rules 1-3) vs Greiner et al.'s HS-DAG, with an oracle
that may return non-minimal conflict sets (first set in list F disjoint from H)."""
import itertools, random
def mhs(F):
    U=sorted(set().union(*F))
    res=[]
    for k in range(len(U)+1):
        for H in itertools.combinations(U,k):
            Hs=frozenset(H)
            if any(r<=Hs for r in res): continue
            if all(Hs&f for f in F): res.append(Hs)
    return set(res)

class Node:
    def __init__(s,H,parent,edge):
        s.H=H; s.parent=parent; s.edge=edge; s.label=None; s.children={}; s.closed=False; s.alive=True
def subtree(n):
    out=[n]
    for c in n.children.values(): out+=subtree(c)
    return out

def reiter_tree(F, trace=False):
    F=[frozenset(f) for f in F]
    root=Node(frozenset(),None,None)
    queue=[root]; allnodes=[root]
    while queue:
        n=queue.pop(0)
        if not n.alive: continue
        alive=[m for m in allnodes if m.alive]
        # rule 2a: close if some check node's H subset of H(n)
        if any(m.label=='ok' and m.H<=n.H for m in alive if m is not n):
            n.closed=True; continue
        # rule 2b: close if an earlier generated node has the same H
        if any(m.H==n.H and m is not n and allnodes.index(m)<allnodes.index(n) and not m.closed for m in alive):
            n.closed=True; continue
        # rule 1: reuse labels
        lab=None
        for m in alive:
            if isinstance(m.label,frozenset) and not (m.label & n.H):
                lab=m.label; break
        new=False
        if lab is None:
            for f in F:
                if not (f & n.H): lab=f; new=True; break
        if lab is None:
            n.label='ok'
            if trace: print('ok',sorted(n.H))
            continue
        n.label=lab
        if trace: print('node',sorted(n.H),'label',sorted(lab))
        # rule 3: pruning
        if new:
            for m in [m for m in allnodes if m.alive]:
                if isinstance(m.label,frozenset) and lab < m.label:
                    if trace: print('  prune: relabel',sorted(m.H),sorted(m.label),'->',sorted(lab))
                    for a in m.label - lab:
                        if a in m.children:
                            for x in subtree(m.children[a]): x.alive=False
                            del m.children[a]
                    m.label=lab
        if not n.alive: continue
        for a in sorted(n.label):
            c=Node(n.H|{a},n,a); n.children[a]=c; queue.append(c); allnodes.append(c)
    return {m.H for m in allnodes if m.alive and m.label=='ok'}

def greiner_dag(F, trace=False):
    F=[frozenset(f) for f in F]
    nodes={}  # H -> dict(label, children set of H, parents set)
    root=frozenset(); nodes[root]={'label':None,'ch':{},'par':set(),'closed':False}
    queue=[root]
    def remove_edge(pH,a):
        cH=nodes[pH]['ch'].pop(a)
        nodes[cH]['par'].discard(pH)
        if not nodes[cH]['par'] and cH!=root:
            for b,gH in list(nodes[cH]['ch'].items()): remove_edge(cH,b)
            del nodes[cH]
    while queue:
        H=queue.pop(0)
        if H not in nodes: continue
        if any(nodes[m]['label']=='ok' and m<=H for m in nodes if m!=H):
            nodes[H]['closed']=True; continue
        lab=None
        for m in nodes:
            l=nodes[m]['label']
            if isinstance(l,frozenset) and not (l&H): lab=l;break
        new=False
        if lab is None:
            for f in F:
                if not (f&H): lab=f;new=True;break
        if lab is None:
            nodes[H]['label']='ok'; continue
        nodes[H]['label']=lab
        if new:
            for m in list(nodes):
                if m not in nodes: continue
                l=nodes[m]['label']
                if isinstance(l,frozenset) and lab<l:
                    for a in l-lab:
                        if a in nodes[m]['ch']: remove_edge(m,a)
                    nodes[m]['label']=lab
        if H not in nodes: continue
        for a in sorted(nodes[H]['label']):
            H2=H|{a}
            if H2 in nodes:
                nodes[H]['ch'][a]=H2; nodes[H2]['par'].add(H)
            else:
                nodes[H2]={'label':None,'ch':{},'par':{H},'closed':False}
                nodes[H]['ch'][a]=H2; queue.append(H2)
    oks={m for m in nodes if nodes[m]['label']=='ok'}
    return {m for m in oks if not any(o<m for o in oks)}

if __name__=='__main__':
    F=[{'a','b'},{'b','c'},{'a','c'},{'b','d'},{'b'}]
    print('true MHS',sorted(map(sorted,mhs([frozenset(f) for f in F]))))
    r=reiter_tree(F,trace=True)
    rmin={h for h in r if not any(o<h for o in r)}
    print('Reiter tree finds',sorted(map(sorted,rmin)))
    print('Greiner DAG finds',sorted(map(sorted,greiner_dag(F))))
    # random search for failures
    random.seed(1); fails=0
    U='abcde'
    for t in range(20000):
        k=random.randint(2,6)
        F=[frozenset(random.sample(U,random.randint(1,3))) for _ in range(k)]
        true=mhs(F)
        r=reiter_tree(F); rmin={h for h in r if not any(o<h for o in r)}
        g=greiner_dag(F)
        if g!=true: print('GREINER FAIL',F); break
        if rmin!=true: fails+=1
    print('random trials where Reiter tree misses:',fails)
