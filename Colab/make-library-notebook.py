# Builds Wadan-Library-Maker.ipynb from Projects/Library NN - Title.json.
# Usage (from the wadan folder): py Colab/make-library-notebook.py
import json, pathlib, re

here = pathlib.Path(__file__).resolve().parent
root = here.parent
songs = []
for f in sorted((root / 'Projects').glob('Library [0-9][0-9] - *.json')):
    d = json.loads(f.read_text(encoding='utf-8'))
    songs.append(dict(n=int(f.name[8:10]), title=d['title'], style=d['style'], bpm=int(d['bpm']),
                      seconds=int(d['seconds']), seed=int(d.get('seed', 7427)), lyrics=d['lyrics'], prompt=d['prompt']))
if not songs:
    raise SystemExit('No Projects/Library NN - Title.json files found')

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}

def code(text):
    return {"cell_type": "code", "metadata": {"cellView": "form"}, "execution_count": None,
            "outputs": [], "source": text.strip("\n").splitlines(True)}

songs_py = "SONGS = " + json.dumps(songs, ensure_ascii=False, indent=1)

cells = [
md("""
# Wadan · Library Maker

Sings **full-length songs (4–5 minutes)** for your Wadan library. Nothing is installed on your PC.

1. **Cell 1** sets up ACE-Step (same as Wadan Studio). Run it once per session.
2. **Cell 2** sings the library songs and saves each as an MP3 in **Google Drive → Wadan-Library → Songs**.
3. **Cell 3** (after you've trained the voice with Wadan-Voice-Trainer) re-sings every song in the trained Wadan voice.
4. **Cell 4** downloads all the MP3s as one zip. Unzip it into `Desktop\\wadan\\Songs`, then click **Refresh** in Wadan.
5. **Cell 5** sings your own new lyrics as a full song.

**Runtime → Change runtime type → T4 GPU** first. Each 5-minute song takes roughly 3–6 minutes to sing.
Finished songs are skipped, so if Colab disconnects, run cell 1 again, then the cell you were on.
"""),
code(r"""
#@title 1 · Set up ACE-Step and Google Drive (run once per session)
from google.colab import drive
drive.mount('/content/drive')
import subprocess as sp, sys, pathlib, shutil, os, json, re
from IPython.display import display, Audio, HTML
root=pathlib.Path('/content/Wadan-ACE')
work=pathlib.Path('/content/drive/MyDrive/Wadan-Library'); work.mkdir(parents=True,exist_ok=True)
SONGS_DIR=work/'Songs'; SONGS_DIR.mkdir(exist_ok=True)
def run(*args, **kw):
    sp.run(args,check=True,**kw)
def stream(args, stdin=None, **kw):
    p=sp.Popen(args,stdin=sp.PIPE if stdin is not None else None,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,bufsize=1,**kw)
    if stdin is not None:
        p.stdin.write(stdin);p.stdin.close()
    for line in p.stdout: print(line,end='',flush=True)
    if p.wait(): raise RuntimeError('Stopped with exit code '+str(p.returncode))
ACE_ENV=dict(os.environ,ACESTEP_DTYPE='float32',MPLBACKEND='Agg',HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DISABLE_TELEMETRY='1')
if not shutil.which('nvidia-smi'):
    raise SystemExit('No GPU in this session. Click Runtime → Change runtime type → T4 GPU → Save, then run this cell again. If T4 is greyed out or Colab says GPU limits are reached, try again later (free GPU time resets after about a day).')
run('nvidia-smi','--query-gpu=name,memory.total','--format=csv')
if not shutil.which('uv'):
    run(sys.executable,'-m','pip','install','-q','uv')
if not root.exists():
    run('git','clone','--depth','1','https://github.com/ACE-Music/ACE-Step-1.5.git',str(root))
run('uv','sync','--python','3.11','--no-dev',cwd=root)

# Loads the model once for the whole batch. If a long song runs out of GPU memory, it retries shorter.
ENGINE=r'''
import json, sys, os, torch, pathlib
from acestep.handler import AceStepHandler
from acestep.inference import GenerationParams,GenerationConfig,generate_music
from acestep.llm_inference import LLMHandler
jobs=[j for j in json.load(sys.stdin) if not any(pathlib.Path(j['folder']).rglob('*.wav'))]
print('To sing:',len(jobs),flush=True)
if jobs:
    dit=AceStepHandler()
    msg,ok=dit.initialize_service(project_root=os.getcwd(),config_path='acestep-v15-turbo',device='cuda',use_flash_attention=False,compile_model=False,offload_to_cpu=False)
    if not ok: raise RuntimeError(msg)
    if dit.dtype==torch.float16:
        dit.dtype=torch.float32
        for key,obj in list(vars(dit).items()):
            if isinstance(obj,torch.nn.Module): obj.float()
            if isinstance(obj,torch.Tensor) and obj.is_floating_point(): setattr(dit,key,obj.float())
        torch.cuda.empty_cache()
    llm=LLMHandler()
for j in jobs:
    out=pathlib.Path(j['folder']);out.mkdir(parents=True,exist_ok=True)
    for seconds in [j['seconds']]+[s for s in (240,180) if s<j['seconds']]:
        try:
            params=GenerationParams(caption=j['prompt'],lyrics=j['lyrics'],vocal_language=j['lang'],bpm=j['bpm'],duration=seconds,inference_steps=8,thinking=False,use_cot_metas=False,use_cot_caption=False,use_cot_language=False)
            config=GenerationConfig(batch_size=1,use_random_seed=False,seeds=[j['seed']],audio_format='wav')
            r=generate_music(dit,llm,params,config,save_dir=str(out))
            print(('Sang ' if r.success else 'FAILED ')+j['name']+' · '+str(seconds)+' s'+('' if r.success else ' · '+str(r.error)),flush=True)
            break
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            print('Not enough GPU memory for',seconds,'s of',j['name'],'- trying shorter',flush=True)
'''
def render(jobs):
    stream([str(root/'.venv/bin/python'),'-u','-c',ENGINE],stdin=json.dumps(jobs),cwd=root,env=ACE_ENV)

SEPARATE=r'''
import sys,json,torch,torchaudio,soundfile as sf
from pathlib import Path
model=torchaudio.pipelines.HDEMUCS_HIGH_MUSDB_PLUS.get_model().cuda().eval()
for src,voc,inst in json.loads(sys.argv[1]):
    if Path(voc).exists(): continue
    w,sr=sf.read(src,always_2d=True,dtype='float32');x=torch.from_numpy(w.T.copy())
    x=torchaudio.functional.resample(x,sr,44100).cuda();x=x.expand(2,-1) if x.shape[0]==1 else x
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
    Path(voc).parent.mkdir(parents=True,exist_ok=True);Path(inst).parent.mkdir(parents=True,exist_ok=True)
    sf.write(voc,y.mean(0).cpu().numpy(),44100)
    sf.write(inst,(x-y).T.cpu().numpy(),44100)
    print('Separated',Path(src).parent.name,flush=True)
'''
def separate(triples):
    stream([str(root/'.venv/bin/python'),'-c',SEPARATE,json.dumps([[str(a),str(b),str(c)] for a,b,c in triples])],env=ACE_ENV)
def first_wav(folder):
    return next(pathlib.Path(folder).rglob('*.wav'),None)
def safe(title):
    return re.sub(r'[\\/:*?"<>|]+','',title).strip()
def to_mp3(wav,mp3,title):
    run('ffmpeg','-v','error','-y','-i',str(wav),'-b:a','192k','-metadata','title='+title,'-metadata','artist=Wadan',str(mp3))

# Same prompt rules as Wadan Studio (buildPrompt in Wadan.html).
SONG_TYPE={'hi':'Hindi film song','ur':'Hindi film song','pa':'Punjabi song','en':'English song'}
DICTION={'hi':'native Hindi Urdu diction','ur':'native Hindi Urdu diction','pa':'native Punjabi diction','en':'clear English diction'}
ARRANGEMENT={'Hindustani ghazal':'gentle acoustic guitar and tabla, romantic ghazal','Romantic Sufi pop':'romantic Sufi pop, bansuri, guitar, tabla and soft strings','Acoustic romance':'acoustic romantic ballad, nylon guitar, soft piano and cello','Sufi ballad':'Sufi ballad, harmonium, tabla, sarangi and handclaps','Cinematic pop':'cinematic Bollywood pop, piano, strings and live drums'}
LANG_NAME={'hi':'Hindi','ur':'Hindi','pa':'Punjabi','en':'English'}
def build_prompt(lang,style,bpm):
    return SONG_TYPE[lang]+', soulful Indian male playback singer, '+DICTION[lang]+', clear lead vocals, '+ARRANGEMENT[style]+', '+str(bpm)+' bpm'
def job(name,folder,lang,style,bpm,seconds,lyrics,seed=7427,prompt=None):
    return dict(name=name,folder=str(folder),lang='hi' if lang=='ur' else lang,bpm=int(bpm),seconds=int(seconds),seed=int(seed),lyrics=lyrics,
                prompt=LANG_NAME[lang]+' lyrics sung clearly by a solo male vocalist. '+(prompt or build_prompt(lang,style,bpm)))
print('Ready. Your songs are saved in Google Drive → Wadan-Library → Songs')
"""),
code(r"""
#@title 2 · Sing the library songs (roughly 3–6 minutes per song)
which = 'all' #@param {type:'string'}
#@markdown `which`: `all`, or song numbers such as `1, 4, 11` to sing only those.
""" + songs_py + r"""
pick={int(x) for x in which.replace(',',' ').split() if x.isdigit()}
chosen=[s for s in SONGS if which.strip().lower()=='all' or s['n'] in pick]
jobs=[job('%02d %s'%(s['n'],s['title']),work/'raw'/('%02d'%s['n']),'hi',s['style'],s['bpm'],s['seconds'],s['lyrics'],s['seed'],s['prompt']) for s in chosen]
render(jobs)
for s,j in zip(chosen,jobs):
    wav=first_wav(j['folder']);mp3=SONGS_DIR/(safe(s['title'])+'.mp3')
    if not wav: print('Not sung:',s['title']);continue
    if not mp3.exists(): to_mp3(wav,mp3,s['title'])
    import soundfile as sf
    print('%02d · %s · %s · %d:%02d'%(s['n'],s['title'],s['style'],*divmod(int(sf.info(str(wav)).duration),60)))
    display(Audio(filename=str(mp3)))
"""),
code(r"""
#@title 3 · Re-sing every song in the trained Wadan voice (after Wadan-Voice-Trainer)
#@markdown Needs `Wadan.pth` and `Wadan.index` in Google Drive → Wadan-Voice → model. Makes `Title - Wadan voice.mp3` next to each song.
pitch = 0 #@param {type:'integer'}
index_rate = 0.5 #@param {type:'number'}
model_dir=pathlib.Path('/content/drive/MyDrive/Wadan-Voice/model')
pth,index=model_dir/'Wadan.pth',model_dir/'Wadan.index'
if not pth.exists() or not index.exists():
    raise SystemExit('No trained Wadan voice yet. Run Wadan-Voice-Trainer first (it saves to Google Drive → Wadan-Voice → model).')
APPLIO=pathlib.Path('/content/Applio')
if not APPLIO.exists():
    try: run('git','clone','--depth','1','--branch','3.7.2','https://github.com/IAHispano/Applio.git',str(APPLIO))
    except Exception: run('git','clone','--depth','1','https://github.com/IAHispano/Applio.git',str(APPLIO))
PY=str(APPLIO/'.venv/bin/python')
if not pathlib.Path(PY).exists():
    run('uv','venv','--python','3.12',str(APPLIO/'.venv'))
    stream(['uv','pip','install','--python',PY,'-r','requirements.txt'],cwd=APPLIO)
    stream([PY,'core.py','prerequisites'],cwd=APPLIO)
tmp=work/'voice';tmp.mkdir(exist_ok=True)
for folder in sorted(p for p in (work/'raw').iterdir() if p.is_dir()):
    wav=first_wav(folder)
    if not wav: continue
    title=json.load(open(folder/'title.json'))['title'] if (folder/'title.json').exists() else next((s['title'] for s in SONGS if '%02d'%s['n']==folder.name),folder.name)
    final=SONGS_DIR/(safe(title)+' - Wadan voice.mp3')
    if final.exists(): continue
    v,b,c=tmp/(folder.name+'-vocals.wav'),tmp/(folder.name+'-backing.wav'),tmp/(folder.name+'-converted.wav')
    os.environ['MPLBACKEND']='Agg'  # Applio crashes with Colab's inline plot backend
    separate([(wav,v,b)])
    stream([PY,'core.py','infer','--input-path',str(v),'--output-path',str(c),'--pth-path',str(pth),'--index-path',str(index),
            '--pitch',str(pitch),'--index-rate',str(index_rate),'--f0-method','rmvpe','--embedder-model','contentvec','--protect','0.33'],cwd=APPLIO)
    run('ffmpeg','-v','error','-y','-i',str(b),'-i',str(c),'-filter_complex','[0:a][1:a]amix=inputs=2:normalize=0[a]','-map','[a]',
        '-b:a','192k','-metadata','title='+title+' (Wadan voice)','-metadata','artist=Wadan',str(final))
    print('Wadan voice ·',title);display(Audio(filename=str(final)))
"""),
code(r"""
#@title 4 · Download all songs to your PC (one zip)
#@markdown Unzip into `Desktop\wadan\Songs`, then click **Refresh** in Wadan. Songs stay in Google Drive too.
from google.colab import files
mp3s=sorted(SONGS_DIR.glob('*.mp3'))
print(len(mp3s),'songs ·',round(sum(p.stat().st_size for p in mp3s)/1e6),'MB')
zipfile_=shutil.make_archive('/content/Wadan-Songs','zip',SONGS_DIR)
files.download(zipfile_)
"""),
code(r"""
#@title 5 · Sing your own lyrics as a full song
title = 'My New Song' #@param {type:'string'}
style = 'Hindustani ghazal' #@param ['Hindustani ghazal','Romantic Sufi pop','Acoustic romance','Sufi ballad','Cinematic pop']
language = 'hi' #@param ['hi','ur','pa','en']
bpm = 80 #@param {type:'integer'}
minutes = 4.5 #@param {type:'slider',min:1,max:5,step:0.5}
#@markdown Paste your lyrics between the triple quotes below. Devanagari works best (Wadan's **Copy for Colab** converts Urdu and Roman Urdu for you).
#@markdown For a 4–5 minute song use about 25–35 lines with `[Verse]`, `[Chorus]`, `[Bridge]` and `[Outro]` labels, and repeat the chorus.
LYRICS = '''
[Verse]

[Chorus]

'''
if len([l for l in LYRICS.splitlines() if l.strip() and not l.strip().startswith('[')])<4:
    raise SystemExit('Paste your lyrics into LYRICS first.')
folder=work/'raw'/('own-'+re.sub(r'\W+','-',title).strip('-').lower())
folder.mkdir(parents=True,exist_ok=True);json.dump({'title':title},open(folder/'title.json','w'))
j=job(title,folder,language,style,bpm,int(minutes*60),LYRICS.strip())
render([j])
wav=first_wav(folder);mp3=SONGS_DIR/(safe(title)+'.mp3')
if wav:
    to_mp3(wav,mp3,title);print('Saved',mp3.name,'in Google Drive → Wadan-Library → Songs');display(Audio(filename=str(mp3)))
"""),
]

nb = {"nbformat": 4, "nbformat_minor": 0,
      "metadata": {"colab": {"name": "Wadan-Library-Maker.ipynb", "provenance": []},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"},
                   "accelerator": "GPU"},
      "cells": cells}
out = here / 'Wadan-Library-Maker.ipynb'
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding='utf-8')
print('Wrote', out, 'with', len(cells), 'cells and', len(songs), 'songs')
