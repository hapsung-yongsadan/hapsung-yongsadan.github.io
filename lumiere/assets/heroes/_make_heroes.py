from PIL import Image, ImageDraw, ImageFont
import json, os
AT = Image.open('/home/claude/hapsung-yongsadan.github.io/lumiere/assets/dungeon.png').convert('RGBA')
A = json.load(open('/home/claude/hapsung-yongsadan.github.io/lumiere/assets/atlas.json'))['f']
OUT = '/home/claude/hapsung-yongsadan.github.io/lumiere/assets/heroes'
H = lambda s: tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
# id, 이름, 클래스명, 바탕 몸, 색 바꾸기(원래색:새색), 장식
HEROES = [
 ('paladin','성기사','성기사','knight_m',{'72d6ce':'ece8dc','417089':'c9a24a','fdf7ed':'ffe27a','da4e38':'4a8ad8','ee8e2e':'8ac4ff'},None),
 ('shieldman','방패병','방패병','dwarf_m',{'da4e38':'8a5a2a','e46e33':'b07838','7b8994':'c08a3a','775c55':'5a3a1e'},None),
 ('guardian','철벽 수호자','철벽 수호자','knight_m',{'72d6ce':'868c98','417089':'4a505c','fdf7ed':'d0d4dc','da4e38':'b02a2a','ee8e2e':'e8503a'},None),
 ('swordsman','검사','검사','elf_m',{'facb3e':'c4642e','ee8e2e':'8e3a1a','4ba747':'bcc4d0','3d734f':'7a8494','314152':'5a3a22','5698cc':'3fa04a'},'scarf'),
 ('holyblade','성검사','성검사','knight_f',{'72d6ce':'eef0f4','417089':'a8b0c4','fdf7ed':'ffffff','dc4a7b':'d8dcf0','f78697':'b8b0e8'},None),
 ('dragonknight','용기사','용기사','knight_m',{'72d6ce':'d03c2e','417089':'7a1e1e','fdf7ed':'ffb04a','da4e38':'ff7a2a','ee8e2e':'ffd04a'},None),
 ('rogue','도적','도적','elf_m',{'facb3e':'2e4444','ee8e2e':'1a2828','4ba747':'2f6060','3d734f':'1e3c3c','314152':'182222','5698cc':'4ad8c8','e2b694':'2a2a2a'},'mask'),
 ('bladedancer','칼날무희','칼날무희','elf_f',{'facb3e':'a050e0','ee8e2e':'6a2a9a','da4e38':'e8b0ff','4ba747':'a855d0','3d734f':'6a2a8a','5698cc':'d070ff'},None),
 ('nightcrow','밤까마귀','밤까마귀','elf_m',{'facb3e':'eeeef4','ee8e2e':'b0b0c4','4ba747':'3a3038','3d734f':'221a20','314152':'8a1e26','5698cc':'e03030','e2b694':'2a2a2a'},'mask'),
 ('pyromancer','화염술사','화염술사','elf_m',{'facb3e':'ffa830','ee8e2e':'e86018','4ba747':'c8382a','3d734f':'8a1e18','314152':'5a2a10','5698cc':'ffb040'},None),
 ('frostwitch','서리마녀','서리마녀','wizzard_f',{'5698cc':'8cc8f0','5956bd':'4a80cc','fdf7ed':'e2f2ff','d3bfa9':'a8c8e8','b58057':'f6dccb','8a503e':'dcb8a0'},'frost'),
 ('archmage','대마도사','대마도사','wizzard_f',{'5698cc':'3a52a0','5956bd':'26336a','fdf7ed':'4a3f86','d3bfa9':'342c66','b58057':'f4cdb0','8a503e':'dba585'},'stars'),
 ('hunter','사냥꾼','사냥꾼','elf_f',{'facb3e':'9a6236','ee8e2e':'6a3e20','da4e38':'2e5a2a','4ba747':'3f7a36','3d734f':'2a4a26','5698cc':'3fa04a','314152':'5a3a22'},None),
 ('windarcher','바람궁수','바람궁수','elf_m',{'facb3e':'a8e0ff','ee8e2e':'5aa8e0','4ba747':'dce6f2','3d734f':'9aaec8','314152':'4a5a7a','5698cc':'5aa8e0'},None),
 ('starshot','별사수','별사수','elf_f',{'facb3e':'dcdff2','ee8e2e':'a0a8c8','da4e38':'ffe07a','4ba747':'3a52a0','3d734f':'26336a','5698cc':'6a7ad8'},'stars'),
 ('nun','수녀','수녀','elf_f',{'facb3e':'f8a8c8','ee8e2e':'d8709a','da4e38':'ffd0e6','4ba747':'f6e6d8','3d734f':'d8bca4','5698cc':'c07040'},None),
 ('bard','음유시인','음유시인','elf_f',{'facb3e':'6ad8a8','ee8e2e':'3aa080','da4e38':'7a3aa8','4ba747':'8040b0','3d734f':'52267a','5698cc':'a050e0'},None),
 ('saint','성녀','성녀','elf_f',{'facb3e':'ffe48a','ee8e2e':'e0b040','da4e38':'fff6c8','4ba747':'faf6ea','3d734f':'e0c880','5698cc':'5aa8e0'},'halo'),
]
GOLD = H('ffd75e')
def frames(base):
  return [base+'_idle_anim_f%d'%i for i in range(4)] + [base+'_run_anim_f%d'%i for i in range(4)] + [base+'_hit_anim_f0']
def paint(im, M, deco, k):
  re = im.copy(); p = re.load(); w, h = re.size
  orig = [[p[x, y] for y in range(h)] for x in range(w)]
  for x in range(w):
    for y in range(h):
      c = p[x, y]
      if c[3] and c[:3] in M: p[x, y] = M[c[:3]] + (255,)
  ys = [y for y in range(h) for x in range(w) if orig[x][y][3]]
  top = min(ys) if ys else 0
  if deco == 'stars':
    for x in range(w):
      for y in range(top + 3, h):
        c = p[x, y]
        if c[3] and c[:3] in (M.get(H('5698cc')), M.get(H('4ba747'))) and (x*3 + y + k) % 7 == 0: p[x, y] = GOLD + (255,)
  if deco == 'frost':
    for x in range(w):
      for y in range(h):
        if p[x, y][3] and p[x, y][:3] == M[H('5698cc')] and (x*5 + y) % 9 == 0: p[x, y] = (255, 255, 255, 255)
  if deco == 'halo':   # 머리 위 금빛 고리
    xs = [x for x in range(w) if orig[x][top][3]]
    if xs and top >= 2:
      cx = (min(xs) + max(xs)) // 2
      for dx in (-3, -2, -1, 0, 1, 2, 3):
        if 0 <= cx + dx < w: p[cx + dx, top - 2] = GOLD + (255,)
  if deco == 'mask':   # 얼굴 아래쪽을 복면으로
    skin = H('fccba3')
    rows = sorted({y for x in range(w) for y in range(h) if orig[x][y][3] and orig[x][y][:3] == skin})
    if rows:
      for y in rows[len(rows)//2 + 1:]:
        for x in range(w):
          if orig[x][y][3] and orig[x][y][:3] == skin: p[x, y] = (40, 40, 48, 255)
  if deco == 'scarf':  # 목에 초록 스카프 한 줄
    skin = H('fccba3')
    rows = sorted({y for x in range(w) for y in range(h) if orig[x][y][3] and orig[x][y][:3] == skin})
    if rows:
      y = rows[-1] + 1
      for x in range(w):
        if y < h and p[x, y][3] and p[x, y][:3] != (34, 34, 34): p[x, y] = (60, 150, 70, 255)
  return re
os.makedirs(OUT, exist_ok=True)
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', 22)
S = 5; CW = 17*S*2 + 30; CH = 29*S + 40
prev = Image.new('RGB', (6*CW + 20, 3*CH + 20), (40, 33, 36)); d = ImageDraw.Draw(prev)
for i, (hid, nm, cl, base, M, deco) in enumerate(HEROES):
  M = {H(a): H(b) for a, b in M.items()}
  fr = frames(base); strip = Image.new('RGBA', (16*len(fr), 28), (0, 0, 0, 0))
  for j, k in enumerate(fr):
    x, y, w, h = A[k]; im = AT.crop((x, y, x+w, y+h)); strip.paste(paint(im, M, deco, j), (16*j, 0))
  strip.save(os.path.join(OUT, hid + '.png'))
  cx, cy = 10 + (i % 6)*CW, 10 + (i // 6)*CH
  for j, fi in enumerate([0, 5]):
    f = strip.crop((16*fi, 0, 16*fi+16, 28)).resize((16*S, 28*S), Image.NEAREST); prev.paste(f, (cx + j*(16*S+10), cy), f)
  d.text((cx, cy + 28*S + 4), nm + ' · ' + cl, fill=(240, 225, 200), font=font)
prev.save('/tmp/claude-0/hero/all18.png'); print('ok', len(HEROES))
