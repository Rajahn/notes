from itertools import combinations, permutations, product
def ancestors(G,S):
    # G: dict node->set(parents)
    res=set(S); stack=list(S)
    while stack:
        v=stack.pop()
        for p in G[v]:
            if p not in res: res.add(p); stack.append(p)
    return res
def dsep(G,X,Y,Z):
    # moralization of ancestral graph
    A=ancestors(G,set(X)|set(Y)|set(Z))
    adj={v:set() for v in A}
    for v in A:
        ps=[p for p in G[v] if p in A]
        for p in ps: adj[v].add(p); adj[p].add(v)
        for p,q in combinations(ps,2): adj[p].add(q); adj[q].add(p)
    seen=set(X); stack=list(X)
    while stack:
        v=stack.pop()
        for w in adj[v]:
            if w in Z or w in seen: continue
            if w in Y: return False
            seen.add(w); stack.append(w)
    return True
def pc(nodes, indep):
    adj={v:set(nodes)-{v} for v in nodes}
    sep={}
    l=0
    log=[]
    while any(len(adj[v])-1>=l for v in nodes):
        for a in nodes:
            for b in list(adj[a]):
                if b not in adj[a]: continue
                others=adj[a]-{b}
                if len(others)<l: continue
                for S in combinations(sorted(others),l):
                    if indep(a,b,set(S)):
                        adj[a].discard(b); adj[b].discard(a); sep[frozenset((a,b))]=set(S)
                        log.append((a,b,S)); break
        l+=1
    # v-structures
    arrows=set()
    for c in nodes:
        for a,b in combinations(sorted(adj[c]),2):
            if b not in adj[a] and c not in sep[frozenset((a,b))]:
                arrows.add((a,c)); arrows.add((b,c))
    return adj,sep,arrows,log
def vstructs(G):
    vs=set()
    for c in G:
        for a,b in combinations(sorted(G[c]),2):
            if a not in G[b] and b not in G[a]: vs.add((a,c,b))
    return vs
def skeleton(G):
    return {frozenset((v,p)) for v in G for p in G[v]}
def is_acyclic(G):
    seen=set();onstack=set()
    def dfs(v):
        onstack.add(v)
        for p in G[v]:
            if p in onstack: return False
            if p not in seen and not dfs(p): return False
        onstack.discard(v); seen.add(v); return True
    return all(dfs(v) for v in G if v not in seen)
def equiv_class(G):
    sk=list(skeleton(G)); res=[]
    for orient in product((0,1),repeat=len(sk)):
        H={v:set() for v in G}
        for e,o in zip(sk,orient):
            a,b=sorted(e)
            if o: H[b].add(a)
            else: H[a].add(b)
        if is_acyclic(H) and vstructs(H)==vstructs(G): res.append(H)
    return res
