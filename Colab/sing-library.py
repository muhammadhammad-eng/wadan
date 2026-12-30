# Sends library songs to a running Wadan Live notebook and saves the MP3s into Songs.
# Usage (from the wadan folder): py Colab/sing-library.py "<Wadan Live link>" [song numbers, e.g. 1 2 3]
# Safe to stop and run again (even with a new link from the same Colab session):
# songs already sent are remembered in Colab/sing-state.json and are not sent twice.
import json, sys, time, pathlib, urllib.request, urllib.parse

root = pathlib.Path(__file__).resolve().parent.parent
state_file = pathlib.Path(__file__).with_name('sing-state.json')
link = urllib.parse.urlparse(sys.argv[1])
base, key = f'{link.scheme}://{link.netloc}', urllib.parse.parse_qs(link.query)['key'][0]
extra = [root / x for x in sys.argv[2:] if x.endswith('.json')]   # other song files, sung first
pick = {int(x) for x in sys.argv[2:] if not x.endswith('.json')}
state = json.loads(state_file.read_text()) if state_file.exists() else {}
if state.get('key') != key: state = {'key': key, 'jobs': {}}   # a new Colab session forgets old jobs

def call(path, data=None, timeout=60):
    # The free tunnel drops now and then: keep retrying for up to 10 minutes.
    for attempt in range(40):
        try:
            req = urllib.request.Request(base + path, data=json.dumps(data).encode() if data else None,
                                         headers={'X-Wadan-Key': key, 'Content-Type': 'application/json', 'User-Agent': 'wadan'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read() if path.startswith('/song/') else json.loads(r.read())
        except Exception as e:
            print('connection problem, retrying:', str(e)[:80], flush=True); time.sleep(15)
    raise SystemExit('Wadan Live is not answering. Check the Colab tab, then run this again (with the new link if it changed).')

def save(): state_file.write_text(json.dumps(state, ensure_ascii=False, indent=1))

print('Wadan Live:', call('/ping'), flush=True)
jobs = []
for f in extra + sorted((root / 'Projects').glob('Library [0-9][0-9] - *.json')):
    if f not in extra and pick and int(f.name[8:10]) not in pick: continue
    d = json.loads(f.read_text(encoding='utf-8'))
    out = root / 'Songs' / f"{d['title']} - Wadan voice.mp3"
    if out.exists(): print('already sung:', out.name); continue
    s = state['jobs'].setdefault(d['title'], {'id': None, 'ladder': [x for x in (min(d['seconds'], 240), 210, 180, 150) if x <= d['seconds']]})
    jobs.append((d, out, s))

# The T4 GPU runs out of memory on very long songs, so try shorter lengths until one fits.
def submit(d, s):
    seconds = s['ladder'].pop(0)
    s['id'] = call('/sing', dict(title=d['title'], lyrics=d['lyrics'], lang=d['lang'], prompt=d['prompt'],
                                 bpm=d['bpm'], seconds=seconds, seed=d.get('seed', 7427), voice=True))['id']
    save(); print('queued:', d['title'], seconds, 's', flush=True)
for d, out, s in jobs:
    if s['id']: print('already sent, waiting:', d['title'], flush=True)
    else: submit(d, s)

start = time.time()
while jobs:
    time.sleep(20)
    for job in list(jobs):
        d, out, s = job; title = d['title']
        st = call(f"/job/{s['id']}")
        if st['state'] == 'done':
            if st.get('name'): out = out.with_name(st['name'] + '.mp3')   # plain title when the Wadan voice step failed
            out.write_bytes(call(f"/song/{s['id']}", timeout=600))
            print(f'SAVED {out.name} ({st["message"]}) after {int(time.time()-start)//60} min', flush=True); jobs.remove(job)
        elif st['state'] == 'failed':
            if 'out of memory' in st['message'] and s['ladder']: print('too long for the GPU, retrying shorter:', title, flush=True); submit(d, s)
            else: print('FAILED', title, st['message'][:200], flush=True); jobs.remove(job)
    if jobs: print(time.strftime('%H:%M'), '·', len(jobs), 'left ·', title, '·', st['state'], flush=True)
print('All done.')
