"""Motion-graphic components. Each draws onto a Canvas at a local time lt (s since start)."""
from engine import *

def _icon_x(size, color=RED, bg=(255, 255, 255, 0)):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=color + (255,))
    p = size * 0.3; w = max(3, size // 9)
    d.line((p, p, size - p, size - p), fill=(255, 255, 255, 255), width=w)
    d.line((p, size - p, size - p, p), fill=(255, 255, 255, 255), width=w)
    return im

def _icon_check(size, color=LIME, prog=1.0):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=color + (255,))
    pts = [(size * .27, size * .53), (size * .44, size * .69), (size * .75, size * .35)]
    w = max(4, size // 8)
    if prog > 0:
        seg1 = min(prog * 2, 1); a, b = pts[0], pts[1]
        d.line((a, (a[0] + (b[0] - a[0]) * seg1, a[1] + (b[1] - a[1]) * seg1)), fill=INK + (255,), width=w)
        if prog > .5:
            seg2 = (prog - .5) * 2; a, b = pts[1], pts[2]
            d.line((a, (a[0] + (b[0] - a[0]) * seg2, a[1] + (b[1] - a[1]) * seg2)), fill=INK + (255,), width=w)
    return im

@functools.lru_cache(maxsize=64)
def pill(text, kind="bad", w=760, h=104):
    fill = (120, 14, 20, 225) if kind == "bad" else (16, 18, 20, 220)
    edge = (255, 70, 70, 255) if kind == "bad" else LIME + (255,)
    im = rounded_panel(w, h, h // 2, fill, outline=edge, ow=2)
    pad = 50; d = ImageDraw.Draw(im)
    ic = _icon_x(h - 36) if kind == "bad" else _icon_check(h - 36)
    im.alpha_composite(ic, (pad + 20, pad + 18))
    f = font("xbold", 44); d.text((pad + h + 10, pad + h / 2), text, font=f, fill=(255, 255, 255, 255), anchor="lm")
    return im

def pop_in(lt, dur=0.28):
    """scale & alpha for a springy entrance"""
    if lt < 0: return 0, 0
    return 0.55 + 0.45 * ease_out_back(lt / dur, 2.2), clamp(lt / (dur * 0.5))

def problem_pills(cv, lt, items, x=540, y0=1120, gap=128, out_at=None):
    """items: list of (text, appear_lt)"""
    for i, (txt, ta) in enumerate(items):
        s, a = pop_in(lt - ta)
        if a <= 0: continue
        dx = 0
        if out_at is not None and lt > out_at:
            k = ease_in_cubic((lt - out_at - i * 0.04) / 0.25); dx = -1300 * k; a *= 1 - k
        cv.paste(pill(txt), x + dx - (1 - ease_out_cubic((lt - ta) / 0.3)) * 120, y0 + i * gap, scale=s, alpha=a)

@functools.lru_cache(maxsize=4)
def calendar_card(day="SUN", label="FOUNDERS MEETUP"):
    w, h = 360, 400
    im = rounded_panel(w, h, 36, (250, 250, 247, 255)); pad = 50; d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + 120), 36, fill=RED + (255,)); d.rectangle((pad, pad + 80, pad + w, pad + 120), fill=RED + (255,))
    d.text((pad + w / 2, pad + 62), "THIS", font=font("xbold", 46), fill=(255, 255, 255, 255), anchor="mm")
    d.text((pad + w / 2, pad + 235), day, font=font("black", 150), fill=INK + (255,), anchor="mm")
    d.text((pad + w / 2, pad + 345), label, font=font("xbold", 30), fill=(90, 90, 90, 255), anchor="mm")
    for k in (0.3, 0.7):
        d.ellipse((pad + w * k - 12, pad - 14, pad + w * k + 12, pad + 10), fill=(60, 60, 60, 255))
    return im

def calendar(cv, lt, x=800, y=520, out_at=None):
    if lt < 0: return
    k = ease_out_back(lt / 0.45, 1.6); rot = (1 - ease_out_cubic(lt / 0.5)) * 25 - 6
    a = clamp(lt / 0.15)
    if out_at is not None and lt > out_at:
        q = ease_in_cubic((lt - out_at) / 0.3); a *= 1 - q; y -= 400 * q
    cv.paste(calendar_card(), x, y - (1 - k) * 500, scale=0.95, alpha=a, rot=rot)

def stat(cv, lt, value, label, x, y, dur=0.9, prefix="", suffix="", big=150, out_at=None):
    if lt < 0: return
    v = int(round(value * ease_out_cubic(lt / dur)))
    s, a = pop_in(lt, 0.3)
    if out_at is not None and lt > out_at:
        q = ease_in_cubic((lt - out_at) / 0.25); a *= 1 - q
    num, _ = text_sprite(f"{prefix}{v}{suffix}", "black", big, LIME)
    lab, _ = text_sprite(label, "xbold", 40, WHITE, tracking=6)
    cv.paste(num, x, y, scale=s, alpha=a); cv.paste(lab, x, y + big * 0.62, scale=s, alpha=a)

@functools.lru_cache(maxsize=32)
def chip(text, w=430, h=96):
    im = rounded_panel(w, h, 26, (14, 16, 18, 215), outline=(255, 255, 255, 60), ow=2)
    d = ImageDraw.Draw(im); pad = 50
    d.text((pad + 92, pad + h / 2), text, font=font("xbold", 42), fill=(255, 255, 255, 255), anchor="lm")
    return im

def service_chips(cv, lt, items, out_at=None, cols=((300, 780), ), y0=1060, gap=118):
    for i, (txt, ta) in enumerate(items):
        l = lt - ta
        if l < 0: continue
        x = 300 if i % 2 == 0 else 780; y = y0 + (i // 2) * gap
        s, a = pop_in(l, 0.3)
        if out_at is not None and lt > out_at:
            q = ease_in_cubic((lt - out_at - 0.03 * i) / 0.25); a *= 1 - q; s *= 1 - 0.3 * q
        cv.paste(chip(txt), x, y, scale=s, alpha=a)
        ic = _icon_check(60, LIME, clamp((l - 0.1) / 0.25))
        cv.paste(ic, x - 430 / 2 + 50, y, scale=s, alpha=a)

def browser(cv, lt, x=540, y=400, w=760, h=560, out_at=None):
    """a website assembling itself (b-roll style UI insert)"""
    if lt < 0: return
    k = ease_out_cubic(lt / 0.45); a = clamp(lt / 0.2)
    if out_at is not None and lt > out_at:
        q = ease_in_cubic((lt - out_at) / 0.3); a *= 1 - q; k = 1 + 0.15 * q
    im = rounded_panel(w, h, 28, (248, 248, 246, 255)); d = ImageDraw.Draw(im); p = 50
    d.rounded_rectangle((p, p, p + w, p + 64), 28, fill=(230, 230, 228, 255)); d.rectangle((p, p + 40, p + w, p + 64), fill=(230, 230, 228, 255))
    for i, c in enumerate([(255, 95, 87), (255, 189, 46), (40, 200, 64)]):
        d.ellipse((p + 26 + i * 34, p + 22, p + 46 + i * 34, p + 42), fill=c + (255,))
    d.rounded_rectangle((p + 150, p + 16, p + w - 30, p + 48), 16, fill=(255, 255, 255, 255))
    url = "yourstartup.in"[:int(clamp((lt - 0.3) / 0.6) * 14)]
    d.text((p + 172, p + 32), url, font=font("med", 22), fill=(60, 60, 60, 255), anchor="lm")
    blocks = [((p + 40, p + 100, p + w - 40, p + 160), (20, 20, 22), 0.5),
              ((p + 40, p + 190, p + w * 0.62, p + 300), LIME, 0.75),
              ((p + w * 0.66, p + 190, p + w - 40, p + 300), (225, 225, 225), 0.9),
              ((p + 40, p + 330, p + w * 0.36, p + 480), (235, 235, 235), 1.05),
              ((p + w * 0.39, p + 330, p + w * 0.67, p + 480), (235, 235, 235), 1.15),
              ((p + w * 0.70, p + 330, p + w - 40, p + 480), (235, 235, 235), 1.25)]
    for box, col, ta in blocks:
        q = ease_out_cubic((lt - ta) / 0.3)
        if q <= 0: continue
        x0, y0, x1, y1 = box; d.rounded_rectangle((x0, y0, x0 + (x1 - x0) * q, y1), 14, fill=col + (255,))
    if lt > 0.85:
        d.text((p + 64, p + 245), "Launch day.", font=font("black", 44), fill=INK + (int(255 * clamp((lt - .85) / .3)),), anchor="lm")
    cv.paste(im, x, y + (1 - k) * 140, scale=0.74 * (0.9 + 0.1 * k), alpha=a, rot=(1 - k) * -4)

def notification(cv, lt, x=540, y=470, title="Payment received", body="₹ First revenue unlocked", out_at=None):
    if lt < 0: return
    k = ease_out_back(lt / 0.5, 1.4); a = clamp(lt / 0.15)
    if out_at is not None and lt > out_at:
        q = ease_in_cubic((lt - out_at) / 0.3); a *= 1 - q; y -= 250 * q
    w, h = 900, 190
    im = rounded_panel(w, h, 44, (245, 245, 243, 245)); d = ImageDraw.Draw(im); p = 50
    d.rounded_rectangle((p + 30, p + 40, p + 140, p + 150), 26, fill=(32, 190, 90, 255))
    d.text((p + 85, p + 95), "₹", font=font("inter", 72), fill=(255, 255, 255, 255), anchor="mm")
    d.text((p + 170, p + 70), title, font=font("interb", 44), fill=INK + (255,), anchor="lm")
    d.text((p + 170, p + 128), body, font=font("inter", 36), fill=(70, 70, 70, 255), anchor="lm")
    d.text((p + w - 36, p + 50), "now", font=font("inter", 28), fill=(140, 140, 140, 255), anchor="rm")
    cv.paste(im, x, y - (1 - k) * 260, scale=0.98, alpha=a)

def seats(cv, lt, x=540, y=560, n=10, out_at=None, title="ONLY 10 FOUNDERS"):
    if lt < 0: return
    a = clamp(lt / 0.2)
    if out_at is not None and lt > out_at:
        q = ease_in_cubic((lt - out_at) / 0.3); a *= 1 - q
    t, _ = text_sprite(title, "black", 92, WHITE)
    s, _ = pop_in(lt, 0.35)
    cv.paste(t, x, y, scale=s, alpha=a)
    sub, _ = text_sprite("in this cohort", "serif", 64, LIME, shadow=True)
    cv.paste(sub, x, y + 86, alpha=a * clamp((lt - 0.25) / 0.3))
    r = 25; gap = 88; x0 = x - gap * (n - 1) / 2
    for i in range(n):
        q = ease_out_back((lt - 0.3 - i * 0.07) / 0.3, 2.5)
        if q <= 0: continue
        dot = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0)); dd = ImageDraw.Draw(dot)
        dd.ellipse((4, 4, 4 + 2 * r, 4 + 2 * r), fill=LIME + (255,), outline=(0, 0, 0, 120), width=2)
        cv.paste(dot, x0 + i * gap, y + 190, scale=max(0.01, q), alpha=a)

def rec_overlay(cv, lt, tc0=0.0):
    if lt < 0: return
    a = clamp(lt / 0.15); d = cv.draw(); m = 56; L = 70; c = (255, 255, 255, int(200 * a)); w = 4
    for (x, y, sx, sy) in [(m, m + 140, 1, 1), (W - m, m + 140, -1, 1), (m, H - m - 260, 1, -1), (W - m, H - m - 260, -1, -1)]:
        d.line((x, y, x + sx * L, y), fill=c, width=w); d.line((x, y, x, y + sy * L), fill=c, width=w)
    if int(lt * 2) % 2 == 0: d.ellipse((m + 24, m + 176, m + 50, m + 202), fill=(255, 40, 40, int(255 * a)))
    d.text((m + 62, m + 189), "REC", font=font("xbold", 34), fill=(255, 255, 255, int(230 * a)), anchor="lm")
    t = tc0 + lt; tc = f"00:{int(t // 60):02d}:{int(t % 60):02d}:{int((t % 1) * 30):02d}"
    d.text((W - m - 24, m + 189), tc, font=font("med", 30), fill=(255, 255, 255, int(200 * a)), anchor="rm")

def light_leak(frame, lt, dur=0.9):
    if lt < 0 or lt > dur: return frame
    p = lt / dur; a = math.sin(math.pi * p) * 0.55
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    cx = W * (1.2 - 1.4 * p); cy = H * 0.3
    g = np.exp(-(((xx - cx) / (W * 0.55)) ** 2 + ((yy - cy) / (H * 0.45)) ** 2))
    g = cv2.resize(g, (W, H))[..., None]
    col = np.array([60, 150, 255], np.float32)  # BGR warm orange
    return frame + g * col * a

def end_card(cv, lt):
    if lt < 0: return
    d = cv.draw()
    t1, _ = text_sprite("SUNDAY", "anton", 230, WHITE, shadow=True, tracking=6)
    t2, _ = text_sprite("FOUNDERS MEETUP", "black", 74, LIME)
    t3, _ = text_sprite("Rayalaseema", "serif", 84, WHITE)
    for spr, y, ta in [(t3, 520, 0.0), (t1, 690, 0.12), (t2, 860, 0.3)]:
        s, a = pop_in(lt - ta, 0.35); cv.paste(spr, 540, y, scale=s, alpha=a)
    items = [("Free until your first revenue", 0.55), ("Only 10 founders this cohort", 0.7), ("Website · Marketing · Branding", 0.85)]
    for i, (txt, ta) in enumerate(items):
        s, a = pop_in(lt - ta, 0.3)
        if a > 0: cv.paste(pill(txt, "good", 820, 96), 540, 1060 + i * 120, scale=s, alpha=a)
    s, a = pop_in(lt - 1.15, 0.35)
    if a > 0:
        btn = rounded_panel(640, 120, 60, LIME + (255,), shadow=True)
        ImageDraw.Draw(btn).text((50 + 320, 50 + 60), "DM “FOUNDER” TO JOIN", font=font("black", 44), fill=INK + (255,), anchor="mm")
        pulse = 1 + 0.03 * math.sin(lt * 7) * clamp(lt - 1.4)
        cv.paste(btn, 540, 1500, scale=s * pulse, alpha=a)
