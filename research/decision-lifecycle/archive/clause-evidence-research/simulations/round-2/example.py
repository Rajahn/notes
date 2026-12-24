import json
from rpc import Engine
from v6d import *
from demo2 import http
d = json.load(open(__import__('pathlib').Path(__file__).with_name('example.json'))); u = 'http://127.0.0.1:9/x'
d['reading']['effects'] = {**{f'zoom{i}': http(u, 'vision-a', crop=i) for i in (1, 2, 3)}, 'texture': http(u, 'patch-b')}
v5, st = compile_v6(d['policy'], d['reading'], {'hole': {'hash': cone(d['policy'], d['reading'], 'hole'), 'state': 'auto'}})
r = Engine().call('validateDsl', dsl=v5); print('example accepted by the engine:', r.get('valid'), r.get('diagnostics') or r.get('message') or '', st)
