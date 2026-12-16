import sys, json, torch, numpy as np, soundfile as sf, gc
from transformers import pipeline
a,sr=sf.read(sys.argv[1]); a=a.astype(np.float32)
hop=int(0.02*sr); rms=np.array([np.sqrt(np.mean(a[i:i+hop]**2)) for i in range(0,len(a)-hop,hop)])
cuts=[0.0]
for target in np.arange(11,len(a)/sr-4,11):
    lo,hi=int((target-1.5)/0.02),int((target+1.5)/0.02)
    cuts.append((lo+np.argmin(rms[lo:hi]))*0.02)
cuts.append(len(a)/sr); print("cuts",[round(c,2) for c in cuts],flush=True)
asr=pipeline("automatic-speech-recognition",model="openai/whisper-large-v3",device="cpu",dtype=torch.bfloat16)
res={"cuts":cuts,"words":[],"segments":[]}
for i in range(len(cuts)-1):
    s,e=cuts[i],cuts[i+1]; seg=a[int(s*sr):int(e*sr)]
    w=asr({"raw":seg,"sampling_rate":sr},return_timestamps="word",generate_kwargs={"task":"transcribe","language":"te"})
    for c in w["chunks"]:
        t0,t1=c["timestamp"]; res["words"].append({"w":c["text"],"s":round(s+t0,2),"e":round(s+(t1 if t1 is not None else e-s),2)})
    tr=asr({"raw":seg,"sampling_rate":sr},generate_kwargs={"task":"translate","language":"te"})
    res["segments"].append({"s":round(s,2),"e":round(e,2),"te":w["text"],"en":tr["text"]})
    print(f"[{s:.2f}-{e:.2f}] TE:{w['text']}\n             EN:{tr['text']}",flush=True); gc.collect()
json.dump(res,open(sys.argv[2],"w"),indent=1,ensure_ascii=False)
