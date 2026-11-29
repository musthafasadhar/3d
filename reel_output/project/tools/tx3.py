import sys, json, wave
import numpy as np
from faster_whisper import WhisperModel
wav, out = sys.argv[1], sys.argv[2]
w = wave.open(wav)
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
SR = 16000
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
chunks = [(0.3, 7.3), (7.2, 10.7), (10.6, 17.2), (17.1, 25.3), (25.2, 32.1), (32.0, 41.9)]
prompt = "ఒక farmer, greenhouse, heavy rain, heavy cost, Hyderabad, Kaushik, Sathya, Kheyti, small farmers, affordable greenhouse, farming guidance, finance access, FY25, crores revenue, villages, equipment, rental model, business opportunity."
res = []
for (s, e) in chunks:
    seg = a[int(s * SR):int(e * SR)]
    for lang in ["te", "en"]:
        segs, info = m.transcribe(seg, language=lang, beam_size=5, word_timestamps=True,
                                  condition_on_previous_text=False, initial_prompt=prompt,
                                  temperature=0.0)
        segs = list(segs)
        txt = " ".join(x.text.strip() for x in segs)
        words = [{"w": wd.word, "s": round(wd.start + s, 2), "e": round(wd.end + s, 2), "p": round(wd.probability, 2)} for x in segs for wd in (x.words or [])]
        print(f"[{s:5.1f}-{e:5.1f}] {lang}: {txt}", flush=True)
        print("   ", " ".join(f"{x['w'].strip()}@{x['s']}" for x in words), flush=True)
        res.append({"s": s, "e": e, "lang": lang, "text": txt, "words": words})
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
