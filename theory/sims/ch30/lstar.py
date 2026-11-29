from itertools import product
Sig="hc"
import sys
LIM=int(sys.argv[1]) if len(sys.argv)>1 else 2
def inL(w):
    i=w.find('c'); return i!=-1 and i<=LIM   # number of h before first c <=2
MQ={}
def mq(w):
    if w not in MQ: MQ[w]=inL(w)
    return MQ[w]
def row(s,E): return tuple(int(mq(s+e)) for e in E)
def hyp(S,E):
    rows={}
    for s in S: rows.setdefault(row(s,E),s)
    def acc(w):
        s=''
        for ch in w:
            r=row(s+ch,E); s=rows[r]
        return row(s,E)[0]==1
    return rows,acc
def eq(acc,maxlen=8):
    for L in range(maxlen+1):
        for t in product(Sig,repeat=L):
            w=''.join(t)
            if acc(w)!=inL(w): return w
    return None
S=['']; E=['']; neq=0
while True:
    while True:
        rowsS={row(s,E) for s in S}
        # closed
        nc=[s+a for s in S for a in Sig if row(s+a,E) not in rowsS]
        if nc: S.append(nc[0]); print('not closed, add',repr(nc[0])); continue
        # consistent
        inc=None
        for s1 in S:
            for s2 in S:
                if s1<s2 and row(s1,E)==row(s2,E):
                    for a in Sig:
                        for e in E:
                            if mq(s1+a+e)!=mq(s2+a+e): inc=(s1,s2,a+e);break
                        if inc:break
                if inc:break
            if inc:break
        if inc: E.append(inc[2]); print('inconsistent',inc,'add suffix',repr(inc[2])); continue
        break
    rows,acc=hyp(S,E); neq+=1
    print('S',S,'E',E,'states',len(rows),'MQ so far',len(MQ))
    for s in S: print('   row',repr(s),row(s,E))
    cex=eq(acc)
    print('EQ',neq,'cex',repr(cex))
    if cex is None: break
    for i in range(1,len(cex)+1):
        if cex[:i] not in S: S.append(cex[:i])
print('total MQ',len(MQ),'EQ',neq)
# check nerode classes count (minimal dfa) = 5
