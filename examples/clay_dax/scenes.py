"""Scenes of the clay film (film units 1080x1350). dinner(), brainworld(), endcard()."""
import numpy as np
from clay import Canvas

BLUE, YEL, ORG = (0.25, 0.5, 0.95), (1.0, 0.8, 0.15), (1.0, 0.5, 0.18)
PINK, CREAM, GREY, BEARD = (1.0, 0.45, 0.65), (0.98, 0.93, 0.8), (0.72, 0.74, 0.8), (0.4, 0.22, 0.12)
DARK = (0.1, 0.04, 0.1)

def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def keys(t, ks):
    """ks: [(t,x,y,r)] smoothstep interpolation."""
    if t <= ks[0][0]: return ks[0][1:]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            k = sm((t - a[0]) / (b[0] - a[0])); return tuple(a[i] * (1 - k) + b[i] * k for i in (1, 2, 3))
    return ks[-1][1:]

def limb(c, p0, p1, r, col, uid):
    cx, cy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    L = np.hypot(p1[0] - p0[0], p1[1] - p0[1]); a = np.arctan2(p1[1] - p0[1], p1[0] - p0[0])
    c.blob(cx, cy, L / 2 + r, r, col, rot=a, p=2.6, uid=uid)

def eye(c, x, y, rx, ry, look, pr=0.38, iris=None, lid=0.0, uid=0):
    c.blob(x, y, rx, ry, (0.98, 0.98, 0.95), uid=uid, boil=0.01, gloss=0.5)
    px, py = x + look[0] * rx * 0.45, y + look[1] * ry * 0.45
    if iris is not None: c.blob(px, py, rx * 0.62, rx * 0.62, iris, uid=uid + 1, boil=0.01, gloss=0.6)
    c.blob(px, py, rx * pr, rx * pr, (0.04, 0.02, 0.06), uid=uid + 2, boil=0.01, gloss=0.8)
    if lid > 0.02: c.blob(x, y - ry * (1 - lid), rx * 1.08, ry * lid + 2, (0.6, 0.6, 0.62), uid=uid + 3, boil=0.005, p=3)

def caption(c, txt, sub, t0, t, badge=None, y=1110):
    k = t - t0
    if k < 0: return
    sc = 1 + 0.18 * np.exp(-k * 14) * np.cos(k * 30)
    lines = txt.split('|'); px = (74 if len(lines) == 1 else 62) * sc
    for i, l in enumerate(lines):
        c.text(l, (640 if len(lines) > 1 else 610) if badge else 540, y + i * 76 + (0 if len(lines) > 1 else 24), px, col=(1, 0.97, 0.88), stroke=(0.1, 0.04, 0.16), sw=0.12, rot=np.deg2rad(-1.2 if i == 0 else 0.8))
    if badge:
        c.blob(110, y + 24, 66 * sc, 66 * sc, (1, 0.45, 0.12), uid=900)
        c.text(badge, 110, y + 24, 50 * sc, col=(1, 1, 1), stroke=(0.4, 0.1, 0.02), sw=0.1)

def dinner(c, t, closing=False):
    f = c.f
    c.fill((0.10, 0.26, 0.34), (0.22, 0.42, 0.42))
    zk = 0.0 if closing else sm((t - 11.75) / 0.25) * (1 - sm((t - 13.1) / 0.3))
    # wall dots (clay pellets)
    r = np.random.default_rng(3)
    for i in range(22):
        c.blob(r.uniform(40, 1040), r.uniform(60, 640), 26, 26, (0.16, 0.34, 0.4), uid=700 + i, boil=0.02)
    bob = np.sin(t * 6.0) * 4
    # window moon
    c.blob(920, 330, 85, 85, (1.0, 0.95, 0.7), uid=60, gloss=0.2)
    # expert head path
    if closing: hx, hy, hr = 770, 592 + np.sin(t * 5) * 5, 0.12 * np.sin(t * 2.4)
    else:
        hx, hy, hr = keys(t, [(0, 770, 590, 0), (10.0, 770, 590, 0), (10.55, 770, 470, 0.05), (11.2, 650, 440, -0.6), (11.62, 925, 720, 0.65), (11.66, 925, 722, 0.65), (13.5, 930, 728, 0.7)])
        if t < 10: hy += np.sin(t * 5) * 4
        if 10.0 < t < 11.2: hx += np.sin(t * 40) * 6
    poke = max([np.exp(-abs(t - p) * 18) for p in (5.6, 6.4)]) if 4.6 < t < 7 else 0
    cracked = (not closing) and t >= 11.66
    hole = (not closing) and t >= 12.3
    if zk > 0:
        c.z = 1 + 0.95 * zk; c.ox, c.oy = (540 - hx * c.z) * zk + 0 * (1 - zk), (620 - hy * c.z) * zk
    # --- Bob (left)
    c.shadow(290, 930, 190, 40)
    c.blob(290, 830 + bob * 0.4, 150, 205, BLUE, uid=1)
    # --- expert body and neck
    c.shadow(770, 930, 190, 40)
    c.blob(770, 835, 152, 212, ORG, uid=2)
    if abs(hx - 770) > 20 or abs(hy - 590) > 40:
        p0, p1 = (770, 720), (hx, hy + 60)
        limb(c, p0, p1, 58, ORG, 3)
    # expert head
    sq = 1 - 0.1 * poke
    c.blob(hx, hy, 120 / sq, 128 * sq, ORG, rot=hr, uid=4)
    ca, sa = np.cos(hr), np.sin(hr)
    def hl(dx, dy): return hx + dx * ca - dy * sa, hy + dx * sa + dy * ca
    talk = 7.6 < t < 9.8 or (closing and 27.4 < t < 29.4)
    # bun hair (brain lumps)
    if not hole:
        for i, (dx, dy, rr) in enumerate([(-45, -118, 52), (48, -126, 56), (0, -160, 56), (-8, -120, 50)]):
            x, y = hl(dx, dy); c.blob(x, y, rr, rr * 0.92, (0.82, 0.55, 0.85), uid=10 + i)
    # beard, glasses, eyes
    x, y = hl(0, 82); c.blob(x, y, 86, 56, BEARD, rot=hr, uid=14)
    mo = 0.25 + 0.75 * abs(np.sin(t * 11)) if talk else (1.0 if 9.9 < t < 11.7 and not closing else 0.1)
    x, y = hl(0, 86); c.blob(x, y, 30, 8 + 24 * mo, (0.55, 0.08, 0.14), rot=hr, uid=15, boil=0.02)
    wide = (not closing) and 9.9 < t < 12.4
    for sgn in (-1, 1):
        x, y = hl(sgn * 36, -10)
        if closing: eye(c, x, y, 28, 30, (0, 0), pr=0.18, iris=(0.2, 0.9, 0.95), uid=20 + sgn)
        elif cracked: eye(c, x, y, 28, 30, (np.sin(t * 30), np.cos(t * 30)), pr=0.5, uid=20 + sgn)
        else: eye(c, x, y, 28 + 6 * wide, 31 + 8 * wide, (-0.5, 0.2), pr=0.25 if wide else 0.4, uid=20 + sgn)
        c.blob(x, y, 42, 42, (0.1, 0.1, 0.12), ring=0.84, uid=30 + sgn, boil=0.006, flat=True)
    # sweat
    if 4.4 < t < 11.6 and not closing:
        for k in range(2):
            ph = (t * 1.6 + k * 0.5) % 1
            x, y = hl(95 + k * 20, -60 + ph * 120); c.blob(x, y, 14, 22, (0.5, 0.8, 1.0), uid=40 + k)
    # crack, lid, brain
    if cracked and not closing:
        k = t - 11.66; zig = [(-10, -118), (22, -80), (-18, -42), (20, 0), (-12, 40), (14, 90)]
        n = int(np.clip(k / 0.35, 0, 1) * (len(zig) - 1)) + 1
        c.line([hl(a, b) for a, b in zig[:n + 0]], 16, DARK)
        if not hole and k > 0.15:
            c.line([hl(a - 36, b + 6) for a, b in zig[1:n]], 11, DARK); c.line([hl(a + 40, b - 4) for a, b in zig[2:n]], 11, DARK)
    if hole and not closing:
        k = t - 12.3
        x, y = hl(0, -78); c.blob(x, y, 108, 56, (0.25, 0.08, 0.15), rot=hr, uid=50)
        swell = sm((t - 13.0) / 0.4) * 250
        g = 70 + 10 * np.sin(k * 9) * np.exp(-k) + 22 * min(k, 0.7) + swell
        x, y = hl(0, -135 - 30 * min(k, 0.7) + swell * 0.3); c.blob(x, y, g * 1.15, g, PINK, uid=51)
        for i in range(3): c.blob(x - 40 + i * 40, y + (i - 1) * 8 - 10, g * 0.34, g * 0.3, (1.0, 0.65, 0.78), uid=52 + i)
        for i in range(9):   # gloop flung out of the pot, falling in an arc
            tk = k - 0.05 - i * 0.07
            if tk <= 0 or t > 13.25: continue
            sgn = -1 if i % 2 else 1; vx, vy = sgn * (150 + 55 * (i % 4)), -520 - 40 * (i % 3)
            bx0, by0 = hl(0, -105); c.blob(bx0 + vx * tk, by0 + vy * tk + 1000 * tk * tk, 26 + 5 * (i % 3), 22 + 4 * (i % 3), PINK if i % 2 else (1.0, 0.65, 0.78), uid=70 + i, boil=0.03)
        for i, dx in enumerate((-90, 85)):   # drips down the head
            x2, y2 = hl(dx * 1.1, -40 + 130 * min(1, k * 1.2) * (1 + 0.2 * i)); c.blob(x2, y2, 20, 26 + 34 * k, PINK, uid=56 + i)
        lk = k * 1.0
        x, y = hl(-60 - 400 * lk, -150 - 650 * lk + 900 * lk * lk); c.blob(x, y, 100, 46, ORG, rot=hr - 4.0 * lk, uid=58)
    if closing:   # taped head
        c.line([hl(-100, -50), hl(100, 40)], 34, (0.9, 0.82, 0.6)); c.line([hl(100, -50), hl(-100, 40)], 34, (0.9, 0.82, 0.6))
        c.blob(*hl(0, -112), 70, 40, ORG, rot=hr, uid=59)
    # --- Bob head, hat, face
    bx, by = 290, 575 + bob
    c.blob(bx, by, 125, 128, BLUE, uid=5)
    c.blob(bx, by - 105, 122, 66, YEL, uid=6); c.blob(bx, by - 62, 160, 24, YEL, uid=7); c.blob(bx, by - 128, 38, 24, (1.0, 0.92, 0.45), uid=8)
    look = (0.9, 0.1) if not (cracked and not closing) else (0, 0)
    stun = cracked and not closing
    for sgn in (-1, 1): eye(c, bx + sgn * 38, by - 5, 32 + 5 * stun, 38 + 8 * stun, look, pr=0.4 if not stun else 0.2, uid=70 + sgn, lid=0.45 if (7.6 < t < 9.8 and not closing) else 0)
    c.blob(bx, by + 28, 22, 18, (0.4, 0.65, 1.0), uid=9)
    bt = 0.25 + 0.7 * abs(np.sin(t * 9)) if (0.2 < t < 3.6 or 4.6 < t < 7 or 10 < t < 11.6 or (closing and 25 < t < 27)) else 0.12
    if stun: bt = 1.0
    c.blob(bx, by + 78, 44, 8 + 26 * bt, (0.55, 0.08, 0.14), uid=11, boil=0.02)
    # Bob hand + arm
    sh = (385, 750)
    if closing: hand = (440 + 8 * np.sin(t * 6), 610)
    elif t < 3.8: hand = (470 + 22 * np.sin(t * 7), 600 - abs(np.sin(t * 7)) * 20)
    elif t < 9.9:
        hand = keys(t, [(3.8, 470, 600, 0), (4.6, 640, 650, 0), (7.4, 640, 650, 0), (7.9, 335, 700, 0), (9.9, 335, 700, 0)])[:2]
        if 4.6 < t < 7: hand = (hand[0] + 70 * poke, hand[1] - 20 * poke)
    elif t < 11.7: hand = (hx - 95, hy + 35)
    else: hand = (330, 680 + 5 * np.sin(t * 20))
    limb(c, sh, hand, 40, BLUE, 80); c.blob(hand[0], hand[1], 52, 48, BLUE, uid=81)
    if closing: c.blob(hand[0] + 16, hand[1] - 56, 20, 36, BLUE, rot=0.2, uid=82)   # thumb up
    if 4.4 < t < 9.8 and not closing and not (7.6 < t < 7.9):
        fx, fy = hand
        if t >= 7.9: fx, fy = 0, 0
        else:
            limb(c, (fx - 90, fy + 90), (fx + 30, fy - 20), 9, (0.82, 0.84, 0.9), 83)
            for j in (-1, 0, 1): limb(c, (fx + 30 + j * 12, fy - 20 - abs(j) * 0 - 4), (fx + 62 + j * 14, fy - 52), 5, (0.82, 0.84, 0.9), 84 + j)
    # --- table top
    c.blob(540, 905, 470, 72, (0.86, 0.34, 0.24), p=6, uid=90, boil=0.004)
    for i in range(6): c.blob(120 + i * 165, 905, 40, 20, (0.96, 0.9, 0.82), p=3, uid=91 + i, boil=0.004, alpha=0.9, flat=True)
    c.blob(290, 912, 112, 22, CREAM, uid=100, boil=0.004); c.blob(770, 912, 112, 22, CREAM, uid=101, boil=0.004)
    # Beep
    ex = (0.5 + 0.5 * np.sin(t * 3)) * 0
    yb = 800 - (30 * np.exp(-((t * 2) % 1) * 5) if closing else 0)
    if closing and t > 24: yb = 780
    c.blob(505, yb, 88, 82, GREY, p=4, uid=102); c.blob(505, yb - 108, 12, 40, GREY, uid=103); c.blob(505, yb - 150, 18, 18, (1, 0.3, 0.3), uid=104)
    blink = (t % 2.3) < 0.14
    for sgn in (-1, 1): c.blob(505 + sgn * 30, yb - 15, 18, 3 + 17 * (not blink), (0.35, 0.95, 1.0) if not closing else (0.45, 1, 0.5), p=4, uid=105 + sgn, boil=0.01, gloss=0.1)
    c.blob(505, yb + 30, 30, 5 + (10 if (closing and t > 25) else 0), (0.2, 0.2, 0.25), p=3, uid=108, boil=0.01)
    # candle + flame
    c.blob(640, 835, 27, 70, (0.98, 0.92, 0.78), p=4, uid=109)
    fl = 1 + 0.25 * np.sin(t * 17) + 0.15 * np.sin(t * 29)
    c.blob(640 + 3 * np.sin(t * 13), 745, 16, 30 * fl, (1.0, 0.6, 0.1), uid=110, boil=0.04, gloss=0.1)
    c.blob(640 + 3 * np.sin(t * 13), 752, 8, 17 * fl, (1.0, 0.95, 0.5), uid=111, boil=0.04, gloss=0.1)
    # phone mockup (closing)
    if closing and t > 24.5:
        k = 0.8 * sm((t - 24.5) / 0.35); ph = (650, 740)
        c.blob(*ph, 130 * k, 210 * k, (0.97, 0.97, 1.0), p=5, uid=120, flat=True)
        c.blob(ph[0], ph[1] - 130 * k, 108 * k, 26 * k, (0.4, 0.3, 0.95), p=4, uid=121, flat=True)
        c.blob(ph[0], ph[1] + 20 * k, 96 * k, 46 * k, (0.8, 0.85, 1.0), p=4, uid=122, flat=True)
        c.blob(ph[0], ph[1] + 130 * k, 80 * k, 26 * k, (0.25, 0.8, 0.45), p=4, uid=123, flat=True)
        if t > 25.1: c.line([(ph[0] - 20, ph[1] + 104), (ph[0] - 5, ph[1] + 117), (ph[0] + 22, ph[1] + 90)], 9, (1, 1, 1))
    # table front
    c.blob(540, 1000, 462, 92, (0.7, 0.24, 0.18), p=8, uid=130, boil=0.004)
    c.blob(540, 962, 470, 20, (0.88, 0.4, 0.28), p=6, uid=131, boil=0.004)
    # question marks (beat 2), bubble (beat 3)
    if 4.8 < t < 7.6 and not closing:
        for i in range(3):
            ph = (t * 1.1 + i * 0.33) % 1
            c.text('?', 790 + (i - 1) * 90 + 20 * np.sin(t * 4 + i), 430 - ph * 150, 90 * (0.5 + ph * 0.6), col=(1, 0.85, 0.2), rot=0.2 * np.sin(t * 5 + i))
    if 7.6 < t < 9.8 and not closing:
        c.blob(800, 330, 180, 70, CREAM, p=3, uid=140); c.blob(700, 400, 22, 22, CREAM, uid=141); c.blob(670, 430, 12, 12, CREAM, uid=142)
        c.text('1 + 1 = 2', 800, 330, 66, col=(0.2, 0.1, 0.3), stroke=(1, 0.97, 0.9), sw=0.0)
    c.z, c.ox, c.oy = 1.0, 0.0, 0.0
    # captions
    if not closing:
        if t < 4.2: caption(c, 'Invite him to dinner', '', 0.0, t, '1/3')
        elif t < 7.5: caption(c, 'Pick his brain', '', 4.2, t, '2/3')
        elif t < 10.0: caption(c, 'Ask him first principles', '', 7.5, t, '3/3')
        elif t < 11.66: caption(c, 'Crack his skull open|against the corner of a', '', 10.0, t, '4/3')
        elif t < 13.2: c.text('TABLE', 540, 1120, 170 * (1 + 0.25 * np.exp(-(t - 11.66) * 8)), col=(1, 0.3, 0.1), stroke=(1, 1, 0.9), sw=0.1, rot=0.06 * np.sin(t * 60) * np.exp(-(t - 11.66) * 3))
        # title
        ty = 150 - 220 * sm((t - 3.6) / 0.5)
        if ty > -90: c.text('PICK HIS BRAIN', 540, ty, 118, col=(1, 0.93, 0.6), stroke=(0.35, 0.1, 0.5), sw=0.11, rot=0.015 * np.sin(f * 2.1))
    else:
        if 24.6 < t < 27.3: caption(c, 'Hand the agent|the context', '', 24.6, t)
        elif t >= 27.3: caption(c, '"Thanks for dinner!"', '', 27.3, t)
    return

def brainworld(c, t):
    k = t - 14.0
    c.fill((0.45, 0.1, 0.45), (0.9, 0.35, 0.6))
    cx, cy = 540, 640
    zoom = np.exp(0.06 * k)
    # lobes
    for i in range(9):
        a = i / 9 * 2 * np.pi + 0.3 * np.sin(t * 1.3 + i)
        rad = 230 * zoom + 40 * np.sin(t * 3 + i)
        x, y = cx + np.cos(a) * rad * 1.05, cy + np.sin(a) * rad * 0.8
        c.blob(x, y, 210 * zoom, 190 * zoom, (1.0, 0.45 + 0.1 * np.sin(i), 0.65), uid=200 + i, boil=0.018)
    c.blob(cx, cy, 300 * zoom, 260 * zoom, (1.0, 0.55, 0.72), uid=210, boil=0.02)
    for i in range(7):
        a = i * 0.9 + t * 0.4; pts = [(cx + np.cos(a + s * 0.5) * (60 + s * 55) * zoom, cy + np.sin(a + s * 0.5) * (60 + s * 55) * 0.85 * zoom) for s in range(6)]
        c.line(pts, 10, (0.6, 0.15, 0.4))
    # flying pages and mockups
    items = []
    for i in range(9):
        t0 = 15.2 + i * 0.62; life = 2.9; kk = (t - t0) / life
        if 0 <= kk <= 1:
            ang = i * 2.4 + 0.5; d = 80 + 760 * kk ** 1.4; sc = 0.35 + 1.5 * kk
            items.append((i, cx + np.cos(ang) * d, cy + np.sin(ang) * d * 1.1, sc, ang + kk * 4, i % 2 == 1))
    for i, x, y, sc, rot, mock in items:
        if not mock:
            c.blob(x, y, 150 * sc, 195 * sc, CREAM, rot=rot, p=5, uid=300 + i, flat=True)
            for j in range(5): limb(c, (x - (90 * sc) * np.cos(rot) - (-110 + j * 45) * sc * -np.sin(rot) * 0, y), (x, y), 1, CREAM, 0) if False else None
            c.blob(x, y - 130 * sc * np.cos(rot) * 0.6, 100 * sc, 14 * sc, (0.2, 0.2, 0.4), rot=rot, p=3, uid=310 + i, flat=True)
        else:
            c.blob(x, y, 130 * sc, 205 * sc, (0.97, 0.97, 1.0), rot=rot, p=5, uid=320 + i, flat=True)
            c.blob(x, y - 140 * sc * np.cos(rot) * 0.6, 108 * sc, 24 * sc, (0.4, 0.3, 0.95), rot=rot, p=4, uid=330 + i, flat=True)
            c.blob(x, y + 10 * sc, 96 * sc, 50 * sc, (0.75, 0.85, 1.0), rot=rot, p=4, uid=340 + i, flat=True)
    # eyes
    r = np.random.default_rng(5)
    colors = [(0.2, 0.8, 0.4), (0.25, 0.55, 1.0), (1.0, 0.7, 0.1), (0.8, 0.2, 0.9)]
    for i in range(44):
        t0 = 14.3 + i * 0.2; px = r.uniform(80, 1000); py = r.uniform(220, 1100); rr = r.uniform(42, 100); col = colors[i % 4]
        kk = t - t0
        if kk < 0: continue
        g = sm(kk / 0.2) * (1 + 0.12 * np.exp(-kk * 6) * np.cos(kk * 25))
        x, y = cx + (px - cx) * zoom ** 0.5, cy + (py - cy) * zoom ** 0.5
        look = (np.sin(t * 2 + i), np.cos(t * 1.6 + i * 1.7)); blink = ((t * 0.9 + i * 0.37) % 3.1) < 0.12
        eye(c, x, y, rr * g, rr * 0.82 * g, look, pr=0.4 + 0.1 * np.sin(t * 5 + i), iris=col, lid=0.8 if blink else 0, uid=400 + i * 5)
    if t >= 22.2:   # one mockup holds centre and grows, matches the phone Beep holds
        kk = sm((t - 22.2) / 1.8)
        c.blob(650, 740, 104 + 46 * (1 - kk), 168 + 42 * (1 - kk), (0.97, 0.97, 1.0), p=5, uid=360, flat=True)
        c.blob(650, 636, 86, 21, (0.4, 0.3, 0.95), p=4, uid=361, flat=True)
        c.blob(650, 756, 77, 37, (0.8, 0.85, 1.0), p=4, uid=362, flat=True)
        c.blob(650, 844, 64, 21, (0.25, 0.8, 0.45), p=4, uid=363, flat=True)

def dreamcaps(c, t):
    for w, a, end in (('THE SPEC', 15.6, 17.6), ('THE MOCKUPS', 17.6, 19.8), ('THE CONTEXT', 20.0, 22.2)):
        if a <= t < end: caption(c, w, '', a, t)

def endcard(c, t, lines=None):
    import json, os
    cr = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'credits_lines.json')))
    c.fill((0.03, 0.03, 0.04), (0.03, 0.03, 0.04))
    sz = 62; y = 300; ink = (0.96, 0.95, 0.92); org = (1, 0.35, 0.12)
    c.text(cr['title'], 540, y, sz * 2.3, col=org, stroke=org, sw=0); y += 150
    for l in cr['lines']: c.text(l, 540, y, sz * 0.82, col=ink, stroke=ink, sw=0, font='Bold'); y += 80
    y += 40
    c.text(cr['org'], 540, y, sz * 1.1, col=org, stroke=org, sw=0); y += 100
    c.text(cr['site'], 540, y, sz * 1.5, col=ink, stroke=ink, sw=0); y += 90
    c.text(cr['repo'], 540, y, sz * 0.9, col=ink, stroke=ink, sw=0, font='Bold')
