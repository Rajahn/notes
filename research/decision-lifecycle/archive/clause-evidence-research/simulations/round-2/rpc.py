"""Minimal loopback client for the compiled engine (execution-rpc/2)."""
import json, subprocess, os, time, urllib.request, urllib.error, atexit

JAR = os.environ['ENGINE_JAR']  # engine/tools/target/engine-tools-*-all.jar, built from this repository

class Engine:
    def __init__(self):
        self.p = subprocess.Popen(['java', '-cp', JAR, 'dsl.tools.LiveServer', '0'],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        atexit.register(self.close)
        line = self.p.stdout.readline().strip()
        self.url = line.split()[-1].rstrip('/')
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def close(self):
        if self.p.poll() is None:
            self.p.terminate()

    def call(self, op, **body):
        body.setdefault('protocol', 'execution-rpc/2')
        req = urllib.request.Request(f'{self.url}/v1/{op}', json.dumps(body).encode(),
                                     {'Content-Type': 'application/json'})
        try:
            with self.opener.open(req, timeout=120) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            return {'http': e.code, **json.loads(e.read())}

def val(t, v):
    """True/False/int -> known, None -> unknown, 'absent'/'error' -> those states."""
    if v is None: return {'type': t, 'state': 'unknown', 'reasons': ['not_sure']}
    if v == 'absent': return {'type': t, 'state': 'absent', 'reasons': ['missing']}
    if v == 'error': return {'type': t, 'state': 'error', 'reasons': ['tool_failed']}
    return {'type': t, 'state': 'known', 'value': v}
