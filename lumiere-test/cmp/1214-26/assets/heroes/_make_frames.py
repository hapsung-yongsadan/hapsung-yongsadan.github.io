# 1214-13 영웅 동작 그림: 9칸 시트(가만히4·달리기4·맞음1) 뒤에 공격3·시전2·쓰러짐3 을 새로 그려 붙임
import sys, os, json, math
from PIL import Image
from collections import Counter
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
OL = (34, 34, 34)
def px(im): return im.load()
def bbox(im):
    p = px(im); w, h = im.size; pts = [(x, y) for x in range(w) for y in range(h) if p[x, y][3]]
    xs = [a for a, _ in pts]; ys = [b for _, b in pts]; return min(xs), min(ys), max(xs), max(ys)
def shear(im, top, split, amt, drop=0):
    """split 위쪽(상체)을 기울임: 맨 위 줄이 amt 칸 이동, split 줄은 0. drop만큼 상체를 아래로."""
    w, h = im.size; p = px(im); o = Image.new('RGBA', (w, h)); q = o.load()
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            if y < split:
                k = (split - y) / max(1, split - top); nx = x + round(amt * k); ny = y + drop
            else: nx, ny = x, y
            if 0 <= nx < w and 0 <= ny < h: q[nx, ny] = c
    return o
def main_colors(im, y0, y1):
    p = px(im); w, _ = im.size; cnt = Counter()
    for y in range(y0, y1):
        for x in range(w):
            c = p[x, y]
            if c[3] and c[:3] != OL: cnt[c[:3]] += 1
    return [c for c, _ in cnt.most_common(4)]
def skin_of(im, top):
    p = px(im); w, _ = im.size; cnt = Counter()
    for y in range(top, top + 8):
        for x in range(w):
            c = p[x, y]
            if c[3] and c[:3] != OL and c[0] > 170 and c[0] > c[2] + 25 and c[1] > 110: cnt[c[:3]] += 1
    return cnt.most_common(1)[0][0] if cnt else (252, 203, 163)
def line(q, w, h, pts, col, outline=True):
    for (x, y) in pts:
        if outline:
            for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
                X, Y = x+dx, y+dy
                if 0 <= X < w and 0 <= Y < h and not q[X, Y][3]: q[X, Y] = OL + (255,)
    for (x, y) in pts:
        if 0 <= x < w and 0 <= y < h: q[x, y] = col + (255,)
def seg(x0, y0, x1, y1):
    n = max(abs(x1-x0), abs(y1-y0), 1); return [(round(x0+(x1-x0)*i/n), round(y0+(y1-y0)*i/n)) for i in range(n+1)]
def arm(im, sh, hand, cloth, skin, thick=2):
    w, h = im.size; o = im.copy(); q = o.load(); pts = []
    for t in range(thick):
        pts += seg(sh[0], sh[1]+t, hand[0], hand[1]+t)
    line(q, w, h, pts, cloth)
    line(q, w, h, [hand, (hand[0], hand[1]+1)], skin, outline=False)
    return o
def torso_y(im, top, split, skin):
    p = px(im); w, _ = im.size; rows = [y for y in range(top, split) if any(p[x, y][3] and p[x, y][:3] == skin for x in range(w))]
    if not rows: return top + round((split - top) * 0.62)
    y = rows[0]
    while y + 1 in rows: y += 1
    return min(split - 2, y + 1)
def side_at(im, y):
    p = px(im); w, _ = im.size; xs = [x for x in range(w) if p[x, y][3]]; return (min(xs), max(xs)) if xs else (5, 10)
def front_edge(im, y):
    p = px(im); w, _ = im.size; xs = [x for x in range(w) if p[x, y][3]]; return (max(xs), min(xs)) if xs else (w//2, w//2)
def stretch(im, top, split, n=1):
    """상체를 위로 n줄 늘림(몸을 쭉 폄)"""
    w, h = im.size; p = px(im); o = Image.new('RGBA', (w, h)); q = o.load()
    mid = (top + split) // 2
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            if y <= mid:
                if 0 <= y - n < h: q[x, y-n] = c
            else: q[x, y] = c
    for x in range(w):   # 늘어난 줄 메우기
        c = p[x, mid]
        for k in range(1, n+1):
            if c[3] and not q[x, mid-k+1][3]: q[x, mid-k+1] = c
    return o
def kneel(im, top, split, bottom, n=3):
    """다리를 접고 상체를 낮춤"""
    w, h = im.size; p = px(im); o = Image.new('RGBA', (w, h)); q = o.load()
    legs = bottom - split
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if not c[3]: continue
            if y < split: ny = y + n; nx = x - (1 if y < split - 4 else 0)
            else:
                k = (y - split) / max(1, legs); ny = split + n + round(k * (legs - n)); nx = x
            if 0 <= nx < w and 0 <= ny < h: q[nx, ny] = c
    return o
def rotate_feet(im, deg, cw, dark=0.0):
    w, h = im.size; x0, y0, x1, y1 = bbox(im); fx, fy = (x0 + x1 + 1) / 2, y1 + 1
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); p = px(im)
    B = 64; o = Image.new('RGBA', (B, B)); q = o.load(); PX, PY = 40, 50
    for X in range(B):
        for Y in range(B):
            dx, dy = X + 0.5 - PX, Y + 0.5 - PY
            sx = ca * dx + sa * dy + fx; sy = -sa * dx + ca * dy + fy
            ix, iy = math.floor(sx), math.floor(sy)
            if 0 <= ix < w and 0 <= iy < h and p[ix, iy][3]:
                c = p[ix, iy]; f = 1 - dark; q[X, Y] = (round(c[0]*f), round(c[1]*f), round(c[2]*f), 255)
    bx0, by0, bx1, by1 = bbox(o); out = Image.new('RGBA', (cw, 28)); bw = bx1 - bx0 + 1
    out.paste(o.crop((bx0, by0, bx1 + 1, by1 + 1)), ((cw - bw) // 2, 28 - (by1 - by0 + 1)))
    return out
def glow(im, pts, col=(255, 244, 190)):
    o = im.copy(); q = o.load(); w, h = o.size
    for (x, y) in pts:
        for dx, dy in ((0,0),(1,0),(0,1),(1,1)):
            if 0 <= x+dx < w and 0 <= y+dy < h: q[x+dx, y+dy] = col + (255,)
        for dx, dy in ((-1,0),(2,0),(0,-1),(1,-1),(0,2),(1,2),(-1,1),(2,1)):
            X, Y = x+dx, y+dy
            if 0 <= X < w and 0 <= Y < h and not q[X, Y][3]: q[X, Y] = (255, 210, 120, 170)
    return o
def build(strip, caster):
    f0 = strip.crop((0, 0, 16, 28)); r0 = strip.crop((64, 0, 80, 28)); r2 = strip.crop((96, 0, 112, 28))
    x0, top, x1, bottom = bbox(f0); hgt = bottom - top + 1; split = bottom - round(hgt * 0.32); shy = top + round(hgt * 0.42)
    cols = main_colors(f0, shy, split); cloth = cols[0] if cols else (120, 120, 140); skin = skin_of(f0, top)
    # 다리는 달리기 칸의 보폭을 빌려옴
    def legs_from(body, legsrc):
        o = Image.new('RGBA', (16, 28)); o.paste(body.crop((0, 0, 16, split)), (0, 0)); o.paste(legsrc.crop((0, split, 16, 28)), (0, split), legsrc.crop((0, split, 16, 28))); return o
    ty = torso_y(f0, top, split, skin); L, Rr = side_at(f0, ty + 1)
    cols = [c for c in main_colors(f0, ty, split) if c != skin]; cloth = cols[0] if cols else cloth
    # 공격: 1 들어올림(뒤로 젖힘, 손을 뒤로) · 2 내려침(앞으로 숙이며 손을 앞으로 뻗음) · 3 마무리(낮게 굽힘)
    a0 = shear(legs_from(f0, r2), top, split, -2)
    a0 = arm(a0, (L, ty + 1), (max(0, L - 2), ty - 1), cloth, skin, 1)
    a1 = shear(legs_from(f0, r0), top, split, 2, 1)
    a1 = arm(a1, (min(15, Rr + 1), ty + 2), (min(15, Rr + 3), ty + 2), cloth, skin, 1)
    a2 = shear(legs_from(f0, r0), top, split, 1, 2)
    a2 = arm(a2, (min(15, Rr), ty + 3), (min(15, Rr + 2), ty + 4), cloth, skin, 1)
    # 시전: 몸을 펴고 두 손을 머리 옆으로 올림 · 두 번째 칸은 손에 빛
    c0 = stretch(f0, top, split, 1)
    c0 = arm(c0, (L, ty), (max(0, L - 2), ty - 3), cloth, skin, 1)
    c0 = arm(c0, (min(15, Rr), ty), (min(15, Rr + 2), ty - 3), cloth, skin, 1)
    c1 = glow(c0, [(max(0, L - 3), ty - 5), (min(14, Rr + 2), ty - 5)])
    # 쓰러짐: 무릎 꿇음 → 뒤로 기움 → 누움(어둡게)
    d0 = kneel(f0, top, split, bottom, 3); d1 = rotate_feet(d0, 45, 28); d2 = rotate_feet(f0, 88, 28, 0.25)
    W = 144 + 48 + 32 + 16 + 56; sheet = Image.new('RGBA', (W, 28)); sheet.paste(strip.crop((0, 0, 144, 28)), (0, 0))
    for i, f in enumerate([a0, a1, a2]): sheet.paste(f, (144 + i*16, 0))
    for i, f in enumerate([c0, c1]): sheet.paste(f, (192 + i*16, 0))
    sheet.paste(d0, (224, 0)); sheet.paste(d1, (240, 0)); sheet.paste(d2, (268, 0))
    return sheet
CAST = {'pyromancer', 'frostwitch', 'archmage', 'bard', 'holyblade', 'nun', 'necro'}
names = []
for fn in sorted(os.listdir(SRC)):
    if not fn.endswith('.png'): continue
    st = Image.open(os.path.join(SRC, fn)).convert('RGBA').crop((0, 0, 144, 28))
    build(st, fn[:-4] in CAST).save(os.path.join(OUT, fn)); names.append(fn[:-4])
print(names)
