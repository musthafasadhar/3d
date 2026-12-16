import sys, torch, numpy as np, soundfile as sf
from transformers import WhisperProcessor, WhisperForConditionalGeneration
name=sys.argv[2]
proc=WhisperProcessor.from_pretrained(name); m=WhisperForConditionalGeneration.from_pretrained(name)
a,sr=sf.read(sys.argv[1]); 
for start in [0,15,30]:
    seg=a[int(start*sr):int((start+30)*sr)]
    feats=proc(seg,sampling_rate=sr,return_tensors="pt").input_features
    with torch.no_grad():
        logits=m(feats,decoder_input_ids=torch.tensor([[m.config.decoder_start_token_id]])).logits[0,-1]
    tok=proc.tokenizer; langs=[t for t in ["<|"+c+"|>" for c in "en te ta hi ml kn mr bn ur".split()] if len(t)<=7 and t.startswith("<|") and t[2:-2].isalpha() and t[2:-2].islower()]
    ids=tok.convert_tokens_to_ids(langs); p=torch.softmax(logits[ids],-1)
    top=p.topk(4); print(start,[(langs[i][2:-2],round(float(v),3)) for v,i in zip(top.values,top.indices)])
    for lang in ["en"]:
        out=m.generate(feats,language=lang,task="transcribe",max_new_tokens=200)
        print(lang, tok.decode(out[0],skip_special_tokens=True))
