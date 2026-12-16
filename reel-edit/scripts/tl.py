"""Edit decision list + motion timeline. All speech-driven times are written in SOURCE
seconds (from the word timings) and mapped to OUTPUT seconds here, so the cut is the
single source of truth for picture, graphics and sound."""
import json, sys

FPS = 30
SRC = "/root/.claude/uploads/f3a5e227-1bd9-590d-a534-c32c09963aaa/f74a23e6-ruffcut_1-1.mp4"
# kept source ranges (silences at the three jump cuts tightened)
SEGS = [(0.00, 4.04), (4.26, 9.36), (9.62, 16.80), (17.02, 28.12)]
# face anchor per source range (normalised), measured on grid frames
ANCH = [(0.58, 0.49), (0.50, 0.50), (0.57, 0.49), (0.55, 0.50)]
HOLD = 0.80  # end-card hold after the last source frame

def o(s):
    """source time -> output time"""
    acc = 0.0
    for a, b in SEGS:
        if s < a:
            return acc
        if s <= b:
            return acc + (s - a)
        acc += b - a
    return acc

def seg_bounds_out():
    acc, out = 0.0, []
    for a, b in SEGS:
        out.append((acc, acc + b - a, a))
        acc += b - a
    return out

SRC_END_OUT = o(28.12)
DUR = round(SRC_END_OUT + HOLD, 3)

# ---------------- main-camera shots (output time) ----------------
# (t0, z_start, z_end). z is relative to the full 4K frame (1.0 = whole frame).
SHOTS = [
    (0.0, 1.30, 1.08, "intro"),
    (o(1.28), 1.20, 1.25, ""),
    (o(2.16), 1.10, 1.10, "card"),
    (o(3.20), 1.34, 1.27, ""),
    (o(4.26), 1.10, 1.10, "card"),
    (o(5.50), 1.06, 1.13, ""),
    (o(7.86), 1.24, 1.29, ""),
    (o(9.62), 1.10, 1.10, "card"),
    (o(11.00), 1.08, 1.15, ""),
    (o(14.85), 1.20, 1.25, ""),
    (o(17.02), 1.03, 1.08, ""),
    (o(19.92), 1.22, 1.28, ""),
    (o(24.10), 1.07, 1.12, ""),
    (o(25.02), 1.24, 1.29, ""),
    (o(26.70), 1.10, 1.10, "card"),
]
# b-roll: (out_start, out_end, file, clip_in, crop_cx, z0, z1)
BROLL = [
    (o(12.90), o(14.85), "broll/1817.mp4", 8.35, 0.66, 1.00, 1.07),
    (o(18.16), o(19.92), "broll/31413.mp4", 7.90, 0.42, 1.04, 1.12),
    (o(22.52), o(24.10), "broll/30013.mp4", 2.70, 0.62, 1.00, 1.06),
]
# whip transitions at these cut points (b-roll in/out)
WHIPS = [o(12.90), o(14.85), o(18.16), o(19.92), o(24.10)]
# radial zoom-blur punch moments (cut points into a tighter/looser framing)
PUNCH = [o(1.28), o(3.20), o(7.86), o(14.85), o(19.92), o(25.02), o(22.52)]
# camera shakes (t, amplitude px)
SHAKE = [(o(3.66), 16), (o(22.52), 18), (o(20.80), 7)]

def main_z(t):
    """zoom + anchor for the main camera at output time t."""
    i = max(k for k, s in enumerate(SHOTS) if s[0] <= t + 1e-9)
    t0, za, zb, kind = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR
    u = min(max((t - t0) / max(t1 - t0, 1e-6), 0), 1)
    if kind == "intro":
        k = min((t - t0) / 0.62, 1.0)
        e = 1 - (1 - k) ** 4  # ease-out quart
        z = 1.30 + (1.08 - 1.30) * e if k < 1 else 1.08 + 0.02 * (t - t0 - 0.62) / max(t1 - t0 - 0.62, 1e-6)
    else:
        e = u * u * (3 - 2 * u)
        z = za + (zb - za) * (0.35 * u + 0.65 * e)
    return z

def anchor_for_src(s):
    for (a, b), an in zip(SEGS, ANCH):
        if s <= b + 1e-6:
            return an
    return ANCH[-1]

def out_to_src(t):
    acc = 0.0
    for a, b in SEGS:
        L = b - a
        if t < acc + L - 1e-9:
            return a + (t - acc)
        acc += L
    return SEGS[-1][1] - 0.001  # hold: freeze last frame

if __name__ == "__main__":
    # everything the overlay layer needs, in OUTPUT seconds
    W = {k: o(v) for k, v in dict(
        if_=0.00, we=0.18, were=0.42, your=0.70, biz=0.92, mkt=1.28, team=1.72,
        three=2.16, things=2.72, assalu=3.20, miss=3.66,
        first=4.34, brand=4.54, identity=4.82, card1_out=5.50,
        p1_your=5.60, p1_biz=5.84, p1_what=6.38, p1_show=7.16, p1_not=7.54,
        why=7.86, special=8.36, weshow=8.82,
        second=9.75, personal=10.10, branding=10.62, card2_out=11.00,
        p_your=11.00, product=11.28, promoting=11.86, along=12.52,
        fb_theprod=13.24, fb_behind=13.72, founder=14.14,
        strong=14.94, identity2=15.60, create=16.06,
        third=17.06, content=17.26, strategy=17.80,
        just=18.20, views=18.56, v_for=18.88, reels=19.10, make=19.42, dont=19.70,
        right=19.94, audience=20.38, target=20.80,
        t_biz=21.98, trust=22.52, build=22.90,
        because=24.16, marketing=25.02, isnt=25.72, seen=25.84, seen_not=26.44,
        end=26.70, remembered=27.10, underline=27.45,
    ).items()}
    W["dur"] = DUR
    W["src_end"] = SRC_END_OUT
    W["broll"] = [[b[0], b[1]] for b in BROLL]
    W["card"] = [[o(2.16), o(3.20)], [o(4.26), o(5.50)], [o(9.62), o(11.00)], [o(26.70), DUR + 1]]
    json.dump(W, open(sys.argv[1], "w"), indent=1)
    print("DUR", DUR, "frames", int(round(DUR * FPS)))
    for k, v in W.items():
        if isinstance(v, float):
            print(f"{k}={v:.3f}", end="  ")
    print()
