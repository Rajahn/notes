"""Shared helpers for the A3 audit scripts. Imports the repository read-only (no bytecode written)."""
import sys, os
sys.dont_write_bytecode = True
REPO = str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
from cli.iteration import ablate, dossier, combine, choose  # noqa: E402
from cli.iteration.objective import Objective, classify       # noqa: E402

OBJ21 = Objective({'output': 'v', 'positive': ['POS'], 'costs': {'false_positive': 2, 'false_negative': 1}})


def row(cid, expected_pos, status='resolved', predicted_pos=False, group=None, obj=OBJ21):
    case = {'case': cid, 'expected': {'v': 'POS' if expected_pos else 'NEG'}}
    if group is not None:
        case['provenance'] = {'group_id': group}
    value = ('POS' if predicted_pos else 'NEG') if status == 'resolved' else None
    return classify(case, {'status': status, 'value': value}, obj)


def rows_from_union(cases, union):
    """cases: dict cid -> expected_pos; union: set of cids predicted positive."""
    return [row(c, e, predicted_pos=c in union) for c, e in cases.items()]
