"""How the calibration treats a measured rule against one never read on history, and what gets compiled."""
import sys, json; sys.path.insert(0,__import__('os').environ['ENGINE_REPO'])
from cli.iteration.frontier_search import Candidate, nested_calibrate_anchored, recommend_min_marginal_groups
from cli.iteration.evolution_controller import EvolutionController
from cli.iteration.fact_contracts import EvidenceRecord, FactContract, MechanismSpec, SourceDescriptor
b=lambda it: sum(1<<i for i in it)
labels='M'*80+'N'*80+'U'*40+'M'*120+'N'*200+'U'*80; nD=200; size=len(labels); allb=(1<<size)-1
D=(1<<nD)-1; H=allb&~D; parent=b(range(0,32))|b(range(200,280)); pu=allb&~parent
guard={'H':dict(mask=H,max_extra_fp_n=0,max_extra_fp_u=0)}
hit=b(range(40,60)); errH=b(range(320,332))
def run(group):
    r=nested_calibrate_anchored(labels,parent,0,{'g':group},list(range(size)),parent_u_mask=pu,target_mask=D,guard_domains=guard)
    return r['status'],r['refit']['program'].rules,(r['oof'].tp,r['oof'].fp_n,r['oof'].fp_u),'H',r['guard_results']['H']['counts']
print('A. better rule, read on history, 12 N there   ',run({'read':Candidate(hit|b(range(60,66))|errH)}))
print('B. same rule, history not read and gated away ',run({'unread':Candidate(hit|b(range(60,66)),measured_mask=D,pre_gate_mask=D)}))
print('C. both offered: which one is kept            ',run({'read':Candidate(hit|b(range(60,66))|errH),'unread':Candidate(hit,measured_mask=D,pre_gate_mask=D)}))
# --- does the gate survive compilation?
src=SourceDescriptor('open','family_a',root_provenance_ids=('photo',)); con=FactContract('open','v1',('open',)); spec=MechanismSpec('seam',(con.key,))
cases=[]; 
for i,y in enumerate(labels):
    fires=bool((hit>>i)&1) if i<nD else None     # history was never read
    recs=[] if fires is None else [EvidenceRecord(src,('p%d'%i,),'m%d'%i,'d%d'%i,fires)]
    cases.append(('g%d'%i,y,'base',recs))
c=EvolutionController('parent',dict(target_precision=.9),dict(development=['g%d'%i for i in range(size)],calibration=['c'],confirmation=['x'],sealed=['s']),parent_m_mask=parent,parent_n_mask=0,parent_u_mask=pu)
c.build([src],[con],cases)
rep=c.search([spec],improves=lambda _:True,candidate_groups={'g':{'seam':Candidate(hit,measured_mask=D,pre_gate_mask=D)}},calibrate_kwargs=dict(target_mask=D,guard_domains=guard))
print('D. controller: ',c.calibration['status'],c.calibration['selected'] and c.calibration['selected']['program'].rules,'measurement_complete',c.calibration['measurement_complete'],'step',c.step)
seen={}
class Gate:
    def ask(self,*a): return 'PASS'
def frozen(p): seen['p']=p; return 'prog'
print('   confirm ->',c.confirm(Gate(),frozen))
print('   compiled output:',json.dumps(seen['p']['outputs']['selected']['value'],ensure_ascii=False)); print('   features:',json.dumps(seen['p']['features'],ensure_ascii=False)); print('   inputs:',seen['p']['inputs'])
# same thing without the gate: the honest accounting refuses
c2=EvolutionController('parent',dict(target_precision=.9),dict(development=['g%d'%i for i in range(size)],calibration=['c'],confirmation=['x'],sealed=['s']),parent_m_mask=parent,parent_n_mask=0,parent_u_mask=pu)
c2.build([src],[con],cases); c2.search([spec],improves=lambda _:True,candidate_groups={'g':{'seam':Candidate(hit,measured_mask=D)}},calibrate_kwargs=dict(target_mask=D,guard_domains=guard))
print('E. same controller, no gate:',c2.calibration['status'],c2.calibration['refit']['program'].rules)
print('F. recommended support by effective size:',{n:recommend_min_marginal_groups((1<<n)-1,list(range(n))) for n in (100,300,384,391,392,500,800,880,881,1182,1566)})
