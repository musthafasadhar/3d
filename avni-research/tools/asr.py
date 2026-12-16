import sys, json, torch
from transformers import pipeline
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu", torch_dtype=torch.float32)
out = asr(sys.argv[1], return_timestamps="word", chunk_length_s=30, generate_kwargs={"task":"transcribe"})
json.dump(out, open(sys.argv[2],"w"), indent=1, ensure_ascii=False)
print(out["text"])
