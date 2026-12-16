import torch, numpy as np, soundfile as sf, json
from transformers import WhisperProcessor, WhisperForConditionalGeneration
S="/tmp/claude-0/s/628623854968/scratchpad"; name="openai/whisper-large-v3"
proc=WhisperProcessor.from_pretrained(name); model=WhisperForConditionalGeneration.from_pretrained(name,dtype=torch.float32)
a,sr=sf.read(S+"/raw16.wav"); a=a.astype(np.float32); segs=json.load(open(S+"/segs_v3.json")); out=[]
torch.set_num_threads(2)
for g in segs:
    s,e=g["s"],g["e"]; f=proc(a[int(s*sr):int(e*sr)],sampling_rate=sr,return_tensors="pt").input_features
    with torch.no_grad(): o=model.generate(f,language="en",task="transcribe",return_token_timestamps=True,return_dict_in_generate=True,max_new_tokens=160)
    seq=o["sequences"][0]; ts=o["token_timestamps"][0]
    toks=[(proc.tokenizer.decode([int(t)]),float(x)) for t,x in zip(seq,ts) if int(t)<proc.tokenizer.eos_token_id]
    line=" ".join(f"{w.strip()}@{s+x:.2f}" for w,x in toks if w.strip()); print(line,flush=True); out.append(line)
open(S+"/tok_l3.txt","w").write("\n".join(out))
