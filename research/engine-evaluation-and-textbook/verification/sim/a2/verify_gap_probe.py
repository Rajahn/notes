"""A2: does varying --max-gap on a stored question leak the exact gap for free, without a ledger entry?
Mocks the frozen evaluator exactly like cli/iteration/tests/test_judge.py does. No service, no network."""
import sys, tempfile, json
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import judge
from objective import Objective

OBJ = Objective({'output': 'verdict', 'positive': ['POS'], 'costs': {'false_positive': 2, 'false_negative': 1}})
A = {'P': {'status': 'resolved', 'value': 'POS'}, 'N': {'status': 'resolved', 'value': 'NEG'}}

def suite(npos, nneg):
    return {'cases': [{'case': 'c%03d' % i, 'expected': {'verdict': 'POS' if i < npos else 'NEG'}} for i in range(npos + nneg)]}

def outputs(s, tp, fp):
    npos = sum(c['expected']['verdict'] == 'POS' for c in s['cases'])
    out = {}
    for i, c in enumerate(s['cases']):
        pos = i < tp if i < npos else (i - npos) < fp
        out[c['case']] = {'output': A['P' if pos else 'N']}
    return out

check, visible = suite(44, 180), suite(96, 354)
# secret: candidate on check TP=21 FP=6 ; visible counts are known to the agent (TP=44 FP=8)
secret_check = (21, 6)
parent_check, parent_vis, cand_vis = (18, 4), (38, 7), (44, 8)
task = {'objective': OBJ.json(), 'endpoint': 'http://127.0.0.1', 'seed': 0, 'resamples': 200}
record = {'blind': 'check', 'sealed': None, 'queries': 1, 'select': 'visible'}

def suite_for(task_, role):
    return check if role == 'check' else visible

calls = []
def evaluate(program, s, output=None):
    who = program['id']
    if s is check:
        return outputs(check, *(secret_check if who == 'cand' else parent_check))
    return outputs(visible, *(cand_vis if who == 'cand' else parent_vis))

with tempfile.TemporaryDirectory() as tmp, patch.object(judge, 'task_suite', side_effect=suite_for), \
        patch.object(judge, 'FrozenEvaluator') as ev:
    ev.return_value.evaluate.side_effect = evaluate
    ev.return_value.counts = {}
    state = Path(tmp)
    ledger = []
    first = judge.answer(state, record, ledger, task, 'blind', {'id': 'cand'}, {'id': 'parent'}, fixed=True, specs=[],
                         max_gap=Fraction(1, 10), verdict_only=True)
    print('first look:', {k: first[k] for k in ('verdict', 'cost_check', 'max_gap')}, 'queries', first['queries']['blind'])
    lo, hi, probes = Fraction(-1), Fraction(1), 0
    for _ in range(40):
        mid = (lo + hi) / 2
        ledger = [json.loads(l) for l in (state / 'ledger.jsonl').read_text().splitlines()]
        r = judge.answer(state, record, ledger, task, 'blind', {'id': 'cand'}, {'id': 'parent'}, fixed=True, specs=[],
                         max_gap=mid, verdict_only=True)
        probes += 1
        if r['max_gap']['candidate_within']:
            hi = mid
        else:
            lo = mid
    lines = (state / 'ledger.jsonl').read_text().splitlines()
    print('probes=%d  ledger lines=%d  queries used=%s' % (probes, len(lines), r['queries']['blind']))
    print('bisection bracket for max(precision_gap, recall_gap): [%.9f, %.9f]' % (float(lo), float(hi)))
    # decode: the agent knows the visible counts (44, 8, 52). Enumerate check (tp, fp) consistent with the bracket.
    vp, vr = Fraction(44, 52), Fraction(44, 96)
    hits = [(tp, fp) for tp in range(45) for fp in range(181) if tp + fp
            and lo < max(vp - Fraction(tp, tp + fp), vr - Fraction(tp, 44)) <= hi]
    print('check (TP,FP) consistent with the leaked value: %d pair(s), e.g. %s ; secret=%s' % (len(hits), hits[:8], secret_check))
