# Builds Wadan-Voice-Trainer.ipynb. Usage: py make-trainer.py <output .ipynb path>
import json, sys

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}

def code(text):
    return {"cell_type": "code", "metadata": {"cellView": "form"}, "execution_count": None,
            "outputs": [], "source": text.strip("\n").splitlines(True)}

# Original Hindi lyrics for training. 00 is the Teri Roshni baseline: every clip is compared with it.
# 01-03 come from the Wadan-Studio Phase 4 songs. None of the 13 Test songs are used, so they stay unseen.
LYRICS = [
 ("Teri Roshni", "खामोश राहों में तेरा निशान\nढूंढे तुझे मेरा दिल बेज़ुबान", "तेरी रोशनी में बिखर जाऊँ मैं\nतेरी बंदगी में संवर जाऊँ मैं"),
 ("Dhoop Ka Tukda", "धूप का टुकड़ा तेरे गाल पे था\nमैंने हथेली से छाँव कर दी", "तू जो हँसी तो लगा यूँ मुझे\nदिन ने मेरी शाम कर दी"),
 ("Do Pyaale", "आदत से मजबूर ये हाथ मेरे\nआज भी रखते हैं दो प्याले", "एक में चाय ठंडी हुई\nदूजे को अब कौन संभाले"),
 ("Mann Ka Aangan", "मन का आँगन धोया मैंने\nअपनी आँखों के पानी से", "तेरा नाम महकने लगा\nमेरी साँसों की रवानी से"),
 ("Chandni Raat", "चाँदनी रात में तू जो आया\nदिल ने फिर से गीत गाया", "तेरी आहट से महकें साँसें\nतेरी बातों में खो जाऊँ मैं"),
 ("Saawan", "सावन की बूँदें छेड़ें मुझे\nतेरी यादें घेरें मुझे", "तू ही बता अब कैसे जियूँ\nतेरे बिना मैं कुछ भी नहीं"),
 ("Pehli Kiran", "सुबह की पहली किरन है तू\nमेरे सफ़र की मंज़िल है तू", "चल साथ मेरे दूर कहीं\nजहाँ ग़म का कोई नाम नहीं"),
 ("Khwabon Ka Shehar", "ख़्वाबों के शहर में घर है मेरा\nहर रस्ते पे नाम है तेरा", "आजा कि अब ये शाम ढले\nतेरी बाहों में दिल ये पले"),
 ("Dariya Kinare", "दरिया किनारे बैठा हूँ मैं\nलहरों से तेरी बात करूँ", "ओ साजना लौट के आ\nसूनी है ये मेरी दुआ"),
 ("Patjhad", "पतझड़ में भी फूल खिले\nजब से तेरे नैन मिले", "रंग लगे सब प्यारे प्यारे\nतू जो मिले तो जग सँवारे"),
 ("Dil Ka Haal", "कोई ना जाने दिल का हाल\nपूछे ना कोई एक सवाल", "मौला मेरे सुन ले ज़रा\nतेरे सिवा कौन है मेरा"),
 ("Badal", "दूर पहाड़ों पे बादल छाए\nतेरी ख़ुशबू संग ले आए", "मन मेरा नाचे मोर बने\nतेरे लिए ये गीत बने"),
 ("Mehndi", "हाथों में तेरे मेहंदी रची\nआँखों में मेरी दुनिया बसी", "बोलो ना कुछ तो बोलो ज़रा\nये पल रहे सदा हरा भरा"),
 ("Toote Taare", "टूटे हुए तारों से माँगा तुझे\nहर इक दुआ में चाहा तुझे", "तू जो नहीं तो कुछ भी नहीं\nतेरी कमी है हर पल यहीं"),
 ("Gaon Ki Gali", "मिट्टी की ख़ुशबू गाँव की गली\nमाँ की रसोई की रोटी भली", "लौट चलूँ मैं फिर से वहाँ\nजहाँ था मेरा सारा जहाँ"),
 ("Saagar", "सागर सी गहरी तेरी आँखें\nउनमें डूबी मेरी रातें", "ना कोई डर ना कोई ग़म\nजब तक साथ हैं तुम और हम"),
 ("Pehla Pyaar", "चुपके चुपके आई बहार\nदिल में जागा पहला प्यार", "गाए कोयल गाए हवा\nतू ही मेरा पहला नशा"),
 ("Musafir", "राहें कठिन हैं थकना नहीं\nमंज़िल से पहले रुकना नहीं", "उठ जा मुसाफ़िर चल दे ज़रा\nआसमाँ है तेरा ये सारा"),
 ("Tere Shehar", "तेरे शहर की गलियों में\nढूँढा तुझे मैंने कलियों में", "मिल जा कहीं तू इक पल को\nरोक लूँ मैं उस कल को"),
 ("Neend Na Aaye", "नींद ना आए चैन ना आए\nतेरी याद बहुत सताए", "आजा सजन अब देर ना कर\nदिल ये तड़पे शाम सहर"),
 ("Deepak", "दीपक जलाया आँगन में\nतेरा इंतज़ार है मन में", "आएगा तू ये यक़ीं है मुझे\nहर साँस पुकारे बस तुझे"),
 ("Phoolon Ki Waadi", "फूलों की वादी झरनों का शोर\nखींचे मुझे बस तेरी ओर", "हम तुम चलें बादलों के पार\nजहाँ हो बस प्यार ही प्यार"),
 ("Bachpan", "बचपन की गलियाँ याद आईं\nआँखें मेरी भर आईं", "वो दिन सुहाने कहाँ गए\nवो यार पुराने कहाँ गए"),
 ("Meri Ghazal", "तू मेरी ग़ज़ल तू मेरा गीत\nतू ही मेरी हार और जीत", "सुर में तेरे ढल जाऊँ मैं\nतेरी धुन में खो जाऊँ मैं"),
 ("Sard Hawa", "सर्द हवाओं में तेरा साया\nदिल ने तुझको पास बुलाया", "ओढ़ ले मुझको चादर बनकर\nरख ले मुझको दिल में छुपाकर"),
 ("Mannat", "मन्नत का धागा बाँधा है\nरब से तुझको माँगा है", "पूरी हो मेरी हर इक दुआ\nतू ही रहे बस मेरा सदा"),
 ("Aansoo", "आँसू मेरे कह ना सके\nदिल के अरमाँ रह ना सके", "फिर भी तुझसे कोई गिला नहीं\nतुझ सा कोई मिला नहीं"),
 ("Jugnu", "जुगनू चमके रात के आँगन में\nतेरा चेहरा मेरे दर्पन में", "गुनगुनाऊँ मैं तेरा नाम\nढलती जाए ये शाम"),
]
lyrics_py = "LYRICS = [\n" + "".join(
    "    (%r, %r),\n" % (t, "[Verse]\n" + v + "\n\n[Chorus]\n" + c) for t, v, c in LYRICS) + "]"

cells = [
md("""
# Wadan · Voice Trainer

Creates **one fixed Wadan voice** that you can use offline on your PC.

1. Generates about 28 short songs in the baseline Wadan voice (seed 7427, Hindustani ghazal), using the same ACE-Step setup as Wadan Studio.
2. Separates the vocals and scores how close each clip sounds to *Teri Roshni*. You listen and drop any that sound wrong.
3. Trains an RVC voice model with Applio on a T4 GPU.
4. Tests it on an unseen song, then gives you `Wadan.pth` and `Wadan.index` to download.

**Runtime → Change runtime type → T4 GPU** first. Expect about **2½ to 3½ hours** in total, mostly training.
Everything is saved to **Google Drive → Wadan-Voice**, so if Colab disconnects, run cell 1 again and continue from the cell where it stopped: finished work is skipped.

No real person's voice is used: the training data is Wadan's own AI-generated voice.
"""),
code(r"""
#@title 1 · Set up ACE-Step and Google Drive (run once per session)
from google.colab import drive
drive.mount('/content/drive')
import subprocess as sp, sys, pathlib, shutil, os, json, time, glob
from IPython.display import display, Audio, HTML
root=pathlib.Path('/content/Wadan-ACE')
work=pathlib.Path('/content/drive/MyDrive/Wadan-Voice'); work.mkdir(parents=True,exist_ok=True)
def run(*args, **kw):
    sp.run(args,check=True,**kw)
def stream(args, stdin=None, **kw):
    # Runs a command and shows its output live.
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

# Same rendering engine as Wadan Studio, but the model loads once for the whole batch.
ENGINE=r'''
import json, sys, os, torch, pathlib
from acestep.handler import AceStepHandler
from acestep.inference import GenerationParams,GenerationConfig,generate_music
from acestep.llm_inference import LLMHandler
jobs=[j for j in json.load(sys.stdin) if not any(pathlib.Path(j['folder']).rglob('*.wav'))]
print('To render:',len(jobs),flush=True)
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
    params=GenerationParams(caption=j['prompt'],lyrics=j['lyrics'],vocal_language=j['lang'],bpm=j['bpm'],duration=j['seconds'],inference_steps=8,thinking=False,use_cot_metas=False,use_cot_caption=False,use_cot_language=False)
    config=GenerationConfig(batch_size=1,use_random_seed=False,seeds=[j['seed']],audio_format='wav')
    r=generate_music(dit,llm,params,config,save_dir=str(out))
    print(('Rendered ' if r.success else 'FAILED ')+j['name']+('' if r.success else ' · '+str(r.error)),flush=True)
'''
def render(jobs):
    stream([str(root/'.venv/bin/python'),'-u','-c',ENGINE],stdin=json.dumps(jobs),cwd=root,env=ACE_ENV)

# Vocal separation with the same HDEMUCS model Wadan Studio uses. Writes vocals (mono) and the backing track.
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
    return next(pathlib.Path(folder).rglob('*.wav'))
print('Ready. Your files are kept in Google Drive → Wadan-Voice')
"""),
code(r"""
#@title 2 · Generate the Wadan training songs (about 30–45 minutes)
seconds = 30 #@param {type:'integer'}
seed = 7427 #@param {type:'integer'}
BASE_PROMPT='Hindi film song, soulful Indian male playback singer, native Hindi Urdu diction, clear lead vocals, gentle acoustic guitar and tabla, romantic ghazal, 74 bpm'
""" + lyrics_py + r"""
jobs=[dict(name='%02d %s'%(i,t),folder=str(work/'renders'/('%02d'%i)),prompt='Hindi lyrics sung clearly by a solo male vocalist. '+BASE_PROMPT,
           lyrics=l,lang='hi',bpm=74,seconds=int(seconds),seed=int(seed)) for i,(t,l) in enumerate(LYRICS)]
render(jobs)
done=[j for j in jobs if any(pathlib.Path(j['folder']).rglob('*.wav'))]
print(len(done),'of',len(jobs),'songs ready. Baseline check (should sound like Teri Roshni):')
display(Audio(filename=str(first_wav(jobs[0]['folder']))))
"""),
code(r"""
#@title 3 · Separate the vocals and score how much each clip sounds like Wadan (about 10 minutes)
names=sorted(p.name for p in (work/'renders').iterdir() if p.is_dir() and any(p.rglob('*.wav')))
separate([(first_wav(work/'renders'/n),work/'vocals'/(n+'.wav'),work/'backing'/(n+'.wav')) for n in names])
# Speaker similarity to the baseline clip 00, using a SpeechBrain ECAPA voice embedding in its own environment.
SCORE=r'''
import sys,json,numpy as np,soundfile as sf,torch,torchaudio
from speechbrain.inference.speaker import EncoderClassifier
enc=EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb',savedir='/content/ecapa',run_opts={'device':'cuda'})
out={}
for path in json.loads(sys.argv[1]):
    w,sr=sf.read(path,dtype='float32');w=torch.from_numpy(w if w.ndim==1 else w.mean(1))
    w=torchaudio.functional.resample(w,sr,16000)
    frames=w[:len(w)//320*320].view(-1,320).pow(2).mean(1).sqrt()
    loud=frames>frames.max()*0.15
    voiced=w[:len(w)//320*320].view(-1,320)[loud].reshape(-1)
    if voiced.numel()<16000: voiced=w   # almost no singing found: score the whole clip
    e=enc.encode_batch(voiced[None].cuda()).squeeze().cpu().numpy()
    out[path]=dict(emb=(e/np.linalg.norm(e)).tolist(),sung=round(float(loud.float().mean())*len(w)/16000,1))
print(json.dumps(out))
'''
vocal_files=[str(work/'vocals'/(n+'.wav')) for n in names]
scores={};r=None
try:
    r=sp.run(['uv','run','--no-project','--python','3.11','--with','speechbrain==1.0.3','--with','torch==2.5.1','--with','torchaudio==2.5.1','--with','soundfile',
              'python','-c',SCORE,json.dumps(vocal_files)],capture_output=True,text=True)
    data=json.loads(r.stdout.strip().splitlines()[-1])
    import numpy as np
    ref=np.array(data[vocal_files[0]]['emb'])
    for f in vocal_files:
        scores[pathlib.Path(f).stem]=dict(similarity=round(float(np.dot(ref,np.array(data[f]['emb']))),3),sung=data[f]['sung'])
except Exception as exc:
    print('Automatic scoring was not available, so every clip counts as a match. Listen below instead.',str(exc)[:300],r.stderr[-600:] if r else '')
    scores={pathlib.Path(f).stem:dict(similarity=1.0,sung=0) for f in vocal_files}
json.dump(scores,open(work/'scores.json','w'),indent=1)
display(HTML('<h3>Vocals, most Wadan-like first</h3><p>Similarity 1.00 = identical to Teri Roshni. Note the numbers of any clip whose voice sounds wrong.</p>'))
for n,s in sorted(scores.items(),key=lambda kv:-kv[1]['similarity']):
    print(n,'· similarity',s['similarity'],'· sung seconds',s['sung'])
    display(Audio(filename=str(work/'vocals'/(n+'.wav'))))
"""),
code(r"""
#@title 4 · Choose the clips that sound like Wadan
keep_best_percent = 80 #@param {type:'slider',min:30,max:100,step:5}
drop = '' #@param {type:'string'}
#@markdown `drop`: clip numbers to leave out, for example `07, 15`. Clip 00 (the baseline) is always kept.
scores=json.load(open(work/'scores.json'))
dropped={'%02d'%int(x) for x in drop.replace(',',' ').split() if x.strip().isdigit()}
ranked=[n for n,_ in sorted(scores.items(),key=lambda kv:-kv[1]['similarity'])]
keep=set(ranked[:max(1,round(len(ranked)*keep_best_percent/100))])|{'00'}
keep=sorted(n for n in keep if n=='00' or n not in dropped)
dataset=pathlib.Path('/content/dataset/Wadan')
shutil.rmtree(dataset,ignore_errors=True);dataset.mkdir(parents=True)
for n in keep: shutil.copy(work/'vocals'/(n+'.wav'),dataset/(n+'.wav'))
json.dump(keep,open(work/'kept.json','w'))
import soundfile as sf
minutes=sum(sf.info(str(p)).duration for p in dataset.glob('*.wav'))/60
print('Training on',len(keep),'clips ·',round(minutes,1),'minutes of vocals:',', '.join(keep))
if minutes<5: print('Warning: under 5 minutes. The voice may sound rough; keep more clips if you can.')
"""),
code(r"""
#@title 5 · Install Applio, the voice-model trainer (about 5–10 minutes)
APPLIO=pathlib.Path('/content/Applio')
if not APPLIO.exists():
    try: run('git','clone','--depth','1','--branch','3.7.2','https://github.com/IAHispano/Applio.git',str(APPLIO))
    except Exception:
        print('Release 3.7.2 not found, using the latest Applio.')
        run('git','clone','--depth','1','https://github.com/IAHispano/Applio.git',str(APPLIO))
PY=str(APPLIO/'.venv/bin/python')
if not pathlib.Path(PY).exists():
    run('uv','venv','--python','3.12',str(APPLIO/'.venv'))
    stream(['uv','pip','install','--python',PY,'-r','requirements.txt'],cwd=APPLIO)
stream([PY,'core.py','prerequisites'],cwd=APPLIO)
# Applio draws charts with matplotlib, which fails on Colab's notebook backend: use the plain Agg backend.
os.environ['MPLBACKEND']='Agg'
def applio(*args):
    stream([PY,'core.py',*map(str,args)],cwd=APPLIO)
# Print the options of this Applio version, so any mismatch is easy to spot in the log.
for cmd in ('preprocess','extract','train','infer'):
    r=sp.run([PY,'core.py',cmd,'--help'],cwd=APPLIO,capture_output=True,text=True);print(r.stdout[-1500:] or r.stderr[-800:])
print('Applio ready')
"""),
code(r"""
#@title 6 · Train the Wadan voice (about 1½–2½ hours; keep this tab open)
total_epochs = 200 #@param {type:'integer'}
save_every = 20 #@param {type:'integer'}
batch_size = 8 #@param {type:'integer'}
NAME='Wadan';SR=40000
backup=work/'applio-logs'/NAME
def logs_dir():
    for p in [APPLIO/'logs'/NAME,*APPLIO.glob('**/logs/'+NAME)]:
        if p.is_dir(): return p
# After a disconnect, bring the saved training state back from Drive.
if not logs_dir() and backup.exists():
    shutil.copytree(backup,APPLIO/'logs'/NAME);print('Restored earlier training from Drive')
if not (backup/'prepared.ok').exists():
    applio('preprocess','--model-name',NAME,'--dataset-path','/content/dataset/Wadan','--sample-rate',SR,'--cpu-cores',2)
    applio('extract','--model-name',NAME,'--sample-rate',SR,'--cpu-cores',2,'--gpu',0,'--f0-method','rmvpe','--embedder-model','contentvec')
    if not logs_dir(): raise RuntimeError('Applio did not create a logs/Wadan folder. Check the preprocess output above.')
    backup.mkdir(parents=True,exist_ok=True);shutil.copytree(logs_dir(),backup,dirs_exist_ok=True);(backup/'prepared.ok').touch()
args=[PY,'core.py','train','--model-name',NAME,'--sample-rate',str(SR),'--gpu','0','--batch-size',str(batch_size),
      '--save-every-epoch',str(save_every),'--total-epoch',str(total_epochs)]
os.environ['MPLBACKEND']='Agg'
p=sp.Popen(args,cwd=APPLIO,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,bufsize=1)
last=time.time();failed=False
for line in p.stdout:
    print(line,end='',flush=True)
    if 'Training failed' in line or 'Traceback (most recent call last)' in line: failed=True
    if time.time()-last>600 and logs_dir():   # copy progress to Drive every 10 minutes
        shutil.copytree(logs_dir(),backup,dirs_exist_ok=True);last=time.time()
code_=p.wait()
if logs_dir(): shutil.copytree(logs_dir(),backup,dirs_exist_ok=True)
if code_ or failed: raise RuntimeError('Training stopped (exit '+str(code_)+'). Check the error above, then run this cell again to continue from the last save.')
print('Training finished')
"""),
code(r"""
#@title 7 · Test the Wadan voice on an unseen song in a different style
#@markdown Renders Test 04 · Chand Raat as cinematic pop (a style that changes the raw voice), then re-sings it in the trained Wadan voice.
pitch = 0 #@param {type:'integer'}
index_rate = 0.5 #@param {type:'number'}
def model_files():
    d=logs_dir() or backup
    pths=[p for p in d.rglob('*.pth') if not p.name.startswith(('G_','D_'))]
    idx=sorted(d.rglob('*.index'),key=lambda p:('added' not in p.name,-p.stat().st_mtime))
    if not pths or not idx: raise RuntimeError('No trained model found yet. Finish cell 6 first.')
    return max(pths,key=lambda p:p.stat().st_mtime),idx[0]
pth,index=model_files();print('Model',pth.name,'· index',index.name)
test=work/'test';test.mkdir(exist_ok=True)
render([dict(name='Chand Raat test',folder=str(test/'render'),lang='hi',bpm=104,seconds=35,seed=7427,
             prompt='Hindi lyrics sung clearly by a solo male vocalist. Hindi film song, soulful Indian male playback singer, native Hindi Urdu diction, clear lead vocals, cinematic Bollywood pop, piano, strings and live drums, 104 bpm',
             lyrics='[Verse]\nचाँद रात है, तेरा ख़याल है\nदिल में बस तेरा ही सवाल है\n\n[Chorus]\nख़्वाब में आ के मुझ से मिलो\nग़म की रात में रंग भरो')])
song=first_wav(test/'render')
separate([(song,test/'vocals.wav',test/'backing.wav')])
for f in ('converted.wav','final.mp3'): (test/f).unlink(missing_ok=True)
applio('infer','--input-path',test/'vocals.wav','--output-path',test/'converted.wav','--pth-path',pth,'--index-path',index,
       '--pitch',pitch,'--index-rate',index_rate,'--f0-method','rmvpe','--embedder-model','contentvec','--protect',0.33)
run('ffmpeg','-v','error','-y','-i',str(test/'backing.wav'),'-i',str(test/'converted.wav'),'-filter_complex','[0:a][1:a]amix=inputs=2:normalize=0[a]','-map','[a]','-q:a','2',str(test/'final.mp3'))
print('Before · raw ACE-Step voice');display(Audio(filename=str(song)))
print('After · trained Wadan voice');display(Audio(filename=str(test/'final.mp3')))
print('Reference · Teri Roshni baseline');display(Audio(filename=str(first_wav(work/'renders'/'00'))))
"""),
code(r"""
#@title 8 · Save and download the Wadan voice model
from google.colab import files
pth,index=model_files()
out=work/'model';out.mkdir(exist_ok=True)
shutil.copy(pth,out/'Wadan.pth');shutil.copy(index,out/'Wadan.index')
json.dump(dict(model='Wadan',sample_rate=40000,f0_method='rmvpe',embedder='contentvec',source_pth=pth.name,source_index=index.name,
               clips=json.load(open(work/'kept.json')),applio=sp.run(['git','describe','--tags','--always'],cwd=APPLIO,capture_output=True,text=True).stdout.strip()),
          open(out/'wadan-voice.json','w'),indent=1)
zipfile_=shutil.make_archive('/content/Wadan-Voice-Model','zip',out)
print('Saved in Google Drive → Wadan-Voice → model. Downloading the zip now. Put it in Desktop\\wadan\\Voice on your PC.')
files.download(zipfile_)
"""),
]

nb = {"nbformat": 4, "nbformat_minor": 0,
      "metadata": {"colab": {"name": "Wadan-Voice-Trainer.ipynb", "provenance": []},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"},
                   "accelerator": "GPU"},
      "cells": cells}
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("Wrote", sys.argv[1], "with", len(cells), "cells and", len(LYRICS), "training songs")
