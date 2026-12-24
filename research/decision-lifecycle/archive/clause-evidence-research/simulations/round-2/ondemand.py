"""Do on-demand calls keep every verdict? Loopback stub answers from the case itself and counts calls."""
import copy, http.server, json, random, sys, threading
from collections import Counter
from rpc import Engine, val
from v6d import *
import demo2
calls = Counter()
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers['Content-Length']))); calls[b['name']] += 1
        out = json.dumps({'hole': b['hole'], 'seam': b['seam']}).encode()
        self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(out))); self.end_headers(); self.wfile.write(out)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/obs'; p, r = demo2.policy(url), demo2.reading(url)
for n, e in r['effects'].items():
    fam = 'vlm' if n.startswith('zoom') else 'patch'
    for f in ('hole', 'seam'):
        p['inputs'][f'sim_{n}_{f}'] = {'type': 'Bool', 'family': fam}; e['binding']['request']['body'][f] = {'$expr': f'=inputs.sim_{n}_{f}'}
    e['binding']['request']['body']['name'] = n
r2 = copy.deepcopy(r); r2['late'] = ['zoom1', 'zoom2', 'zoom3']
led = lambda x: {m: {'hash': cone(p, x, m), 'state': 'auto'} for m in p['mechanisms']}
(v_all, _), (v_dem, _) = compile_v6(p, r, led(r)), compile_v6(p, r2, led(r2))
e = Engine(); rng = random.Random(int(sys.argv[1])); same = 0; N = int(sys.argv[2]); mix = Counter(); tot = {}
rows = []
for _ in range(N):
    q = rng.choice([(.6, .3, .1), (.3, .6, .1), (.1, .85, .05)]); c = {}
    for n, d in p['inputs'].items():
        c[n] = val('Integer', rng.randint(0, 5)) if d['type'] == 'Integer' else val('Bool', rng.random() < q[0] if n.startswith('sim_') else rng.choices([True, False, None], q)[0])
    rows.append(c)
def go(dsl):
    calls.clear(); out = []
    for c in rows:
        x = e.call('debugExecute', dsl=dsl, execution={'typed_inputs': c, 'allow_dispatch': True})
        if 'execution' not in x: print(json.dumps(x, ensure_ascii=False)[:900]); sys.exit(1)
        out.append(tuple(x['execution']['outputs'][f'output:{k}'].get('value') for k in ('verdict', 'next_action')))
    return out, dict(calls)
a, ca = go(v_all); b, cb = go(v_dem)
z = lambda c: sum(v for k, v in c.items() if k.startswith('zoom'))
print(f'cases {N}, same verdict and next action {sum(x == y for x, y in zip(a, b))}, verdicts {dict(Counter(x[0] for x in a))}, costly calls: always {z(ca)}, on demand {z(cb)} ({1 - z(cb)/z(ca):.0%} fewer)')
