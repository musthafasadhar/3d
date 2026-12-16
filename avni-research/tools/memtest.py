import resource, torch, numpy as np, soundfile as sf
def m(t): print(t, round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),"GB",flush=True)
from transformers import WhisperProcessor, WhisperForConditionalGeneration
m("import")
proc=WhisperProcessor.from_pretrained("openai/whisper-large-v3"); m("proc")
model=WhisperForConditionalGeneration.from_pretrained("openai/whisper-large-v3",dtype=torch.bfloat16); m("model")
a,sr=sf.read("/tmp/claude-0/s/628623854968/scratchpad/raw16.wav"); seg=a[:int(11.7*sr)].astype(np.float32)
f=proc(seg,sampling_rate=sr,return_tensors="pt").input_features.to(torch.bfloat16); m("feats")
with torch.no_grad(): out=model.generate(f,language="te",task="transcribe",max_new_tokens=220)
m("gen"); print(proc.decode(out[0],skip_special_tokens=True))
