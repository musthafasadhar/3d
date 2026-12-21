import json,sys,numpy as np,subprocess
from faster_whisper import WhisperModel
from concurrent.futures import ThreadPoolExecutor
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','raw/a.wav','-af','highpass=f=80,loudnorm=I=-16','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=3)
cuts=[(0.35,2.8),(3.0,6.9),(7.15,8.3),(8.6,11.05),(11.35,14.2),(14.45,17.6),(17.9,18.85),(19.1,22.95),(23.1,24.9),(25.1,30.35),(30.6,35.8),(36.05,38.4),(38.7,45.65),(45.9,50.0)]
res=[]
for st,en in cuts:
  r={'st':st,'en':en}
  for task in ['transcribe','translate']:
    ss,_=m.transcribe(a[int(st*16000):int(en*16000)],language=sys.argv[1],task=task,word_timestamps=True,condition_on_previous_text=False,beam_size=3); ss=list(ss)
    r[task]=' '.join(s.text.strip() for s in ss)
    if task=='transcribe': r['words']=[(x.word.strip(),round(st+x.start,2),round(st+x.end,2)) for s in ss for x in (s.words or [])]
  res.append(r); print(f"[{st}-{en}] {r['transcribe']}\n  EN {r['translate']}\n  "+' '.join(f'{w}@{s}' for w,s,e in r['words']),flush=True)
  json.dump(res,open('raw/chunks.json','w'),ensure_ascii=False,indent=1)
