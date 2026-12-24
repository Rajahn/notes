"""What one failed observer does today, and with the opt-in fallback in the patched scratch engine."""
import os, sys
from rpc import Engine, val
from v6d import *
import demo2
p, r = demo2.policy(), demo2.reading(); r['effects'] = {}
fam = {'zoom1': 'vlm', 'zoom2': 'vlm', 'zoom3': 'vlm', 'texture': 'patch'}
import json
t = json.dumps(r['readings'])
for n, f in fam.items():
    for k in ('hole', 'seam'): p['inputs'][f'{n}_{k}'] = {'type': 'Bool', 'family': f}; t = t.replace(f'effects.{n}.{k}', f'inputs.{n}_{k}')
r['readings'] = json.loads(t); L = {m: {'hash': cone(p, r, m), 'state': 'auto'} for m in p['mechanisms']}
e = Engine(); patched = 'patched' in sys.argv
v, _ = compile_v6(p, r, L, error_as_unknown=patched)
base = {n: (val('Integer', 0) if d['type'] == 'Integer' else val('Bool', None)) for n, d in p['inputs'].items()}
base.update({k: val('Bool', True) for k in ('texture_hole', 'paperShows', 'tagSeen', 'inWindow')}); base.update({k: val('Bool', False) for k in ('periodic', 'samePattern')})
for name, extra in (('all tools answered', {'zoom1_hole': val('Bool', True)}), ('one zoom reading failed', {'zoom1_hole': val('Bool', 'error')}), ('one zoom reading not taken', {})):
    o = e.call('debugExecute', dsl=v, execution={'typed_inputs': {**base, **extra}})['execution']['outputs']['output:verdict']
    print('patched ' if patched else 'today   ', name, '->', o['status'], o.get('value'), o.get('reasons'))
