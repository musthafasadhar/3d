"""Builds src/timeline.json: every caption, b-roll, zoom and SFX cue, authored in SOURCE-clip seconds
(whisper word timings) and mapped onto the silence-cut output timeline."""
import json, os
HERE = os.path.dirname(__file__)
KEEP = json.load(open(os.path.join(HERE, 'keep.json')))

def o(t):
    """source seconds -> output seconds (after silence removal)."""
    acc = 0.0
    for s, e in KEEP:
        if t < s: return round(acc, 3)
        if t <= e: return round(acc + t - s, 3)
        acc += e - s
    return round(acc, 3)

SPEECH_END = o(KEEP[-1][1])
TAIL = 1.6  # end card after last word
DUR = round(SPEECH_END + TAIL, 3)

# ---------------- captions (Tenglish, like the reference) ----------------
# (start, end, top, big, bigAt, tone, sub, subAt) in source seconds
C = [
  (0.30, 1.58, 'Taara lo', 'management', 0.90, 'orange'),
  (1.58, 2.70, 'ekkuva use chese', 'oka screen', 2.56, 'orange'),
  (6.00, 7.25, 'fees collect cheyadam', None, None, None),
  (14.34, 15.45, 'information kosam', None, None, None),
  (15.45, 16.55, 'every single', 'time', 16.30, 'orange'),
  (20.53, 21.90, 'fees ni oka', 'receipt la', 21.15, 'orange'),
  (21.90, 22.70, 'kaakunda', None, None, None),
  (22.82, 24.85, 'management ki oka', 'clear picture', 23.84, 'orange'),
  (26.49, 27.70, 'so money collect cheyadam', None, None, None),
  (27.70, 28.88, 'okkate', 'important kaadu', 28.05, 'orange'),
  (30.45, 31.84, 'instant ga', 'teliyali', 31.15, 'gold'),
  (32.21, 33.05, 'next video lo', None, None, None),
  (34.85, 36.15, 'actual headache ni', 'simplify', 35.22, 'orange', 'cheddam', 35.75),
  (36.15, 37.55, 'ippudaithe', 'Taara gurinchi', 36.75, 'orange'),
  (37.55, 39.05, 'inka details', 'kavali ante', 38.05, 'orange'),
  (39.05, 40.10, 'comment', 'cheyandi', 39.40, 'gold'),
  (40.24, 41.95, 'memu malli', 'contact avtamu', 40.90, 'orange'),
]
caps = []
for c in C:
    s, e, top, big, bat, tone = c[:6]
    g = dict(start=o(s), end=o(e), top=top, y=1290)
    if big: g.update(big=big, bigAt=o(bat), tone=tone)
    if len(c) > 6: g.update(sub=c[6], subAt=o(c[7]))
    caps.append(g)

# ---------------- b-roll beats (source seconds) ----------------
# Real taaraerp.com product screens + Mixkit stock footage, staged in the reference's three looks
# (warm grid paper / peach + orange disc / black rounded card) and its tilted B&W emphasis card.
B = [
  # HOOK: dense b-roll in the first 15s
  dict(kind='screenHook', s=2.62, e=4.36, below='No.1 screen'),
  dict(kind='feesPeach', s=4.70, e=5.62),
  dict(kind='bw', s=6.86, e=8.03, line='okkate work', big='kaadu!'),
  dict(kind='collect', s=8.29, e=9.68, serif='ee month entha', big='collect?'),
  dict(kind='pending', s=9.68, e=11.08, serif='inka entha', big='pending?'),
  dict(kind='dues', s=11.08, e=12.14, serif='evariki', big='due undi?'),
  dict(kind='ledger', s=12.14, e=14.10, serif='ee class nunchi', big='ekkuva', sub='pending undi?'),
  # body
  dict(kind='everyTime', s=15.45, e=16.55, serif='every single', big='time'),
  dict(kind='accounts', s=16.55, e=18.82, serif='accounts team ni', big='adige', sub='situation rakoodadu'),
  dict(kind='logo', s=19.10, e=20.53),
  dict(kind='receipt', s=21.15, e=21.90),
  dict(kind='dashboard', s=24.85, e=26.20, above='clear picture', below='design chesamu'),
  dict(kind='trend', s=28.88, e=30.45, serif='money ekkada', big='stand', sub='avtundo'),
  dict(kind='instant', s=31.00, e=31.84, above='instant ga', below='teliyali'),
  dict(kind='nextVideo', s=33.05, e=34.85, serif='exams tarvata vache', big='headache'),
  dict(kind='siteHero', s=36.75, e=37.55, big='Taara gurinchi'),
]
broll = []
for b in B:
    b = dict(b); b['start'] = o(b.pop('s')); b['end'] = o(b.pop('e'))
    broll.append(b)

# comment CTA floating card over speaker
cta = dict(start=o(39.05), end=o(40.15))

# ---------------- zooms: alternate punch on every jump cut + emphasis punches ----------------
zooms = [dict(at=0, scale=1.22), dict(at=0.12, scale=1.0, ramp=0.45)]
cuts = []
acc = 0
for s, e in KEEP[:-1]:
    acc += e - s; cuts.append(round(acc, 3))
alt = [1.12, 1.0]
for i, c in enumerate(cuts):
    zooms.append(dict(at=c, scale=alt[i % 2]))
for t, sc in [(o(1.92), 1.08), (o(16.30), 1.2), (o(23.84), 1.14), (o(31.15), 1.2), (o(35.22), 1.12), (o(39.40), 1.18), (o(40.90), 1.08)]:
    zooms.append(dict(at=t, scale=sc))
zooms.sort(key=lambda z: z['at'])

# ---------------- SFX (output seconds; file id; gain dB; offset into file) ----------------
sfx = []
def add(t, sid, db, off=0.0):
    sfx.append(dict(t=round(t, 3), id=str(sid), db=db, off=off))

add(0.0, 1468, -9)      # opening air swoosh with the zoom-out
add(0.0, 2297, -16)     # sub rumble bed under the hook
for b in broll:
    st = b['start']; k = b['kind']
    if k == 'screenHook':
        add(st - 1.05, 1492, -8)          # shimmer riser that peaks on the first cut (ref 2.4-2.93)
        add(st, 1133, -10); add(st + 0.2, 2608, -16)
    elif k == 'feesPeach':
        add(st - 0.88, 2903, -5)          # whoosh-impact lands on "Fees"
        add(st + 0.05, 3083, -12); add(st + 0.08, 3005, -12); add(st + 0.18, 3005, -13)
    elif k == 'bw':
        add(st - 0.2, 1481, -9)
    elif k == 'collect':
        add(st, 1133, -10); add(st + 0.02, 166, -15); add(st + 0.3, 2867, -17)
    elif k == 'pending':
        add(st, 2577, -10); add(st + 0.02, 166, -15); add(st + 0.27, 3005, -12)
    elif k == 'dues':
        add(st, 2577, -10); add(st + 0.02, 166, -15)
        for i in range(5): add(st + (7 + i * 3) / 30, 2568, -15)
    elif k == 'ledger':
        add(st, 2577, -10); add(st + 0.02, 166, -15); add(st + 0.1, 2608, -15)
    elif k == 'everyTime':
        add(st - 0.15, 1481, -11); add(st, 2297, -19)
    elif k == 'accounts':
        add(st, 1133, -10); add(st + 12 / 30, 2356, -13); add(st + 1.0, 2356, -14)
    elif k == 'logo':
        add(st - 0.5, 2638, -11); add(st + 0.45, 871, -12)
    elif k == 'receipt':
        add(st, 1464, -11); add(st + 0.03, 3124, -14)
    elif k == 'dashboard':
        add(st, 1133, -10); add(st + 0.05, 1464, -12); add(st + 0.2, 2608, -16)
    elif k == 'trend':
        add(st, 2577, -10); add(st + 0.02, 166, -15); add(st + 0.33, 2867, -17)
    elif k == 'instant':
        add(st, 166, -13); add(st + 14 / 30, 2568, -9); add(st + 0.5, 2867, -15)
    elif k == 'nextVideo':
        add(st - 0.25, 1481, -11); add(st + 0.3, 2580, -13)
    elif k == 'siteHero':
        add(st, 1464, -11); add(st + 0.05, 3124, -14)
add(cta['start'] + 0.05, 3005, -8)
add(cta['start'] + 0.35, 2356, -14)
add(o(KEEP[-1][1]) + 0.02, 2903, -9, 0.6)   # end-card hit
add(o(KEEP[-1][1]) + 0.1, 3083, -13)

# defocus before every full-screen b-roll cut from speaker
defocus = [b['start'] for b in broll if b['kind'] != 'bw']

out = dict(duration=DUR, speechEnd=SPEECH_END, captions=caps, broll=broll, zooms=zooms, sfx=sfx, cta=cta, defocus=defocus, cuts=cuts,
           musicOffset=15.5)
json.dump(out, open(os.path.join(HERE, '..', 'src', 'timeline.json'), 'w'), indent=1)
print('duration', DUR, 'speechEnd', SPEECH_END)
for b in broll: print(f"{b['kind']:14} {b['start']:6.2f}-{b['end']:6.2f}")
