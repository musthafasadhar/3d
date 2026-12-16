import json, torch, numpy as np, soundfile as sf
from transformers import pipeline
S="/tmp/claude-0/s/628623854968/scratchpad"
segs=json.load(open(S+"/segs_v3.json")); a,sr=sf.read(S+"/raw16.wav"); a=a.astype(np.float32)
asr=pipeline("automatic-speech-recognition",model="openai/whisper-small",device="cpu",dtype=torch.float32)
words=[]
for g in segs:
    s,e=g["s"],g["e"]
    o=asr({"raw":a[int(s*sr):int(e*sr)],"sampling_rate":sr},return_timestamps="word",generate_kwargs={"task":"transcribe","language":"en"})
    for c in o["chunks"]:
        t0,t1=c["timestamp"]; words.append({"w":c["text"].strip(),"s":round(s+t0,2),"e":round(s+(t1 if t1 is not None else e-s),2)})
json.dump(words,open(S+"/words_small.json","w"),indent=0)
print(" ".join(f'{w["w"]}@{w["s"]}' for w in words))
