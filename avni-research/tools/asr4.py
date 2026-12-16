import torch, numpy as np, soundfile as sf, json, sys
from transformers import WhisperProcessor, WhisperForConditionalGeneration
name=sys.argv[1]; S="/tmp/claude-0/s/628623854968/scratchpad"
proc=WhisperProcessor.from_pretrained(name); model=WhisperForConditionalGeneration.from_pretrained(name,dtype=torch.bfloat16 if "large" in name else torch.float32)
a,sr=sf.read(S+"/raw16.wav"); a=a.astype(np.float32)
hop=int(0.02*sr); rms=np.array([np.sqrt(np.mean(a[i:i+hop]**2)) for i in range(0,len(a)-hop,hop)])
cuts=[0.0]
for target in np.arange(8,len(a)/sr-3,8):
    lo,hi=int((target-1.2)/0.02),int((target+1.2)/0.02); cuts.append(round((lo+np.argmin(rms[lo:hi]))*0.02,2))
cuts.append(round(len(a)/sr,2)); res=[]
for i in range(len(cuts)-1):
    s,e=cuts[i],cuts[i+1]; f=proc(a[int(s*sr):int(e*sr)],sampling_rate=sr,return_tensors="pt").input_features.to(model.dtype)
    row={"s":s,"e":e}
    for lang,task in [("te","transcribe"),("en","transcribe"),("te","translate")]:
        with torch.no_grad(): o=model.generate(f,language=lang,task=task,max_new_tokens=200)
        row[f"{lang}_{task}"]=proc.decode(o[0],skip_special_tokens=True).strip()
    res.append(row); print(json.dumps(row,ensure_ascii=False),flush=True)
json.dump(res,open(S+"/segs_"+name.split("-")[-1]+".json","w"),ensure_ascii=False,indent=1)
