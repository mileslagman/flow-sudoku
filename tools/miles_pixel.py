"""Hand-built pixel sprite of Miles in the monster pack's style (black outline, upper-left light, 3/4 view)."""
import sys
from PIL import Image

W, H = 52, 58
MAT = {
    'skin':  ('#ffdcbc', '#f1c09a', '#cf9470', '#8a5a40'),
    'hair':  ('#44445a', '#22222c', '#121218', '#000000'),
    'suit':  ('#6a98ea', '#2f5fb8', '#1f418a', '#10224a'),
    'suitF': ('#4a78cc', '#25509f', '#183574', '#10224a'),
    'pants': ('#4a78cc', '#2a4f9e', '#1b3672', '#10224a'),
    'shirt': ('#ffffff', '#f3f2ee', '#c6c9d6', '#8a8ea6'),
    'tie':   ('#2c3858', '#16213d', '#0b1326', '#000000'),
    'shoe':  ('#45454f', '#24242b', '#111116', '#000000'),
    'gold':  ('#ffe9a0', '#f2c14e', '#b8862a', '#6e4a10'),
}
BLACK = '#000000'
NOLINE = {'shirt', 'tie', 'gold'}

def hexc(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) + (255,)

def frame(dy=0, arm=0):
    part = [[None]*W for _ in range(H)]
    order = [0]
    def put(x, y, m):
        if 0 <= x < W and 0 <= y < H: part[y][x] = (order[0], m)
    def ellipse(cx, cy, rx, ry, m):
        for y in range(H):
            for x in range(W):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1: put(x, y, m)
        order[0] += 1
    def poly(pts, m):
        for y in range(H):
            for x in range(W):
                px, py = x + .5, y + .5; inside = False
                for i in range(len(pts)):
                    (x1, y1), (x2, y2) = pts[i], pts[i - 1]
                    if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1: inside = not inside
                if inside: put(x, y, m)
        order[0] += 1
    def rect(x0, y0, x1, y1, m):
        for y in range(y0, y1):
            for x in range(x0, x1): put(x, y, m)
        order[0] += 1
    def tube(a, b, r, m):
        for t in range(0, 41):
            t /= 40; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            for yy in range(int(y - r - 1), int(y + r + 2)):
                for xx in range(int(x - r - 1), int(x + r + 2)):
                    if (xx + .5 - x) ** 2 + (yy + .5 - y) ** 2 <= r * r: put(xx, yy, m)
        order[0] += 1

    u = dy
    # back to front
    tube((32, 34 + u), (38, 27 + u - arm), 2.8, 'suitF')                     # raised far arm
    ellipse(39.5, 24 + u - arm, 3, 3, 'skin')                                 # hand holding the tile
    rect(16, 43, 22, 51, 'pants'); rect(23, 43, 29, 51, 'pants')              # legs
    ellipse(18, 52, 4.6, 2.4, 'shoe'); ellipse(26.5, 52, 4.6, 2.4, 'shoe')    # shoes
    poly([(13, 31 + u), (32, 31 + u), (34, 45), (11, 45)], 'suit')            # jacket
    poly([(17.5, 31 + u), (27.5, 31 + u), (22.5, 41 + u)], 'shirt')           # shirt V
    poly([(21.3, 32 + u), (23.7, 32 + u), (24.2, 38 + u), (22.5, 40.5 + u), (20.8, 38 + u)], 'tie')
    tube((13, 33 + u), (9.5, 42 + u), 2.8, 'suit')                            # near arm down
    ellipse(9.5, 44 + u, 2.8, 2.6, 'skin')                                    # near hand
    rect(19, 27 + u, 26, 32 + u, 'skin')                                      # neck
    ellipse(11.6, 20 + u, 2.6, 3, 'skin'); ellipse(33.4, 20 + u, 2.6, 3, 'skin')   # ears
    ellipse(22.5, 19 + u, 11, 10, 'skin')                                     # head
    ellipse(22.5, 10.5 + u, 12, 6.8, 'hair')                                    # hair cap
    poly([(10.5, 15 + u), (13, 11 + u), (15.5, 15 + u), (18.5, 11 + u), (22, 14.5 + u), (26, 10.5 + u), (30, 13.5 + u), (34.5, 15 + u), (34, 8 + u), (12, 7 + u)], 'hair')  # swept fringe

    px = [[None]*W for _ in range(H)]
    def same(x, y, o): return 0 <= x < W and 0 <= y < H and part[y][x] is not None and part[y][x][0] == o
    for y in range(H):
        for x in range(W):
            if part[y][x] is None: continue
            o, m = part[y][x]; L, B, D, Ln = MAT[m]; c = B
            if not same(x - 1, y - 1, o) or not same(x, y - 2, o): c = L
            if not same(x + 2, y + 2, o) or not same(x, y + 2, o): c = D
            if m not in NOLINE:
                for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if 0 <= nx < W and 0 <= ny < H and part[ny][nx] and part[ny][nx][0] < o and part[ny][nx][1] != m and part[ny][nx][1] not in NOLINE:
                        c = Ln
            px[y][x] = c
    for y in range(H):
        for x in range(W):
            if part[y][x] is None and any(0 <= x+a < W and 0 <= y+b < H and part[y+b][x+a] for a, b in ((1,0),(-1,0),(0,1),(0,-1))):
                px[y][x] = BLACK

    def P(x, y, c, up=True):
        yy = y + (u if up else 0)
        if 0 <= x < W and 0 <= yy < H: px[yy][x] = c
    # hair shine
    for (x, y) in ((16, 6), (17, 6), (18, 6), (15, 7), (16, 7)): P(x, y, '#5a5a74')
    # eyes: big glossy, dark with highlights
    for x0, w in ((15, 4), (25, 4)):
        for j, row in enumerate([[None, BLACK, BLACK, None], [BLACK, '#ffffff', '#3a3046', BLACK], [BLACK, '#3a3046', '#1a1520', BLACK],
                                  [BLACK, '#1a1520', '#ffffff', BLACK], [None, BLACK, BLACK, None]]):
            for i, c in enumerate(row):
                if c: P(x0 + i, 18 + j, c)
    for (x, y) in ((15, 17), (16, 17), (17, 16), (25, 16), (26, 17), (27, 17)): P(x, y, '#121218')    # brows
    for (x, y) in ((13, 23), (14, 23), (30, 23), (31, 23)): P(x, y, '#ef9a9a')                       # blush
    for (x, y, c) in ((20, 24, '#8a4a3a'), (21, 25, '#8a4a3a'), (22, 25, '#8a4a3a'), (23, 25, '#8a4a3a'), (24, 24, '#8a4a3a'), (21, 26, '#e88a86'), (22, 26, '#e88a86')):
        P(x, y, c)
    # crown
    crown = ['..K...K...K..', '.KYK.KYK.KYK.', '.KYYKYYYKYYK.', '.KYYYYRYYYYK.', '.KyyyyyyyyyK.', '..KKKKKKKKK..']
    cmap = {'K': BLACK, 'Y': '#f2c14e', 'y': '#b8862a', 'R': '#e0474c'}
    for j, row in enumerate(crown):
        for i, ch in enumerate(row):
            if ch in cmap: P(16 + i, -1 + j, cmap[ch])
    # lapels, buttons, pocket square
    for (x, y) in ((18, 32), (18, 33), (19, 34), (19, 35), (20, 36), (27, 32), (27, 33), (26, 34), (26, 35), (25, 36)): P(x, y, '#1a3a7a')
    for (x, y) in ((22, 42), (22, 44)): P(x, y, '#0b1326', up=False)
    for (x, y, c) in ((28, 35, BLACK), (29, 35, '#ffe9a0'), (30, 35, '#f2c14e'), (31, 35, BLACK), (29, 36, '#b8862a'), (30, 36, '#b8862a')): P(x, y, c)
    # the gold "9" tile in the raised hand
    tile = ['KKKKKKKKK', 'KYYbbbYyK', 'KYbYYYbyK', 'KYbYYYbyK', 'KYYbbbbyK', 'KYYYYYbyK', 'KYYbbbYyK', 'KyyyyyyyK', 'KKKKKKKKK']
    tmap = {'K': BLACK, 'Y': '#f8d877', 'y': '#c99a34', 'b': '#7a5a14'}
    for j, row in enumerate(tile):
        for i, ch in enumerate(row):
            P(38 + i, 13 + j - arm, tmap[ch])
    return px

def to_img(px):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            if px[y][x]: im.putpixel((x, y), hexc(px[y][x]))
    return im

imgs = [to_img(frame(*a)) for a in ((0, 0), (0, 1), (1, 1), (1, 0))]
bb = imgs[0].getbbox()
for im in imgs[1:]:
    b = im.getbbox(); bb = (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
w, h = bb[2] - bb[0], bb[3] - bb[1]
sheet = Image.new('RGBA', (w * 4, h))
for i, im in enumerate(imgs): sheet.paste(im.crop(bb), (i * w, 0))
sheet.save(sys.argv[1]); print(w, h)
