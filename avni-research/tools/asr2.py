import sys, json, torch
from transformers import pipeline
name="openai/whisper-large-v3"
asr = pipeline("automatic-speech-recognition", model=name, device="cpu", dtype=torch.bfloat16, model_kwargs={"low_cpu_mem_usage":True})
res={}
for task in ["transcribe","translate"]:
    out = asr(sys.argv[1], return_timestamps=True if task=="translate" else "word", generate_kwargs={"task":task,"language":"te"})
    res[task]=out; print("=====",task); print(out["text"])
    if task=="translate":
        for c in out["chunks"]: print(c["timestamp"], c["text"])
json.dump(res, open(sys.argv[2],"w"), indent=1, ensure_ascii=False)
