"""Deploy ./site to Cloudflare Pages project `elyaweb-studio` (free plan).
Files are stored in Workers KV under content-hash keys (only new/changed files are uploaded),
and a tiny Pages _worker.js serves them with the right headers.
Auth: the Cloudflare API token is injected by the session's network proxy (never stored here).
Usage: CF_ACCOUNT=<account id> python3 tools/deploy.py               -> a review copy (branch "preview"); the live site is not touched
       CF_ACCOUNT=<account id> python3 tools/deploy.py --production  -> replaces the live site (only after the owner approves)"""
import os, sys, json, hashlib, base64, mimetypes, subprocess, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; SITE = R/'site'
ACC = os.environ['CF_ACCOUNT']; PROJ = 'elyaweb-studio'; NS_TITLE = 'elyaweb-site-files'
BRANCH = 'main' if '--production' in sys.argv else 'preview'
API = f'https://api.cloudflare.com/client/v4/accounts/{ACC}'
def call(method, url, data=None, ctype='application/json', form=None):
    cmd = ['curl', '-sS', '-X', method, url]
    if form: 
        for f in form: cmd += ['-F', f]
    elif data is not None:
        cmd += ['-H', f'content-type: {ctype}', '--data-binary', '@-']
    out = subprocess.run(cmd, input=(data if isinstance(data, bytes) else (data or '').encode()), capture_output=True).stdout
    j = json.loads(out)
    if not j.get('success', True): sys.exit(f'API error {url}: {j.get("errors")}')
    return j
# 1. KV namespace
nss = call('GET', f'{API}/storage/kv/namespaces?per_page=100')['result']
ns = next((n['id'] for n in nss if n['title'] == NS_TITLE), None) or call('POST', f'{API}/storage/kv/namespaces', json.dumps({'title': NS_TITLE}))['result']['id']
# 2. manifest + upload missing blobs
man = {}; blobs = {}
for p in sorted(SITE.rglob('*')):
    if p.is_file() and p.name != '_headers':
        b = p.read_bytes(); h = hashlib.sha256(b).hexdigest()[:40]
        man['/' + p.relative_to(SITE).as_posix()] = h; blobs[h] = b
have = set(); cur = ''
while True:
    j = call('GET', f'{API}/storage/kv/namespaces/{ns}/keys?limit=1000' + (f'&cursor={cur}' if cur else ''))
    have |= {k['name'] for k in j['result']}; cur = j.get('result_info', {}).get('cursor')
    if not cur: break
todo = [h for h in blobs if h not in have]; print(f'{len(man)} files, {len(todo)} new blobs to upload')
batch = []; size = 0
def flush():
    global batch, size
    if batch: call('PUT', f'{API}/storage/kv/namespaces/{ns}/bulk', json.dumps(batch)); print('  uploaded', len(batch))
    batch = []; size = 0
for h in todo:
    v = base64.b64encode(blobs[h]).decode(); batch.append({'key': h, 'value': v, 'base64': True}); size += len(v)
    if size > 40_000_000 or len(batch) >= 5000: flush()
flush()
# 3. worker
types = {'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.svg':'image/svg+xml','.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2','.webmanifest':'application/manifest+json','.xml':'application/xml','.txt':'text/plain; charset=utf-8','.json':'application/json','.mp4':'video/mp4','.zip':'application/zip','.ico':'image/x-icon'}
worker = (R/'tools/worker.template.js').read_text().replace('__MANIFEST__', json.dumps(man)).replace('__TYPES__', json.dumps(types))
w = R/'tools/.build/_worker.js'; w.parent.mkdir(exist_ok=True); w.write_text(worker)
# 4. bind KV to the project, then deploy
call('PATCH', f'{API}/pages/projects/{PROJ}', json.dumps({'deployment_configs': {'production': {'kv_namespaces': {'SITE': {'namespace_id': ns}}, 'compatibility_date': '2026-12-01'}, 'preview': {'kv_namespaces': {'SITE': {'namespace_id': ns}}, 'compatibility_date': '2026-12-01'}}}))
mf = R/'tools/.build/manifest.json'; mf.write_text('{}')
d = call('POST', f'{API}/pages/projects/{PROJ}/deployments', form=[f'manifest=<{mf}', f'branch={BRANCH}', f'_worker.js=@{w};type=application/javascript'])['result']
print('deployed', BRANCH, d['id'], d['url'], d.get('aliases'))
