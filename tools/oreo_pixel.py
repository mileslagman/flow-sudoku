"""Hand-built pixel sprite of Oreo (tuxedo cat) in the monster pack's style.
Shapes are placed on a grid, cel-shaded with light from the upper left,
outlined in black, then the face is placed pixel by pixel."""
import math, sys
from PIL import Image

W, H = 50, 46
# material -> (light, base, shadow, line)
MAT = {
    'fur':   ('#4c4b63', '#302f3e', '#1e1d28', '#0b0b11'),
    'furF':  ('#3a394c', '#262533', '#181720', '#0b0b11'),   # far-side limbs, darker
    'white': ('#ffffff', '#f3f1ea', '#c4c7d8', '#8a8ea6'),
    'pink':  ('#f2b3bd', '#d98f9c', '#a8606e', '#6e3440'),
    'red':   ('#e65a5a', '#c8323a', '#7d1c25', '#4a0f16'),
    'gold':  ('#ffe08a', '#f2c14e', '#b8862a', '#6e4a10'),
}
BLACK = '#000000'

def hexc(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) + (255,)

def frame(dy=0, tail_dx=0):
    part = [[None]*W for _ in range(H)]   # (order, material)
    order = [0]
    def put(x, y, mat):
        if 0 <= x < W and 0 <= y < H: part[y][x] = (order[0], mat)
    def ellipse(cx, cy, rx, ry, mat):
        for y in range(H):
            for x in range(W):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1: put(x, y, mat)
        order[0] += 1
    def poly(pts, mat):
        for y in range(H):
            for x in range(W):
                px, py = x + .5, y + .5; inside = False
                for i in range(len(pts)):
                    (x1, y1), (x2, y2) = pts[i], pts[i - 1]
                    if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1: inside = not inside
                if inside: put(x, y, mat)
        order[0] += 1
    def rect(x0, y0, x1, y1, mat):
        for y in range(y0, y1):
            for x in range(x0, x1): put(x, y, mat)
        order[0] += 1
    def tube(pts, r, mat):
        for t in range(0, 101):
            t /= 100
            # cubic bezier through 4 points
            (a, b, c, d) = pts
            x = (1-t)**3*a[0] + 3*(1-t)**2*t*b[0] + 3*(1-t)*t*t*c[0] + t**3*d[0]
            y = (1-t)**3*a[1] + 3*(1-t)**2*t*b[1] + 3*(1-t)*t*t*c[1] + t**3*d[1]
            rr = r * (1 - .35 * t)
            for yy in range(int(y - rr - 1), int(y + rr + 2)):
                for xx in range(int(x - rr - 1), int(x + rr + 2)):
                    if (xx + .5 - x) ** 2 + (yy + .5 - y) ** 2 <= rr * rr: put(xx, yy, mat)
        order[0] += 1

    u = dy  # upper body bob
    # --- back to front ---
    tube([(36, 34), (46, 30), (44 + tail_dx, 14), (40 + tail_dx * 1.5, 5)], 2.6, 'fur')            # tail
    ellipse(37, 39, 3.4, 5, 'furF'); rect(34, 41, 40, 44, 'furF')                                  # far back leg
    ellipse(28, 31 + u * .5, 12.5, 9, 'fur')                                                       # body
    ellipse(34.5, 35, 6.5, 6.5, 'fur'); rect(31, 39, 39, 43, 'fur')                                # near haunch + back foot
    rect(19, 30, 24, 42, 'furF'); rect(19, 41, 25, 44, 'white')                                    # far front leg + paw
    rect(10, 30, 16, 42, 'fur'); rect(9, 40, 17, 44, 'white')                                      # near front leg + paw
    poly([(4, 2 + u), (4.5, 13 + u), (12.5, 8 + u)], 'fur')                                        # near ear
    poly([(25, 2 + u), (19, 8 + u), (26.5, 12 + u)], 'fur')                                        # far ear
    ellipse(15.5, 17 + u, 12.5, 10, 'fur')                                                         # head
    poly([(6, 6 + u), (6.3, 11 + u), (10, 8.6 + u)], 'pink')                                       # inner ears
    poly([(23.8, 5 + u), (20.5, 8.4 + u), (24.6, 10.5 + u)], 'pink')
    ellipse(15.5, 23.2 + u, 4.6, 3.1, 'white')                                                     # white chin
    rect(6, 26 + u, 25, 29 + u, 'red')                                                             # plaid collar

    # --- cel shading + outlines ---
    px = [[None]*W for _ in range(H)]
    def same(x, y, o):
        return 0 <= x < W and 0 <= y < H and part[y][x] is not None and part[y][x][0] == o
    for y in range(H):
        for x in range(W):
            if part[y][x] is None: continue
            o, m = part[y][x]
            L, B, D, Ln = MAT[m]
            c = B
            if not same(x - 1, y - 1, o) or not same(x, y - 2, o): c = L                         # lit from upper left
            if not same(x + 2, y + 2, o) or not same(x, y + 2, o): c = D                          # shadow lower right
            # inner line where this part sits in front of an earlier part
            for nx, ny in (() if m == 'red' else ((x+1, y), (x-1, y), (x, y+1), (x, y-1))):
                if 0 <= nx < W and 0 <= ny < H and part[ny][nx] and part[ny][nx][0] < o and part[ny][nx][1] != m:
                    c = Ln
            px[y][x] = c
    for y in range(H):
        for x in range(W):
            if part[y][x] is None and any(0 <= x+a < W and 0 <= y+b < H and part[y+b][x+a] for a, b in ((1,0),(-1,0),(0,1),(0,-1))):
                px[y][x] = BLACK

    def P(x, y, c):
        if 0 <= x < W and 0 <= y + u < H: px[y + u][x] = c
    # plaid: navy and dark stripes on the collar, gold bell
    for x in range(6, 25):
        P(x, 26, '#e0474c'); P(x, 27, '#c8323a'); P(x, 28, '#8e2230')
    for x in range(8, 25, 4):
        P(x, 26, '#263a6e'); P(x, 27, '#263a6e'); P(x, 28, '#1a2850')
    for x in range(6, 25): P(x, 27, '#263a6e' if x % 4 == 0 else ('#a8262f' if px[27 + u][x] == '#c8323a' else px[27 + u][x]))
    for (x, y, c) in ((14, 29, BLACK), (15, 29, '#f2c14e'), (16, 29, '#f2c14e'), (17, 29, BLACK),
                      (13, 30, BLACK), (14, 30, '#ffe08a'), (15, 30, '#f2c14e'), (16, 30, '#f2c14e'), (17, 30, '#b8862a'), (18, 30, BLACK),
                      (13, 31, BLACK), (14, 31, '#b8862a'), (15, 31, '#6e4a10'), (16, 31, '#b8862a'), (17, 31, '#b8862a'), (18, 31, BLACK),
                      (14, 32, BLACK), (15, 32, BLACK), (16, 32, BLACK), (17, 32, BLACK)):
        P(x, y, c)

    # eyes (grey-green, big and glossy). near eye left, far eye right (slightly narrower)
    def eye(x0, w):
        K, Hh, G2, G, g = BLACK, '#ffffff', '#c3dcb8', '#9db896', '#5d7a62'
        rows = [
            [None, K, K, K, K, None], [K, Hh, Hh, G2, G, K], [K, Hh, K, K, G, K], [K, G, K, K, G, K],
            [K, g, K, K, g, K], [K, g, g, g, g, K], [None, K, K, K, K, None]] if w == 6 else [
            [None, K, K, K, None], [K, Hh, G2, G, K], [K, Hh, K, G, K], [K, G, K, G, K],
            [K, g, K, g, K], [K, g, g, g, K], [None, K, K, K, None]]
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c: P(x0 + i, 13 + j, c)
    eye(8, 6); eye(19, 5)
    # nose, mouth, cheeks
    for (x, y, c) in ((15, 20, '#4a3a40'), (16, 20, '#4a3a40'), (15, 21, '#2b2226'), (16, 21, '#2b2226'),
                      (15, 22, '#6a6478'), (16, 22, '#6a6478'), (14, 23, '#6a6478'), (17, 23, '#6a6478'),
                      (6, 20, '#5a4250'), (7, 20, '#5a4250'), (23, 20, '#5a4250')):
        P(x, y, c)
    # whiskers poke out past the outline
    for (x, y) in ((10, 22), (9, 22), (8, 21), (7, 21), (6, 21), (5, 21), (4, 21), (3, 20), (2, 20),
                   (10, 24), (9, 24), (8, 24), (7, 24), (6, 25), (5, 25), (4, 25), (3, 25),
                   (21, 22), (22, 22), (23, 21), (24, 21), (25, 21), (26, 21), (27, 20), (28, 20),
                   (21, 24), (22, 24), (23, 24), (24, 25), (25, 25), (26, 25)):
        P(x, y, '#e9e6f0')
    # toe lines on white paws
    for (x, y) in ((11, 42), (13, 42), (15, 42), (21, 42), (23, 42)):
        if px[y][x] not in (None, BLACK): px[y][x] = '#9fa3ba'
    return px

def to_img(px):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            if px[y][x]: im.putpixel((x, y), hexc(px[y][x]))
    return im

frames = [frame(0, 0), frame(0, 1), frame(1, 1), frame(1, 0)]
imgs = [to_img(f) for f in frames]
bb = imgs[0].getbbox()
for im in imgs[1:]:
    b = im.getbbox(); bb = (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
w, h = bb[2] - bb[0], bb[3] - bb[1]
sheet = Image.new('RGBA', (w * 4, h))
for i, im in enumerate(imgs): sheet.paste(im.crop(bb), (i * w, 0))
sheet.save(sys.argv[1])
print(w, h)
