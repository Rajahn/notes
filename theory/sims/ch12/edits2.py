import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from edits import *
e1=(((0,1),(2,1)),'S'); e2=(((0,1),(1,1),(3,0)),'B'); e3=(((1,0),(2,1),(3,1)),'S')
for nm,e in [('none',()),('e1',(e1,)),('e2',(e2,)),('e3',(e3,)),('e1e2',(e1,e2)),('e2e1',(e2,e1)),('e1e3',(e1,e3)),('e2e3',(e2,e3)),('e1e2e3',(e1,e2,e3))]:
    err=evaluate(e); print(nm,err,len(err)+0.5*len(e),'case10 pred',predict(e,D[9]))
for a,q in (e1,e2,e3): print(cname(a),q,[i+1 for i in cov[a]])
