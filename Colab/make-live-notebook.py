# Builds Wadan-Live.ipynb: a Colab notebook that sings for the Wadan website.
# Usage (from the wadan folder): py Colab/make-live-notebook.py
import json, pathlib

here = pathlib.Path(__file__).resolve().parent

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}

def code(text):
    return {"cell_type": "code", "metadata": {"cellView": "form"}, "execution_count": None,
            "outputs": [], "source": text.strip("\n").splitlines(True)}

cells = [
md("""
# Wadan · Live

Lets the Wadan website on your PC sing **new lyrics** in the **trained Wadan voice**.

1. **Runtime → Change runtime type → T4 GPU**, then **Runtime → Run all**. Allow Google Drive when asked.
2. After about 10 minutes the cell shows a **Wadan Live link**. Click **Copy link**.
3. In the Wadan website open **Studio → Sing with Wadan Live**, paste the link and click **Connect**.
4. Write lyrics and click **Sing now**. A full 4–5 minute song takes about 3–5 minutes and lands in your library.

Keep this tab open while you use it. The link is private (it has a secret key) and stops working when this session ends.
Every song is also saved in **Google Drive → Wadan-Library → Songs**.
"""),
code(r"""
#@title Start Wadan Live (keep this cell running)
import glob as _g, os as _os
KAGGLE=_os.path.isdir('/kaggle')   # the same notebook also runs on Kaggle (30 free GPU hours a week)
if not KAGGLE and not _g.glob('/content/Wadan.pth*'):
    from google.colab import drive; drive.mount('/content/drive')  # voice uploaded into this session: Drive not needed
import subprocess as sp, sys, pathlib, shutil, os, json, re, time, threading, queue, secrets, uuid, html
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from IPython.display import display, HTML

if not shutil.which('nvidia-smi'):
    raise SystemExit('No GPU in this session. Click Runtime → Change runtime type → T4 GPU → Save, then run this cell again. If no GPU is available, your free GPU time is used up: try again later.')
# Kaggle: big installs go to /tmp (the output folder is limited to 20 GB); the voice comes from an attached dataset.
BASE=pathlib.Path('/tmp/wadan' if KAGGLE else '/content');BASE.mkdir(parents=True,exist_ok=True)
MODEL_DIR=pathlib.Path('/content/drive/MyDrive/Wadan-Voice/model')
# Voice files can also be uploaded into this session (whole, or split as Wadan.pth.part00, part01…).
LOCAL=BASE/'model';LOCAL.mkdir(exist_ok=True)
FIND=[pathlib.Path('/content')] if not KAGGLE else [pathlib.Path(d) for d in _g.glob('/kaggle/input/**/',recursive=True)]
for n in ('Wadan.pth','Wadan.index'):
    for where in FIND:
        parts=sorted(where.glob(n+'.part*'))
        if parts and not (LOCAL/n).exists():
            with open(LOCAL/n,'wb') as f:
                for part in parts: f.write(part.read_bytes())
        if (where/n).exists() and not (LOCAL/n).exists():
            (shutil.copy if KAGGLE else shutil.move)(str(where/n),str(LOCAL/n))
# Kaggle: the voice comes from the private dataset attached to the notebook. Files imported by link can have
# generic names, so recognise them by content: Wadan.pth is a zip (starts with PK), Wadan.index is the other big file.
if KAGGLE:
    for f in pathlib.Path('/kaggle/input').rglob('*'):
        if not f.is_file() or f.stat().st_size<1_000_000: continue
        with open(f,'rb') as fh: zipped=fh.read(2)==b'PK'
        n='Wadan.pth' if zipped else 'Wadan.index'
        if not (LOCAL/n).exists(): shutil.copy(str(f),str(LOCAL/n))
    if not (LOCAL/'Wadan.pth').exists(): print('No Wadan voice found: attach the private wadan-voice dataset (Add Input).',flush=True)
if (LOCAL/'Wadan.pth').exists(): MODEL_DIR=LOCAL
SONGS=(pathlib.Path('/kaggle/working/songs') if KAGGLE else
       pathlib.Path('/content/drive/MyDrive/Wadan-Library/Songs') if os.path.ismount('/content/drive') else pathlib.Path('/content/songs'))
SONGS.mkdir(parents=True,exist_ok=True)
LIVE=BASE/'live';LIVE.mkdir(exist_ok=True)
ACE=BASE/'Wadan-ACE';APPLIO=BASE/'Applio'
os.environ['MPLBACKEND']='Agg'
ENV=dict(os.environ,ACESTEP_DTYPE='float32',MPLBACKEND='Agg',HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DISABLE_TELEMETRY='1')
def run(*args,**kw): sp.run(args,check=True,**kw)
def quiet(*args,**kw):
    r=sp.run(args,capture_output=True,text=True,**kw)
    if r.returncode: print(r.stdout[-2000:],r.stderr[-2000:]);raise RuntimeError('Failed: '+' '.join(map(str,args[:3])))

print('1/4 Installing ACE-Step (singing)…',flush=True)
if not shutil.which('uv'): run(sys.executable,'-m','pip','install','-q','uv')
if not ACE.exists(): run('git','clone','-q','--depth','1','https://github.com/ACE-Music/ACE-Step-1.5.git',str(ACE))
quiet('uv','sync','--python','3.11','--no-dev',cwd=ACE)
ACE_PY=str(ACE/'.venv/bin/python')

HAVE_VOICE=(MODEL_DIR/'Wadan.pth').exists() and (MODEL_DIR/'Wadan.index').exists()
if HAVE_VOICE:
    print('2/4 Installing Applio (Wadan voice)…',flush=True)
    if not APPLIO.exists():
        try: run('git','clone','-q','--depth','1','--branch','3.7.2','https://github.com/IAHispano/Applio.git',str(APPLIO))
        except Exception: run('git','clone','-q','--depth','1','https://github.com/IAHispano/Applio.git',str(APPLIO))
    APPLIO_PY=str(APPLIO/'.venv/bin/python')
    if not pathlib.Path(APPLIO_PY).exists():
        quiet('uv','venv','--python','3.12',str(APPLIO/'.venv'))
        quiet('uv','pip','install','--python',APPLIO_PY,'-r','requirements.txt',cwd=APPLIO)
    quiet(APPLIO_PY,'core.py','prerequisites',cwd=APPLIO,env=ENV)
else:
    print('2/4 No trained Wadan voice found in Google Drive → Wadan-Voice → model. Songs will use the raw ACE-Step voice.',flush=True)

# The singer: loads ACE-Step once, then sings one job per line of input.
WORKER=r'''
import json, sys, os, torch, pathlib
from acestep.handler import AceStepHandler
from acestep.inference import GenerationParams,GenerationConfig,generate_music
from acestep.llm_inference import LLMHandler
dit=AceStepHandler()
msg,ok=dit.initialize_service(project_root=os.getcwd(),config_path='acestep-v15-turbo',device='cuda',use_flash_attention=False,compile_model=False,offload_to_cpu=False)
if not ok: raise RuntimeError(msg)
if dit.dtype==torch.float16:
    dit.dtype=torch.float32
    for key,obj in list(vars(dit).items()):
        if isinstance(obj,torch.nn.Module): obj.float()
        if isinstance(obj,torch.Tensor) and obj.is_floating_point(): setattr(dit,key,obj.float())
llm=LLMHandler();torch.cuda.empty_cache()
print('@@'+json.dumps({'ready':True}),flush=True)
# Vocal separation (HDEMUCS) runs in this process so it shares the GPU with the singer.
import torchaudio,soundfile as sf
demucs=None
def separate(src,voc,inst):
    global demucs
    if demucs is None: demucs=torchaudio.pipelines.HDEMUCS_HIGH_MUSDB_PLUS.get_model().eval()
    dev='cuda'
    try: demucs.to(dev)
    except torch.cuda.OutOfMemoryError: torch.cuda.empty_cache();dev='cpu';demucs.to(dev)
    w,sr=sf.read(src,always_2d=True,dtype='float32');x=torch.from_numpy(w.T.copy())
    x=torchaudio.functional.resample(x,sr,44100).to(dev);x=x.expand(2,-1) if x.shape[0]==1 else x
    norm=x.mean(0).std().clamp_min(1e-6);xn=x/norm
    y=torch.zeros_like(xn);weights=torch.zeros_like(xn[0]);hop=44100*5
    with torch.inference_mode():
        for start in range(0,xn.shape[1],hop):
            part=xn[:,start:start+hop*2];n=part.size(1)
            if n<4410:break
            pred=demucs(part[None])[0,demucs.sources.index('vocals')]
            win=torch.hann_window(n,device=x.device).clamp_min(0.01)
            y[:,start:start+n]+=pred*win;weights[start:start+n]+=win
    y=y*norm/weights.clamp_min(0.01)
    sf.write(voc,y.mean(0).cpu().numpy(),44100);sf.write(inst,(x-y).T.cpu().numpy(),44100)
    demucs.to('cpu');del x,xn,y,weights;torch.cuda.empty_cache()
def place(dev):
    for key,obj in list(vars(dit).items()):
        if isinstance(obj,torch.nn.Module): obj.to(dev)
    torch.cuda.empty_cache()
for line in sys.stdin:
    j=json.loads(line);res={'id':j['id']}
    if j.get('op') in ('park','unpark'):
        try: place('cpu' if j['op']=='park' else 'cuda')
        except Exception as e: res['error']=str(e)[:300]
        print('@@'+json.dumps(res),flush=True);continue
    if j.get('op')=='separate':
        try: separate(j['src'],j['voc'],j['inst'])
        except Exception as e: res['error']=str(e)[:300]
        torch.cuda.empty_cache();print('@@'+json.dumps(res),flush=True);continue
    out=pathlib.Path(j['folder']);out.mkdir(parents=True,exist_ok=True)
    for seconds in [j['seconds']]+[s for s in (240,210,180,150) if s<j['seconds']]:
        try:
            params=GenerationParams(caption=j['prompt'],lyrics=j['lyrics'],vocal_language=j['lang'],bpm=j['bpm'],duration=seconds,inference_steps=8,thinking=False,use_cot_metas=False,use_cot_caption=False,use_cot_language=False)
            config=GenerationConfig(batch_size=1,use_random_seed=False,seeds=[j['seed']],audio_format='wav')
            r=generate_music(dit,llm,params,config,save_dir=str(out))
            wav=next(out.rglob('*.wav'),None)
            if r.success and wav: res=dict(res,wav=str(wav),seconds=seconds);break
            res=dict(res,error=str(r.error or 'No audio produced'))
            if 'out of memory' not in res['error'].lower(): break
        except torch.cuda.OutOfMemoryError:
            res=dict(res,error='Not enough GPU memory')
        except Exception as e:
            res=dict(res,error=str(e)[:300]);break
        torch.cuda.empty_cache()
    torch.cuda.empty_cache()
    print('@@'+json.dumps(res),flush=True)
'''
# Vocal separation (HDEMUCS, as in Wadan Studio). Falls back to the CPU if the GPU is full.
SEPARATE=r'''
import sys,json,torch,torchaudio,soundfile as sf
src,voc,inst=json.loads(sys.argv[1])
def go(dev):
    model=torchaudio.pipelines.HDEMUCS_HIGH_MUSDB_PLUS.get_model().to(dev).eval()
    w,sr=sf.read(src,always_2d=True,dtype='float32');x=torch.from_numpy(w.T.copy())
    x=torchaudio.functional.resample(x,sr,44100).to(dev);x=x.expand(2,-1) if x.shape[0]==1 else x
    norm=x.mean(0).std().clamp_min(1e-6);xn=x/norm
    y=torch.zeros_like(xn);weights=torch.zeros_like(xn[0]);hop=44100*5
    with torch.inference_mode():
        for start in range(0,xn.shape[1],hop):
            part=xn[:,start:start+hop*2];n=part.size(1)
            if n<4410:break
            pred=model(part[None])[0,model.sources.index('vocals')]
            win=torch.hann_window(n,device=x.device).clamp_min(0.01)
            y[:,start:start+n]+=pred*win;weights[start:start+n]+=win
    y=y*norm/weights.clamp_min(0.01)
    sf.write(voc,y.mean(0).cpu().numpy(),44100);sf.write(inst,(x-y).T.cpu().numpy(),44100)
try: go('cuda')
except torch.cuda.OutOfMemoryError:
    torch.cuda.empty_cache();go('cpu')
'''

print('3/4 Loading the singer (about 1–2 minutes)…',flush=True)
# The singer (ACE-Step) and the Wadan voice (Applio) do not both fit in the T4's memory.
# So songs are sung first; when no more songs are waiting to be sung, the singer is
# unloaded, every waiting song is re-sung in the Wadan voice, and the singer loads again.
worker=None
def start_worker():
    global worker
    worker=sp.Popen([ACE_PY,'-u','-c',WORKER],cwd=ACE,env=ENV,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,bufsize=1)
    worker_reply()
def stop_worker():
    global worker
    if worker and worker.poll() is None:
        try: worker.stdin.close()
        except Exception: pass
        try: worker.wait(60)
        except Exception: worker.kill()
    worker=None
def ask(**job):
    if worker is None or worker.poll() is not None: start_worker()
    worker.stdin.write(json.dumps(job)+'\n');worker.stdin.flush()
    return worker_reply()
def worker_reply():
    for line in worker.stdout:
        if line.startswith('@@'): return json.loads(line[2:])
    raise RuntimeError('The singer stopped unexpectedly.')
start_worker()

JOBS={};Q=queue.Queue();LOCK=threading.Lock();VOICE=[]
def safe(t): return re.sub(r'[\\/:*?"<>|\x00-\x1f]+',' ',t).strip()[:90] or 'Song'
def unique(folder,stem,ext):
    p=folder/(stem+ext);i=2
    while p.exists(): p=folder/(f'{stem} ({i}){ext}');i+=1
    return p
def setj(jid,**kw):
    with LOCK: JOBS[jid].update(kw)
def finish(jid,mp3,name,note):
    try: shutil.copy(mp3,unique(SONGS,safe(name),'.mp3'))
    except Exception as e: note+=' (not copied to Drive: '+str(e)[:80]+')'
    setj(jid,state='done',message='Ready'+note,name=name,file=str(mp3),finished=time.time())
def raw(jid,wav,note):
    j=JOBS[jid];mp3=LIVE/jid/'song.mp3'
    quiet('ffmpeg','-v','error','-y','-i',str(wav),'-b:a','192k','-metadata','title='+j['title'],'-metadata','artist=Wadan',str(mp3))
    finish(jid,mp3,j['title'],note)
def process(jid):
    j=JOBS[jid];folder=LIVE/jid
    setj(jid,state='singing',message='Singing the song',started=time.time())
    r=ask(id=jid,folder=str(folder/'render'),prompt=j['prompt'],lyrics=j['lyrics'],lang=j['lang'],bpm=j['bpm'],seconds=j['seconds'],seed=j['seed'])
    if 'error' in r: raise RuntimeError(r['error'])
    wav=pathlib.Path(r['wav']);note='' if r['seconds']==j['seconds'] else f" (made {r['seconds']} s: the GPU could not fit {j['seconds']} s)"
    if not (j['voice'] and HAVE_VOICE): return raw(jid,wav,note)
    setj(jid,state='separating',message='Separating the vocals')
    s_=ask(id=jid,op='separate',src=str(wav),voc=str(folder/'vocals.wav'),inst=str(folder/'backing.wav'))
    if 'error' in s_: return raw(jid,wav,note+' (Wadan voice failed, so this is the raw voice: separation '+s_['error'][:100]+')')
    setj(jid,state='voice-wait',message='Sung. Waiting for the Wadan voice (it runs after the songs still being sung)',wav=str(wav),note=note)
    with LOCK: VOICE.append(jid)
def voice_all():
    with LOCK: todo=VOICE[:];VOICE.clear()
    if not todo: return
    stop_worker();time.sleep(3)
    for jid in todo:
        j=JOBS[jid];folder=LIVE/jid;c=folder/'converted.wav';mp3=folder/'song.mp3'
        setj(jid,state='voice',message='Re-singing in the Wadan voice')
        try:
            quiet(APPLIO_PY,'core.py','infer','--input-path',str(folder/'vocals.wav'),'--output-path',str(c),'--pth-path',str(MODEL_DIR/'Wadan.pth'),'--index-path',str(MODEL_DIR/'Wadan.index'),
                  '--pitch','0','--index-rate','0.5','--f0-method','rmvpe','--embedder-model','contentvec','--protect','0.33',cwd=APPLIO,env=ENV)
            quiet('ffmpeg','-v','error','-y','-i',str(folder/'backing.wav'),'-i',str(c),'-filter_complex','[0:a][1:a]amix=inputs=2:normalize=0[a]','-map','[a]','-b:a','192k',
                  '-metadata','title='+j['title'],'-metadata','artist=Wadan',str(mp3))
            finish(jid,mp3,j['title']+' - Wadan voice',j.get('note',''))
        except Exception as e:
            raw(jid,j['wav'],j.get('note','')+' (Wadan voice failed, so this is the raw voice: '+str(e)[:120]+')')
def runner():
    while True:
        try: jid=Q.get(timeout=3)
        except queue.Empty:
            try: voice_all()
            except Exception as e: print('Wadan voice step failed:',e,flush=True)
            continue
        try: process(jid)
        except Exception as e: setj(jid,state='failed',message=str(e)[:400])
threading.Thread(target=runner,daemon=True).start()

KEY=secrets.token_urlsafe(16)
LANG_NAME={'hi':'Hindi','ur':'Hindi','pa':'Punjabi','en':'English'}
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def cors(self):
        self.send_header('Access-Control-Allow-Origin','*');self.send_header('Access-Control-Allow-Headers','Content-Type, X-Wadan-Key')
        self.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS')
    def reply(self,code,obj=None,body=None,ctype='application/json'):
        data=body if body is not None else json.dumps(obj).encode()
        self.send_response(code);self.cors();self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def ok_key(self):
        if secrets.compare_digest(self.headers.get('X-Wadan-Key',''),KEY): return True
        self.reply(403,{'error':'Wrong or old Wadan Live link. Copy the link again from Colab.'});return False
    def do_OPTIONS(self):
        self.send_response(204);self.cors();self.end_headers()
    def do_GET(self):
        if not self.ok_key(): return
        if self.path=='/ping':
            with LOCK: waiting=sum(1 for j in JOBS.values() if j['state'] not in ('done','failed'))
            return self.reply(200,{'ok':True,'voice':HAVE_VOICE,'waiting':waiting})
        m=re.fullmatch(r'/job/([0-9a-f]{32})',self.path)
        if m and m[1] in JOBS:
            with LOCK:
                j=dict(JOBS[m[1]]);ahead=sum(1 for k,x in JOBS.items() if x['state']=='queued' and x['created']<j['created'])
            return self.reply(200,{k:j.get(k) for k in ('state','message','name','seconds')}|{'ahead':ahead,'elapsed':round(time.time()-(j.get('started') or j['created']))})
        m=re.fullmatch(r'/song/([0-9a-f]{32})',self.path)
        if m and m[1] in JOBS and JOBS[m[1]]['state']=='done':
            return self.reply(200,body=pathlib.Path(JOBS[m[1]]['file']).read_bytes(),ctype='audio/mpeg')
        self.reply(404,{'error':'Not found'})
    def do_POST(self):
        if not self.ok_key(): return
        if self.path!='/sing': return self.reply(404,{'error':'Not found'})
        try:
            d=json.loads(self.rfile.read(min(int(self.headers.get('Content-Length','0')),200000)))
            lyrics=str(d['lyrics']).strip();title=safe(str(d.get('title') or 'New song'));lang=str(d.get('lang','hi'))
            if lang not in LANG_NAME: lang='hi'
            if len([l for l in lyrics.splitlines() if l.strip() and not l.strip().startswith('[')])<2: raise ValueError('Add at least two lines of lyrics.')
            job=dict(title=title,lyrics=lyrics[:8000],lang='hi' if re.search('[\u0900-\u097f]',lyrics) else lang,
                     prompt=LANG_NAME[lang]+' lyrics sung clearly by a solo male vocalist. '+str(d.get('prompt',''))[:600],
                     bpm=max(40,min(200,int(float(d.get('bpm',80))))),seconds=max(25,min(300,int(float(d.get('seconds',240))))),
                     seed=int(d.get('seed',7427)),voice=bool(d.get('voice',True)),state='queued',message='Waiting for the singer',created=time.time())
        except Exception as e:
            return self.reply(400,{'error':str(e)[:200]})
        jid=uuid.uuid4().hex
        with LOCK: JOBS[jid]=job
        Q.put(jid);self.reply(200,{'id':jid,'voice':job['voice'] and HAVE_VOICE})
server=ThreadingHTTPServer(('127.0.0.1',8765),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()

print('4/4 Opening the private link…',flush=True)
if not shutil.which('ssh'): sp.run('apt-get -qq update && apt-get -qq install -y openssh-client',shell=True)
# Pinggy is much faster for downloading songs but its free links last 60 minutes; localhost.run is the backup.
PG=str(BASE/'pg.log');LOG=str(BASE/'lhr.log');open(PG,'w').close();open(LOG,'w').close()
sp.Popen(['bash','-c',f"ssh -p 443 -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -R0:localhost:8765 a.pinggy.io > {PG} 2>&1"])
LOOP=f"while true; do ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=20 -o ServerAliveCountMax=3 -R 80:localhost:8765 nokey@localhost.run >> {LOG} 2>&1; sleep 3; done"
tunnel=sp.Popen(['bash','-c',LOOP])
URL=None;t0=time.time()
while time.time()-t0<90 and not URL:
    time.sleep(2)
    m=re.findall(r'https://[a-z0-9.-]+\.(?:free\.pinggy\.net|pinggy\.link)',open(PG).read()) or re.findall(r'https://[a-z0-9.-]+\.lhr\.life',open(LOG).read())
    if m and (time.time()-t0>12 or 'pinggy' in m[-1]): URL=m[-1]
if not URL: raise RuntimeError('Could not open the private link. Run this cell again.')
LINK=URL+'/?key='+KEY
display(HTML(f'''<div style="font:16px system-ui;padding:16px;border:2px solid #fac184;border-radius:12px;max-width:760px">
<b style="font-size:20px">Wadan Live is ready</b> · Wadan voice: {"on" if HAVE_VOICE else "not found (raw voice)"}<br><br>
Paste this link in the Wadan website → Studio → <b>Sing with Wadan Live</b> → Connect:<br>
<input id=wl value="{html.escape(LINK)}" readonly style="width:100%;font:14px monospace;padding:8px;margin:8px 0">
<button onclick="navigator.clipboard.writeText(document.getElementById('wl').value);this.textContent='Copied'" style="font-size:15px;padding:8px 16px">Copy link</button>
<p>Keep this tab open. Songs are also saved in {'the notebook output folder (songs)' if KAGGLE else 'Google Drive → Wadan-Library → Songs'}.</p></div>'''))

# Keep the session busy and show what the website asks for.
seen={}
while True:
    with LOCK: snap={k:(v['state'],v['title'],v.get('message','')) for k,v in JOBS.items()}
    for k,s in snap.items():
        if seen.get(k)!=s[0]:
            seen[k]=s[0];print(time.strftime('%H:%M'),'·',s[1],'·',s[0],'·',s[2],flush=True)
    time.sleep(5)
"""),
]

nb = {"nbformat": 4, "nbformat_minor": 0,
      "metadata": {"colab": {"name": "Wadan-Live.ipynb", "provenance": []},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"},
                   "accelerator": "GPU"},
      "cells": cells}
out = here / 'Wadan-Live.ipynb'
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding='utf-8')
print('Wrote', out)
