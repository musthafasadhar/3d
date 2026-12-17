import torch, numpy as np, soundfile as sf, json, sys
from transformers import WhisperProcessor, WhisperForConditionalGeneration
S=sys.argv[1]; name="openai/whisper-large-v3"; torch.set_num_threads(2)
proc=WhisperProcessor.from_pretrained(name); model=WhisperForConditionalGeneration.from_pretrained(name,dtype=torch.bfloat16)
model.generation_config.alignment_heads=model.generation_config.alignment_heads
a,sr=sf.read(S+"/raw16.wav"); a=a.astype(np.float32)
segs=json.load(open(S+"/segs.json")); out=[]
for sg in segs:
    x=a[int(sg["s"]*sr):int(sg["e"]*sr)]
    f=proc(x,sampling_rate=sr,return_tensors="pt").input_features.to(torch.bfloat16)
    for lang in ["te","en"]:
        with torch.no_grad():
            o=model.generate(f,language=lang,task="transcribe",return_token_timestamps=True,max_new_tokens=200)
        seq=o["sequences"][0]; ts=o["token_timestamps"][0]
        toks=[]
        for tid,t in zip(seq.tolist(),ts.tolist()):
            if tid>=proc.tokenizer.convert_tokens_to_ids("<|endoftext|>"): continue
            toks.append((proc.tokenizer.decode([tid]),round(sg["s"]+t,2)))
        # merge into words on leading space
        words=[]
        for tx,t in toks:
            if tx.startswith(" ") or not words: words.append([tx.strip(),t])
            else: words[-1][0]+=tx
        out.append({"seg":sg["s"],"lang":lang,"words":words})
        print(lang,sg["s"]," ".join(f"{w}@{t}" for w,t in words),flush=True)
json.dump(out,open(S+"/words.json","w"),ensure_ascii=False,indent=1)
