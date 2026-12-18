import sys, json
from faster_whisper import WhisperModel
wav, model_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
lang = sys.argv[4] if len(sys.argv) > 4 else None
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
import wave, numpy as np
wf = wave.open(wav); audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32)/32768
segs, info = m.transcribe(audio, language=lang, word_timestamps=True, vad_filter=False, beam_size=5)
res = {"language": info.language, "prob": info.language_probability, "segments": []}
for s in segs:
    res["segments"].append({"start": s.start, "end": s.end, "text": s.text,
        "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}", flush=True)
print("LANG", info.language, info.language_probability)
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
