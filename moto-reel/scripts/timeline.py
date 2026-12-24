"""Cut list + captions + b-roll + sfx -> work/timeline.json.  All author times are SOURCE seconds; T() maps to the edit."""
import json, os, numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); WK = os.environ.get('MOTO_WORK', ROOT + '/work')
NAME, OLD, NEW = 'YAKEEN', 'Vlogs', 'MOTO VIBES'      # <- page name, change spelling here
# ---- 1. cut list: speech runs, silences removed, 60 ms air in / 90 ms out ----
sp = [x for x in json.load(open(f'{WK}/speech.json')) if not (3.8 < x[0] < 4.5 or x[0] > 137.5)]
sp[0][0] = .95                                       # keep the camera reveal before the first question
KEEP = []
for a, b in sp:
    a, b = a - .06, b + .09
    if KEEP and a - KEEP[-1][1] < .06: KEEP[-1][1] = b
    else: KEEP.append([a, b])
KEEP = [[round(a * 30) / 30, round(b * 30) / 30] for a, b in KEEP]
# repeated lines, false starts and throat clears, taken out of the speech runs (source seconds)
DROP = [(24.30, 25.40),      # "na dream / na dedication" said twice
        (41.32, 42.42),      # "moto reviews / bike reviews" said twice
        (73.42, 76.28),      # false start + throat clear before "ippati nunchi nenu"
        (92.90, 94.05),      # "ippudu, ippudu" stutter before "trending"
        (131.10, 133.36),    # "munduku ..." said three times, last one kept
        (136.55, 137.40)]    # second "definitely"
for x, y in DROP:
    x, y = round(x * 30) / 30, round(y * 30) / 30
    KEEP = [q for a, b in KEEP for q in ([a, min(b, x)], [max(a, y), b]) if q[1] - q[0] > .05]
O = []; o = 0
for a, b in KEEP: O.append(o); o += b - a
SPE = o; END = 2.8; DUR = SPE + END
def T(s):
    for (a, b), o in zip(KEEP, O):
        if s < a: return round(o, 3)
        if s <= b: return round(o + s - a, 3)
    return round(SPE, 3)
# ---- 2. captions: (start, end, "small|KEY|small2", opts). i: italic row, w: white big row ----
P = [
 (1.20, 2.20, 's:anna, em chesthunnav|k:Anna?'),
 (4.80, 5.63, 's:em ledu|k:Bro'),
 (6.85, 8.44, 's:kanisam ante|k:ee Setup|s:kosamu'),
 (8.71, 9.85, 'k:3 Months|s:nunchi nenu'),
 (10.54, 12.02, 's:mottham total|k:ee Room lo'),
 (12.34, 13.89, 'k:Moto Content|s:cheddamani cheppesi'),
 (14.37, 15.55, 's:ee setup ayithe|b:chesthunnanu'),
 (15.55, 18.02, 's:daani gurinche ee setup|k:Ready|s:chesukuntunna'),
 (18.79, 20.35, 's:so anduke na anna, mana|b:{N} Vlogs lo'),
 (20.35, 21.59, 's:asalu posting ye|k:cheyaledu?'),
 (22.25, 22.77, 's:avunu bro'),
 (23.40, 24.30, 'i:idi na|k:Dream'),
 (25.82, 27.05, 's:nenu entho|k:Wait chesi'),
 (27.05, 28.55, 's:okkokka item|k:Online lo'),
 (28.55, 30.27, 's:order pettukoni mari|b:theppinchanu'),
 (30.63, 32.05, 's:even aa|k:Photo|s:ravadaniki kuda'),
 (32.05, 33.70, 's:okkokka photo ki|k:15 Days|s:pattindi'),
 (35.20, 36.73, 's:so dedication|k:enti ante'),
 (36.97, 38.35, 's:ikkada ippudu edaithe|b:chepthunnano'),
 (38.35, 40.01, 's:moto content meeda|k:Dedication'),
 (44.47, 46.75, 's:ivanni, deeni meeda|k:Research|s:chesi'),
 (47.13, 48.44, 's:oka|k:Technical|s:team tho'),
 (48.69, 50.10, 's:and also oka|k:Marketing|s:team tho'),
 (50.10, 51.59, 's:ippudu nenu|b:forward ga'),
 (52.01, 53.09, 'k:Content|s:cheyabothunnanu'),
 (53.56, 55.20, 's:so elaithe|b:{N} Vlogs ni'),
 (55.20, 56.36, 's:meeru andaru|k:Aadarincharo'),
 (56.72, 59.52, 's:ade vidhanga ippudu kuda|k:ade Aadarana|s:tho'),
 (59.96, 61.20, 's:meeku etuvanti|k:Motorbikes|s:meeda'),
 (61.20, 62.70, 's:edaina|k:Doubts unna'),
 (63.12, 64.62, 'k:Technical ga|s:edaina doubts unna'),
 (64.89, 66.20, 's:ledanna meeru edaina|k:Kotha Bandi'),
 (66.20, 67.40, 's:theesukovalani|b:doubt unna'),
 (67.73, 69.95, 's:leda|k:Moto Vlogs|s:paina doubts unna'),
 (69.95, 72.34, 'k:Each & Everything|s:pin to pin'),
 (72.60, 73.38, 'k:Moto Content|s:gurinchi'),
 (76.38, 77.27, 's:ippati nunchi|b:nenu'),
 (78.32, 79.79, 's:mana channel lo ade|k:Post|s:cheyabothunnanu'),
 (80.48, 81.58, 'k:Crazy crazy|s:anna'),
 (82.79, 84.60, 's:ee channel ki kuda intha|k:Dedicated ga'),
 (84.60, 86.96, 's:intha|k:Time|s:theesukoni chesthunna'),
 (87.32, 88.80, 's:especially|k:na Dedication'),
 (89.10, 91.25, 's:and mana|k:Followers ki'),
 (91.78, 92.80, 's:ee|k:Generation|s:lo'),
 (94.12, 94.98, 'k:Trending|s:lo nadusthunna'),
 (95.02, 95.76, 'k:Moto Content'),
 (95.88, 97.06, 's:and|k:Updates|s:gurinchi'),
 (97.41, 100.22, 's:meeku|k:Kothaga|s:ivvali ane uddesham tho'),
]
exec(open(os.path.join(os.path.dirname(__file__), 'part2.py')).read())
P += P2
def cap(s0, s1, spec, y=1060, **kw):
    a, b = T(s0), T(s1); rows = []; toks = []
    for r in spec.replace('{N}', NAME).split('|'):
        st, tx = r.split(':', 1); ws = [dict(t=w) for w in tx.split()]; rows.append(dict(st=st, w=ws)); toks += ws
    L = np.array([len(w['t']) + 1.2 for w in toks]); c = np.concatenate([[0], np.cumsum(L)]) / L.sum()
    for w, q in zip(toks, c): w['o'] = round(a + q * (b - a) * .96, 3)
    d = dict(o0=a, o1=b, y=y, rows=rows); d.update(kw); return d
caps = [cap(*p[:3], **(p[3] if len(p) > 3 else {})) for p in P]
caps.sort(key=lambda c: c['o0'])
for c, n in zip(caps, caps[1:]):
    c['o1'] = n['o0'] if n['o0'] - c['o1'] < .45 else c['o1'] + .25
caps[-1]['o1'] = min(SPE, caps[-1]['o1'] + .3)
# ---- 3. visuals ----
V = []
def vis(kind, s0, s1, clips=None, **k):
    d = dict(kind=kind, o0=T(s0), o1=T(s1), clips=[dict(zip(('c', 'ss'), c[:2]), **(c[2] if len(c) > 2 else {})) for c in (clips or [])]); d.update(k); V.append(d); return d
PL = lambda t, s, x, y: dict(t=t, o=T(s), x=x, y=y)
vis('full', 6.85, 8.60, [('src', 172.2, dict(z=[1.04, 1.16], f=[.5, .5]))], flash=1, cy=1290)
vis('full', 8.65, 10.0, [('src', 160.4, dict(z=[1.12, 1.22], f=[.5, .55]))], cy=1290)
vis('full', 10.54, 12.30, [('src', 151.3, dict(z=[1.0, 1.08], f=[.5, .45]))], cy=1290)
vis('card', 12.34, 14.0, [('41944', 3.4, dict(z=[1.0, 1.1], f=[.42, .5]))])
vis('full', 23.40, 24.30, [('src', 168.4, dict(z=[1.25, 1.42], f=[.5, .45]))])
vis('full', 27.05, 28.00, [('src', 179.2, dict(z=[1.0, 1.08], f=[.5, .6]))], pills=[PL('Insta360 X5', 27.12, 540, 500)])
vis('full', 28.00, 29.05, [('src', 180.8, dict(z=[1.0, 1.08], f=[.5, .6]))], pills=[PL('DJI Osmo Action 6', 28.05, 400, 330), PL('DJI Mic Mini 2', 28.35, 680, 440)])
vis('full', 29.05, 30.45, [('src', 184.45, dict(z=[1.0, 1.08], f=[.5, .5]))], pills=[PL('Riding Helmet', 29.15, 540, 250)])
vis('full', 31.05, 34.0, [('src', 168.35, dict(z=[1.12, 1.30], f=[.5, .42]))], cy=1330)
vis('full', 34.15, 35.80, [('src', 177.65, dict(z=[1.0, 1.08], f=[.5, .5]))], cy=1290)
vis('trio', 40.44, 44.30, h=1130, y=390, clips=[('39920', .0, dict(t='Moto Reviews', o=T(40.50), f=[.4, .42], sp=.45)), ('41929', 1.2, dict(t='Technical', o=T(42.52), f=[.5, .5]))])
vis('card', 47.13, 48.60, [('41935', 1.0, dict(z=[1.0, 1.08], f=[.4, .5]))])
vis('card', 48.69, 50.10, [('src', 156.0, dict(z=[1.0, 1.10], f=[.5, .6]))])
vis('full', 59.96, 61.20, [('39930', 1.0, dict(z=[1.0, 1.1]))], flash=1)
vis('card', 63.10, 64.75, [('41928', 1.5, dict(z=[1.0, 1.08], f=[.38, .55]))])
vis('full', 64.89, 66.40, [('41925', 6.4, dict(z=[1.0, 1.05], f=[.52, .5]))])
vis('card', 67.73, 69.95, [('31974', 3.0, dict(z=[1.0, 1.08], f=[.55, .5]))])
vis('full', 72.55, 74.25, [('41943', 1.6, dict(z=[1.0, 1.10], f=[.42, .5]))])
vis('bw', 80.48, 81.75, [('43090', 1.9, dict(z=[1.0, 1.0], f=[.60, .5], f2=[.52, .5]))])      # he stands still here, so real riding footage carries it
vis('full', 91.78, 95.00, [('39917', 1.0, dict(z=[1.0, 1.08], f=[.42, .5]))], flash=1)
vis('card', 95.02, 95.84, [('41947', 2.2, dict(z=[1.0, 1.08], f=[.5, .45]))])
vis('card', 95.86, 97.20, [('41932', 7.5, dict(z=[1.0, 1.08], f=[.5, .5]))])
VIS2(vis, PL)
V.append(dict(kind='end', o0=round(SPE, 3), o1=round(DUR, 3), clips=[dict(c='src', ss=140.3, z=[1.0, 1.07], f=[.5, .5])], name=NAME, neww=NEW, sub=ENDSUB))
V.sort(key=lambda v: v['o0'])
for v, n in zip(V, V[1:]):
    if abs(n['o0'] - v['o1']) < .16: v['o1'] = n['o0']
# captions sit lower on card stages, and are drawn by the trio/rename scenes themselves
for c in caps:
    m = (c['o0'] + c['o1']) / 2; v = next((v for v in V if v['o0'] <= m < v['o1']), None)
    if v and v['kind'] == 'card' and 'fix' not in c: c['y'] = 1180; c['al'] = 'l'; c['x'] = 140; c['mx'] = 800
    if v and v['kind'] == 'full' and 'fix' not in c: c['y'] = v.get('cy', 1130)
    if v and v['kind'] == 'bw': c['y'] = 270
caps = [c for c in caps if not any(v['kind'] in ('trio', 'rename') and v['o0'] - .05 <= (c['o0'] + c['o1']) / 2 < v['o1'] for v in V)]
for c in caps:                                       # a caption never bleeds into a scene that has its own type
    for v in V:
        if c['o0'] < v['o0'] - .05 < c['o1'] and (v['kind'] in ('trio', 'rename', 'end') or c['o1'] - v['o0'] < .3): c['o1'] = v['o0']
        if v['kind'] == 'card' and c['o0'] < v['o1'] - .1 < c['o1']: c['o1'] = max(c['o0'] + .3, v['o1'])
# ---- 4. speaker framing: smoothed face track, alternating punch-ins ----
f = json.load(open(f'{WK}/face.json')); t = np.array([x[0] for x in f]); g = [x for x in f if x[1] is not None and x[0] > 2.1 and x[4] < 560]
gp = np.array([[x[0], x[1] + x[3] / 2, x[2] + x[4] / 2] for x in g])
def good(i):                                         # drop false detections: far from the local median position
    m = np.abs(gp[:, 0] - gp[i, 0]) < 1.6; d = np.abs(gp[i, 1:] - np.median(gp[m, 1:], 0)); return gp[i, 0] < 40 or (d[0] < 230 and d[1] < 170)
g = [x for i, x in enumerate(g) if good(i)]; gt = [x[0] for x in g]; tr = [np.interp(t, gt, [x[1] + x[3] / 2 for x in g]), np.interp(t, gt, [x[2] + x[4] / 2 for x in g]), np.interp(t, gt, [x[4] for x in g])]
from scipy.signal import medfilt
tr = [gaussian_filter1d(medfilt(q, 5), 2.2) for q in tr]; face = np.stack([t] + tr, 1).round(1).tolist()
shots = []; k = 0; last = -9
for (a, b), o in zip(KEEP, O):
    if o - last > 1.5 or not shots: k += 1; last = o
    h = float(np.median(tr[2][(t >= a) & (t <= b)])) if ((t >= a) & (t <= b)).any() else 300
    base = np.clip((345 if k % 2 else 420) / h, 1.10 if k % 2 else 1.22, 1.34 if k % 2 else 1.55)
    trk = a > 3
    if a > 82: base = max(base, (1.48 if a < 88 else 1.26) if k % 2 else 1.5)      # crop out the floor clutter
    # keep framing level while the punch level is unchanged
    if shots and o != last: base = shots[-1]['z']
    shots.append(dict(s0=a, o0=o, o1=o + b - a, z=float(round(base if trk else 1.03, 3)), track=trk))
punch = [T(x) for x in PUNCH]
# ---- 5. sfx (ids from the house Mixkit library) ----
S = []
def fx(t, i, db, off=0): S.append(dict(t=round(max(0, t), 3), id=str(i), db=db, off=off))
for v in V:
    a, k = v['o0'], v['kind']
    if k == 'full': fx(a - .05, 3005 if not v.get('flash') else 2580, -15 if not v.get('flash') else -13)
    if k == 'card': fx(a - .04, 2356, -17)
    if k == 'bw': fx(a - .12, 2608, -16)
    if k == 'trio':
        for c in v['clips']: fx(c['o'] - .05, 2356, -14)
    for p in v.get('pills', []): fx(p['o'], 2568, -15)
    if k == 'rename': fx(v['strike'] - .05, 2580, -12); fx(v['new2'] - 1.6, 2638, -17); fx(v['new2'] - .06, 1492, -10); fx(v['new2'] + .3, 871, -20)
    if k == 'end': fx(a - .1, 1492, -13)
json.dump(dict(duration=DUR, speechEnd=SPE, keep=KEEP, caps=caps, vis=V, face=face, shots=shots, punch=punch, sfx=S), open(f'{WK}/timeline.json', 'w'), ensure_ascii=False)
print(f'edit {DUR:.1f}s  speech {SPE:.1f}s  cuts {len(KEEP)}  caps {len(caps)}  vis {len(V)}  broll {sum(v["o1"]-v["o0"] for v in V if v["kind"]!="bw"):.0f}s')
