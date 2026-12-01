import json, wave, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
w=wave.open('main16k.wav'); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
cuts=[(0.55,4.65),(4.9,9.5),(9.7,10.75),(11.0,12.25),(12.3,13.85),(14.1,15.0),(15.1,17.25),(17.3,19.0),(19.2,20.6),(20.9,23.12),(23.2,24.75),(25.0,29.15),(29.5,32.2),(32.3,37.35),(37.6,43.6)]
res=[]
for (st,en) in cuts:
    seg=a[int(st*16000):int(en*16000)]
    r={'st':st,'en':en}
    for task in ['transcribe','translate']:
        ss,_=m.transcribe(seg, language='te', task=task, word_timestamps=True, vad_filter=False, condition_on_previous_text=False, beam_size=5)
        ss=list(ss)
        r[task]=' '.join(s.text.strip() for s in ss)
        if task=='transcribe':
            r['words']=[(x.word.strip(), round(st+x.start,2), round(st+x.end,2)) for s in ss for x in (s.words or [])]
    res.append(r)
    print(f"[{st:5.2f}-{en:5.2f}] TE: {r['transcribe']}\n              EN: {r['translate']}\n              W: {' '.join(f'{w}@{s}' for w,s,e in r['words'])}", flush=True)
json.dump(res, open('main_chunks.json','w'), ensure_ascii=False, indent=1)
