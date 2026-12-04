#!/usr/bin/env python3
"""Generate the Clear Partners counter scene into site/sections/cp-partners.html.
Same language as gen/queue.py and gen/coop.py: flat colour planes, a lighter plane on the
lit (left) side of each object, solid low-opacity shade planes on the right, the same oblique
camera (depth d is drawn as (+0.5d, -0.28d)). No gradients, filters, blur or glow.
Scale: 1 unit is about 2 mm at the counter. The Clear Point is 18 x 26 cm, the phone is drawn
closer to the eye, so larger."""
import random, re, math

def f(v):
    s = ('%.1f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s
def poly(p, fill, extra=''):
    return '<path d="M%sZ" fill="%s"%s/>' % (' L'.join(f(x) + ' ' + f(y) for x, y in p), fill, extra)
def rect(x, y, w, h, fill, extra='', rx=0):
    r = ' rx="%s"' % f(rx) if rx else ''
    return '<rect x="%s" y="%s" width="%s" height="%s"%s fill="%s"%s/>' % (f(x), f(y), f(w), f(h), r, fill, extra)
def circ(x, y, r, fill, extra=''):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s"%s/>' % (f(x), f(y), f(r), fill, extra)
def ell(x, y, rx, ry, fill, extra=''):
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"%s/>' % (f(x), f(y), f(rx), f(ry), fill, extra)
def line(x1, y1, x2, y2, stroke, w, extra=''):
    return '<path d="M%s %sL%s %s" stroke="%s" stroke-width="%s"%s/>' % (f(x1), f(y1), f(x2), f(y2), stroke, f(w), extra)
DX, DY = .5, -.28
def back(p, d): return (p[0] + DX * d, p[1] + DY * d)

_n = [0]
def uid(): _n[0] += 1; return 'pz%d' % _n[0]
def lit(shape, base, light, dx=3, dy=1):
    """flat lit plane: the shape in the light colour, the base copy shifted right, clipped to the shape"""
    c = uid()
    return (f'<clipPath id="{c}">{shape}/></clipPath><g clip-path="url(#{c})">{shape} fill="{light}"/>'
            f'{shape} fill="{base}" transform="translate({f(dx)} {f(dy)})"/></g>')
def Lrect(x, y, w, h, base, light, rx=0, dx=3, dy=1):
    r = ' rx="%s"' % f(rx) if rx else ''
    return lit(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"{r}', base, light, dx, dy)
def Lell(x, y, rx, ry, base, light, dx=3, dy=1):
    return lit(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}"', base, light, dx, dy)
def Lpath(d, base, light, dx=3, dy=1):
    return lit(f'<path d="{d}"', base, light, dx, dy)

INK = '#16211D'; SHADE = '#16211D'
W, H = 600, 600
FRONT = 452            # the counter's front top edge
CD = 230               # counter depth
out = []; add = out.append

# ---------------------------------------------------------------- wall
WALL, WALL_D = '#E9E2D3', '#DDD4C2'
add(rect(0, 0, W, H, WALL))
add(rect(0, 0, W, 14, '#D8CFBC'))                       # cornice band
add(rect(0, 14, W, 2, '#CFC5B1'))
# talavera wainscot: white tiles, cobalt motif, a rail on top
TY0 = 262
add(rect(0, TY0, W, 140, '#F1EFE7'))
T = 26
for i in range(0, W // T + 1):
    for j in range(0, 6):
        x, y = i * T, TY0 + 6 + j * T
        cx, cy = x + T / 2, y + T / 2
        add(poly([(cx, cy - 8), (cx + 3, cy - 3), (cx + 8, cy), (cx + 3, cy + 3), (cx, cy + 8), (cx - 3, cy + 3), (cx - 8, cy), (cx - 3, cy - 3)], '#3A58B8' if (i + j) % 2 else '#24409E'))
        add(circ(cx, cy, 2.2, '#E3B667'))
        for (ax, ay) in ((x, y), (x + T, y), (x, y + T), (x + T, y + T)):
            add(poly([(ax - 3.5, ay), (ax, ay - 3.5), (ax + 3.5, ay), (ax, ay + 3.5)], '#7C8CC5'))
        add(rect(x, y, T, .8, '#D9D6CC')); add(rect(x, y, .8, T, '#D9D6CC'))
add(rect(0, TY0, W, 6, '#B98A5A')); add(rect(0, TY0 + 6, W, 2, SHADE, ' opacity=".12"'))

# ---------------------------------------------------------------- shelves of bread (left)
WOOD, WOOD_L, WOOD_S = '#A8784A', '#C0915F', '#86592F'
def shelf(x0, x1, y, d=26):
    add(poly([(x0, y), (x1, y), back((x1, y), d), back((x0, y), d)], WOOD_L))
    add(rect(x0, y, x1 - x0, 5, WOOD))
    add(rect(x0, y + 5, x1 - x0, 5, SHADE, ' opacity=".10"'))
def bolillo(x, y, s=1):
    add(Lell(x, y - 5 * s, 11 * s, 5.4 * s, '#B87A3A', '#D29A55', 2.4, 1))
    add(line(x - 3 * s, y - 9 * s, x + 1 * s, y - 2 * s, '#E2B57A', 1.1, ' stroke-linecap="round"'))
def concha(x, y, top, top_l, s=1):
    add(Lpath('M%s %s A%s %s 0 0 1 %s %sZ' % (f(x - 12 * s), f(y), f(12 * s), f(9 * s), f(x + 12 * s), f(y)), '#C58A45', '#D9A15C', 2, 0))
    add(Lpath('M%s %s A%s %s 0 0 1 %s %s Q%s %s %s %sZ' % (f(x - 11 * s), f(y - 2.5 * s), f(11 * s), f(8.6 * s), f(x + 11 * s), f(y - 2.5 * s), f(x), f(y - .5 * s), f(x - 11 * s), f(y - 2.5 * s)), top, top_l, 2.4, .6))
    for k in (-5, 0, 5):
        add(line(x + k * s - 3 * s, y - 9 * s, x + k * s + 3 * s, y - 3 * s, SHADE, .9, ' opacity=".12"'))
        add(line(x + k * s + 3 * s, y - 9 * s, x + k * s - 3 * s, y - 3 * s, SHADE, .9, ' opacity=".12"'))
def basket(x0, w, y, h=13):
    add(Lrect(x0, y - h, w, h, '#B8915E', '#CFAA76', 0, 3, 0))
    for k in range(1, 4):
        add(rect(x0, y - h + k * h / 4, w, .8, '#9E7646'))
    add(rect(x0 + w - 4, y - h, 4, h, SHADE, ' opacity=".12"'))
PINK, PINK_L = '#E6A6A6', '#F2C3BF'
WHITE, WHITE_L = '#E9E4DA', '#F7F3EC'
CHOC, CHOC_L = '#6B4226', '#865534'
SX0, SX1 = 22, 268
# frame posts
add(Lrect(SX0 - 6, 40, 6, 230, WOOD, WOOD_L, 0, 2, 0)); add(rect(SX1, 40, 6, 230, WOOD_S))
for y, row in ((126, 'top'), (210, 'mid')):
    shelf(SX0, SX1, y)
    if row == 'top':
        basket(32, 108, y, 16); [bolillo(50 + i * 36, y - 12, 1.55) for i in range(3)]
        basket(150, 108, y, 16); [bolillo(168 + i * 36, y - 12, 1.55) for i in range(3)]
    else:
        for i in range(5):
            c = [(PINK, PINK_L), (WHITE, WHITE_L), (CHOC, CHOC_L)][i % 3]
            concha(48 + i * 47, y, c[0], c[1], 1.75)
shelf(SX0, SX1, 40)
# a pothos trailing off the top shelf
add(Lrect(36, 22, 24, 18, '#C9653B', '#DC7B50', 2, 2, 0))
for (x, y, r) in ((40, 22, 7), (51, 19, 8), (60, 26, 6), (33, 30, 5.5), (26, 42, 6), (22, 56, 5.5), (19, 70, 5)):
    add(Lell(x, y, r, r * .7, '#2F6A4E', '#3F7D5E', 1.6, .6))

# ---------------------------------------------------------------- sign + menu (right)
SGX, SGY, SGW, SGH = 334, 46, 236, 90
add(rect(SGX + 6, SGY + 6, SGW, SGH, SHADE, ' opacity=".10"'))
add(rect(SGX, SGY, SGW, SGH, INK))
add(rect(SGX + 6, SGY + 6, SGW - 12, SGH - 12, 'none', ' stroke="#E3B667" stroke-width="1.2"'))
add('<text x="%s" y="%s" text-anchor="middle" class="pz-sign">Mirasol</text>' % (f(SGX + SGW / 2), f(SGY + 53)))
add('<text x="%s" y="%s" text-anchor="middle" class="pz-sign-s">PANADERÍA · CAFÉ</text>' % (f(SGX + SGW / 2), f(SGY + 71)))
# menu card, paper on the wall
MX, MY, MW, MH = 381, 156, 142, 92
add(rect(MX + 5, MY + 5, MW, MH, SHADE, ' opacity=".10"'))
add(rect(MX, MY, MW, MH, '#F6F3EC'))
add(rect(MX, MY, MW, 4, '#24409E'))
for k, (a, b) in enumerate((('Conchas', '1.50'), ('Bolillos', '0.75'), ('Café de olla', '3.25'), ('Champurrado', '3.75'))):
    yy = MY + 26 + k * 18
    add('<text x="%s" y="%s" class="pz-menu">%s</text>' % (f(MX + 12), f(yy), a))
    add('<text x="%s" y="%s" text-anchor="end" class="pz-menu">%s</text>' % (f(MX + MW - 12), f(yy), b))
    add(rect(MX + 12, yy + 5, MW - 24, .7, '#DCD6CA'))

# pendant lamps
for lx in (238, 302):
    add(rect(lx - .7, 0, 1.4, 40, '#3A4741'))
    add(Lpath('M%s 40 L%s 40 L%s 62 L%s 62 Z' % (f(lx - 6), f(lx + 6), f(lx + 20), f(lx - 20)), '#0E6A4D', '#1A8962', 4, 0))
    add(rect(lx - 20, 62, 40, 2.2, '#0A5440'))
    add(ell(lx, 64.5, 9, 2.6, '#F0DDB0'))

# ---------------------------------------------------------------- counter
TOP, TOP_L, EDGE = '#E4E7E1', '#EEF0EB', '#BFC6BE'
bk = back((0, FRONT), CD)[1]
add(poly([(-200, FRONT), (W + 200, FRONT), back((W + 200, FRONT), CD), back((-200, FRONT), CD)], TOP))
add(rect(0, bk, W, 2, '#CDD2CB'))
add(rect(0, FRONT, W, 8, EDGE))
add(rect(0, FRONT, W, 1.4, '#F4F6F2'))
# front: vertical boards
add(rect(0, FRONT + 8, W, H - FRONT - 8, '#9C6B3F'))
for x in range(0, W + 1, 30):
    add(rect(x, FRONT + 8, 9, H - FRONT - 8, '#A9774A'))
    add(rect(x + 29, FRONT + 8, 1, H - FRONT - 8, '#7E5430'))
add(rect(0, FRONT + 8, W, 7, SHADE, ' opacity=".16"'))          # the top's shadow on the front

def on_counter(x, d):
    """front-left foot point of an object standing on the counter at depth d"""
    return back((x, FRONT), d)
def cast(x0, x1, y, d, op=.09):
    """a flat shadow thrown back and right on the counter top"""
    add(poly([(x0, y), (x1, y), (x1 + DX * d + 10, y + DY * d), (x0 + DX * d + 10, y + DY * d)], SHADE, ' opacity="%s"' % op))

# ---------------------------------------------------------------- pastry case (left)
cx0, cy0 = on_counter(10, 26)
CW, CH, CDD = 222, 112, 120
cx1 = cx0 + CW
ctop = cy0 - CH
cast(cx1 - 30, cx1 + 6, cy0, 70, .10)
# body: base plinth, then glass
add(rect(cx0, cy0 - 16, CW, 16, '#2B3732'))
add(poly([(cx1, cy0 - 16), back((cx1, cy0 - 16), CDD), back((cx1, cy0), CDD), (cx1, cy0)], '#1C2622'))
# inside: back wall of the case and two trays
ib0 = back((cx0, ctop), CDD)
add(poly([back((cx0, cy0 - 16), CDD), back((cx1, cy0 - 16), CDD), back((cx1, ctop), CDD), back((cx0, ctop), CDD)], '#D9DDD6'))
def tray(y, d0, d1, items):
    a, b = back((cx0 + 6, y), d0), back((cx1 - 6, y), d0)
    add(poly([a, b, back(b, d1 - d0), back(a, d1 - d0)], '#C3C9C2'))
    add(rect(a[0], a[1], b[0] - a[0], 2.4, '#9EA59E'))
    for it in items: it()
TR1 = cy0 - 16
tray(TR1, 30, 110, [lambda i=i: concha(cx0 + 54 + i * 40, TR1 - 6, *[(PINK, PINK_L), (WHITE, WHITE_L), (CHOC, CHOC_L), (PINK, PINK_L), (WHITE, WHITE_L)][i], s=1.5) for i in range(5)])
TR2 = cy0 - 66
def cuerno(x, y):
    add('<g transform="translate(%s %s) scale(1.35) translate(%s %s)">' % (f(x), f(y), f(-x), f(-y)))
    add(Lpath('M%s %s Q%s %s %s %s Q%s %s %s %s Q%s %s %s %sZ' % (f(x - 13), f(y), f(x - 10), f(y - 12), f(x), f(y - 12), f(x + 10), f(y - 12), f(x + 13), f(y), f(x), f(y - 4), f(x - 13), f(y)), '#C9873E', '#E0A458', 2, 0))
    for k in (-6, 0, 6):
        add(line(x + k, y - 11, x + k * 1.3, y - 3, '#A86C2C', 1))
    add('</g>')
add(rect(cx0, TR2 - 2, CW, 2, '#B9BFB8'))
for i in range(5):
    cuerno(cx0 + 36 + i * 40, TR2 - 4)
# front glass: a tint, two crisp reflection bands, steel frame
add(rect(cx0, ctop, CW, CH - 16, '#FFFFFF', ' opacity=".16"'))
add(poly([(cx0 + 22, ctop), (cx0 + 52, ctop), (cx0 + 12, cy0 - 16), (cx0, cy0 - 16), (cx0, cy0 - 40)], '#FFFFFF', ' opacity=".28"'))
add(poly([(cx0 + 62, ctop), (cx0 + 70, ctop), (cx0 + 30, cy0 - 16), (cx0 + 22, cy0 - 16)], '#FFFFFF', ' opacity=".22"'))
# top glass plane and right glass side
add(poly([(cx0, ctop), (cx1, ctop), back((cx1, ctop), CDD), back((cx0, ctop), CDD)], '#FFFFFF', ' opacity=".34"'))
add(poly([(cx1, ctop), back((cx1, ctop), CDD), back((cx1, cy0 - 16), CDD), (cx1, cy0 - 16)], '#16211D', ' opacity=".10"'))
ST = '#8E958F'
for p, q in (((cx0, ctop), (cx1, ctop)), ((cx0, ctop), back((cx0, ctop), CDD)), ((cx1, ctop), back((cx1, ctop), CDD)),
             (back((cx0, ctop), CDD), back((cx1, ctop), CDD)), ((cx1, ctop), (cx1, cy0 - 16)), (back((cx1, ctop), CDD), back((cx1, cy0 - 16), CDD))):
    add(line(p[0], p[1], q[0], q[1], ST, 2, ' stroke-linecap="round"'))
add(line(cx0, ctop, cx0, cy0 - 16, '#C6CCC6', 2.4))
# the partner decal: a small printed sticker on the front glass, in the clear band above the top tray
DW, DH = 70, 14
DX0, DY0 = cx1 - DW - 10, ctop + 6
add(rect(DX0, DY0, DW, DH, '#F2F4F1', ' opacity=".94"', rx=7))
add(circ(DX0 + 7, DY0 + 7, 4.6, INK))
add('<use href="#mark" x="%s" y="%s" width="6.4" height="6.4" color="#F2F4F1"/>' % (f(DX0 + 3.8), f(DY0 + 3.8)))
add('<text x="%s" y="%s" class="pz-decal">CLEAR PARTNER</text>' % (f(DX0 + 14.5), f(DY0 + 9.1)))

# ---------------------------------------------------------------- pink box of pan dulce (right, behind the phone)
bx0, by0 = on_counter(470, 120)
BW, BH, BD = 104, 40, 70
cast(bx0 + BW - 20, bx0 + BW + 4, by0, 60, .10)
add(poly([(bx0 + BW, by0 - BH), back((bx0 + BW, by0 - BH), BD), back((bx0 + BW, by0), BD), (bx0 + BW, by0)], '#D99A9B'))
add(poly([(bx0, by0 - BH), (bx0 + BW, by0 - BH), back((bx0 + BW, by0 - BH), BD), back((bx0, by0 - BH), BD)], '#F4CACA'))
add(Lrect(bx0, by0 - BH, BW, BH, '#EBB3B2', '#F2C2C0', 0, 4, 0))
sx = bx0 + BW * .42
add(rect(sx - .8, by0 - BH, 1.6, BH, '#FFFFFF'))
a, b = (sx, by0 - BH), back((sx, by0 - BH), BD)
add(line(a[0], a[1], b[0], b[1], '#FFFFFF', 1.6))
m = back((bx0, by0 - BH), BD / 2)
add(line(m[0], m[1], m[0] + BW, m[1], '#FFFFFF', 1.6))
add('<path d="M%s %s q-9 -9 -2 -11 q5 0 2 11 q3 -11 9 -9 q5 3 -9 9Z" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-linejoin="round"/>' % (f(sx + 25), f(m[1])))

# ---------------------------------------------------------------- the Clear Point
PX0, PY0 = on_counter(268, 96)            # the foot's front-left
DW, DH = 94, 146
dx0 = PX0 + 8; dx1 = dx0 + DW
dy1 = PY0 - 14; dy0 = dy1 - DH
cast(dx0 + 20, dx1 + 2, PY0, 46, .12)
# foot and neck (the Clear Mount)
add(Lell(dx0 + DW / 2, PY0 - 3, 30, 6.5, '#26352F', '#3E4F47', 4, 0))
add(ell(dx0 + DW / 2, PY0 - 5, 30, 5, '#33443D'))
add(rect(dx0 + DW / 2 - 7, dy1 - 4, 14, PY0 - dy1, '#1C2924'))
add(rect(dx0 + DW / 2 - 7, dy1 - 4, 4, PY0 - dy1, '#33443D'))
# slab: right edge (thickness) and top, then the face
TH = 9
add(poly([(dx1, dy0 + 6), back((dx1, dy0 + 6), TH), back((dx1, dy1 - 6), TH), (dx1, dy1 - 6)], '#0B110F'))
add(poly([(dx0 + 6, dy0), (dx1 - 6, dy0), back((dx1 - 6, dy0), TH), back((dx0 + 6, dy0), TH)], '#3E4F47'))
add(Lrect(dx0, dy0, DW, DH, '#16211D', '#2E3D37', 7, 2.4, 0))
SCX0, SCY0, SCW, SCH = dx0 + 6, dy0 + 6, DW - 12, DH - 12
add('<g class="pz-epaper">')
add(rect(SCX0, SCY0, SCW, SCH, '#E5E6E0', rx=2))
add('<use href="#mark" x="%s" y="%s" width="10" height="10" color="#16211D"/>' % (f(SCX0 + 7), f(SCY0 + 7)))
add('<text x="%s" y="%s" class="pz-ep-s">Mirasol</text>' % (f(SCX0 + 20), f(SCY0 + 15)))
add('<text x="%s" y="%s" class="pz-ep-big">$18.50</text>' % (f(SCX0 + 7), f(SCY0 + 37)))
add(rect(SCX0 + 7, SCY0 + 43, SCW - 14, .8, '#16211D'))

# QR: version-2 sized grid, finder squares in three corners, timing, alignment, seeded data
N = 25
def qr_grid(seed=7):
    g = [[None] * N for _ in range(N)]
    def finder(r0, c0):
        for r in range(-1, 8):
            for c in range(-1, 8):
                rr, cc = r0 + r, c0 + c
                if 0 <= rr < N and 0 <= cc < N:
                    on = (0 <= r <= 6 and 0 <= c <= 6) and (r in (0, 6) or c in (0, 6) or (2 <= r <= 4 and 2 <= c <= 4))
                    g[rr][cc] = on
    finder(0, 0); finder(0, N - 7); finder(N - 7, 0)
    for i in range(8, N - 8):
        g[6][i] = g[i][6] = (i % 2 == 0)
    for r in range(-2, 3):
        for c in range(-2, 3):
            g[18 + r][18 + c] = max(abs(r), abs(c)) != 1
    rnd = random.Random(seed)
    for r in range(N):
        for c in range(N):
            if g[r][c] is None:
                g[r][c] = rnd.random() < .47
    return g
QG = qr_grid()
def qr(x, y, size, fill, cls=''):
    m = size / N
    parts = []
    for r in range(N):
        c = 0
        while c < N:
            if QG[r][c]:
                c0 = c
                while c < N and QG[r][c]: c += 1
                parts.append('M%s %sh%sv%sh-%sz' % (f(x + c0 * m), f(y + r * m), f(m * (c - c0) + .02), f(m + .02), f(m * (c - c0) + .02)))
            else:
                c += 1
    return '<path%s d="%s" fill="%s"/>' % (' class="%s"' % cls if cls else '', ''.join(parts), fill)
QS = 60
qx, qy = SCX0 + (SCW - QS) / 2, SCY0 + 50
add(qr(qx, qy, QS, '#16211D'))
add('<text x="%s" y="%s" text-anchor="middle" class="pz-ep-s">SCAN TO PAY</text>' % (f(SCX0 + SCW / 2), f(SCY0 + SCH - 6)))
add('</g>')

# ---------------------------------------------------------------- hand + phone (foreground)
# Drawn upright in its own frame, then placed: the group is what moves in on enter.
TONE, TONE_L, TONE_D = '#A9732F', '#C68E48', '#8C5B22'
PW_, PH_ = 80, 160
ph = []
P = ph.append
# --- the hand (right hand, palm behind the phone, facing us). Light comes from the left.
SK, SK_L, SK_D = TONE, TONE_L, TONE_D
# forearm in a dark jacket, from the wrist down to the bottom right, off the frame
P(Lpath('M22 196 L84 188 L236 360 L92 400 Z', '#26352F', '#3E4F47', 10, 0))
P(poly([(84, 188), (236, 360), (218, 366), (76, 196)], '#16211D', ' opacity=".18"'))
# wrist, then the lower palm showing under the phone: the pinky-side heel on the left, the thumb's mound on the right
P(Lpath('M30 178 C27 186 27 194 30 202 L76 198 C79 191 79 183 77 176 Z', SK, SK_L, 2, 0))
P(Lpath('M-3 126 C-8 140 -7 152 -2 162 C4 172 14 180 28 184 C44 188 64 188 78 182 '
        'C88 177 93 170 92 160 L88 150 L60 130 Z', SK, SK_L, 2, 0))
P(poly([(92, 160), (90, 172), (80, 181), (68, 186), (75, 179), (85, 170), (88, 161)], SK_D, ' opacity=".32"'))     # shade, right
P('<path d="M30 180 C37 173 42 165 44 156" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round" opacity=".5"/>' % SK_D)  # palm crease
P(Lpath('M24 196 L82 188 L88 206 L28 216 Z', '#1C2924', '#33443D', 4, 0))            # cuff
# the phone
P(rect(2, 2, PW_, PH_, '#0B110F', rx=13))
P(Lrect(0, 0, PW_, PH_, '#16211D', '#33443D', 13, 1.8, 0))
SX, SY, SW, SH = 4, 4, PW_ - 8, PH_ - 8
cid = uid()
P('<clipPath id="%s"><rect x="%s" y="%s" width="%s" height="%s" rx="10"/></clipPath><g clip-path="url(#%s)">' % (cid, SX, SY, SW, SH, cid))
P(rect(SX, SY, SW, SH, '#2A3530'))
# viewfinder: the Clear Point, seen through the camera, with brackets
vq = 34; vx, vy = SX + (SW - vq) / 2, SY + 20
P(rect(vx - 7, vy - 7, vq + 14, vq + 14, '#D4D6CF', rx=2))
P(qr(vx, vy, vq, '#2A3530'))
for (bx, by, sx_, sy_) in ((vx - 11, vy - 11, 1, 1), (vx + vq + 11, vy - 11, -1, 1), (vx - 11, vy + vq + 11, 1, -1), (vx + vq + 11, vy + vq + 11, -1, -1)):
    P('<path class="pz-brk" d="M%s %sv%sM%s %sh%s" stroke="#F2F4F1" stroke-width="2" stroke-linecap="round" fill="none"/>' % (f(bx), f(by + 8 * sy_), f(-8 * sy_), f(bx), f(by), f(8 * sx_)))
P('<rect class="pz-scan" x="%s" y="%s" width="%s" height="1.6" fill="#6FCB9F"/>' % (f(vx - 6), f(vy), f(vq + 12)))
# the pay sheet
sy0 = SY + 74
P(rect(SX, sy0, SW, SH - 74, '#F5F7F4', rx=10))
P(rect(SX + SW / 2 - 8, sy0 + 4, 16, 2, '#C5CAC5', rx=1))
P('<text x="%s" y="%s" class="pz-ph-s">Mirasol</text>' % (f(SX + 7), f(sy0 + 17)))
P('<text x="%s" y="%s" text-anchor="end" class="pz-ph-r">3%%</text>' % (f(SX + SW - 7), f(sy0 + 17)))
P('<text x="%s" y="%s" class="pz-ph-big">$18.50</text>' % (f(SX + 7), f(sy0 + 37)))
P(rect(SX + 7, sy0 + 44, SW - 14, .8, '#DCE0DA'))
P('<text x="%s" y="%s" class="pz-ph-s2">Clear Partner</text>' % (f(SX + 7), f(sy0 + 55)))
# pay button: "Pay" before, "Paid" after
by_ = SY + SH - 22
P('<g class="pz-pay"><rect x="%s" y="%s" width="%s" height="16" rx="8" fill="#16211D"/><text x="%s" y="%s" text-anchor="middle" class="pz-ph-btn">Pay $18.50</text></g>' % (f(SX + 7), f(by_), f(SW - 14), f(SX + SW / 2), f(by_ + 11)))
P('<g class="pz-paid"><rect x="%s" y="%s" width="%s" height="16" rx="8" fill="#0E6B4E"/><path d="M%s %sl2.6 2.6 5-5.6" fill="none" stroke="#F2F4F1" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><text x="%s" y="%s" text-anchor="middle" class="pz-ph-btn">Paid</text></g>' % (f(SX + 7), f(by_), f(SW - 14), f(SX + SW / 2 - 16), f(by_ + 8), f(SX + SW / 2 + 4), f(by_ + 11)))
P('</g>')
P(rect(PW_ / 2 - 9, 8, 18, 5, '#0B110F', rx=2.5))                     # camera island
# fingers: each comes round the left edge from behind; we see its side bulging past the
# edge and the pad resting on the bezel. Middle finger reaches furthest, the pinky is smallest.
FING = ((74, 15.5, 7, 7), (89, 16, 9, 9), (104.5, 15, 8, 8), (118.5, 12.5, 6, 5.5))   # top y, height, bulge left, reach right
for i, (yy, hh, bl, rr) in enumerate(FING):
    x0, x1 = -bl, rr
    d = ('M%s %s C%s %s %s %s %s %s C%s %s %s %s %s %s C%s %s %s %s %s %s Z' % tuple(f(v) for v in (
        x0 + 4, yy,
        x1 - 4, yy - 1.2, x1, yy + 1, x1, yy + hh / 2,
        x1, yy + hh - 1, x1 - 4, yy + hh + .6, x0 + 4, yy + hh,
        x0 - 1, yy + hh - .6, x0 - 1, yy + .6, x0 + 4, yy)))
    P(Lpath(d, SK, SK_L, 1.8, 0))
    P('<path d="M%s %s C%s %s %s %s %s %s" fill="none" stroke="%s" stroke-width="1.1" stroke-linecap="round" opacity=".55"/>' % (
        f(x0 + 3), f(yy + hh - .2), f(x0 + 8), f(yy + hh + .8), f(x1 - 5), f(yy + hh + .8), f(x1 - 1.5), f(yy + hh - 1.5), SK_D))   # gap to the next finger
    P('<path d="M%s %s v%s" stroke="%s" stroke-width=".9" stroke-linecap="round" opacity=".35"/>' % (f(.6), f(yy + 3), f(hh - 6), SK_D))  # where it turns round the edge
# thumb: from its mound at the bottom right, leaning up and in, the tip on the screen's edge, nail toward us
# the thumb's mound wraps the phone's bottom-right corner and carries the thumb into the palm
P(Lpath('M72 162 C76 151 87 148 93 155 C98 164 94 178 82 184 C74 186 68 174 72 162 Z', SK, SK_L, 1.6, 0))
P(poly([(93, 155), (95, 166), (90, 178), (82, 184), (86, 174), (90, 164)], SK_D, ' opacity=".3"'))
P('<g transform="translate(%s 103) rotate(-17)">' % f(PW_ - 11))
P(Lpath('M-7.5 7 C-7.5 1 -4 -1 0 -1 C4 -1 7.5 1 7.5 7 L8.6 42 C8.8 53 4 64 0 68 L-9.5 68 C-9.8 56 -8.8 47 -8.6 42 Z', SK, SK_L, 2, 0))
P(rect(-4.6, 1.2, 9.2, 11, SK_L, ' opacity=".9"', rx=4))                                        # nail
P('<path d="M-4.2 12.4 C-1.5 13.6 1.5 13.6 4.2 12.4" fill="none" stroke="%s" stroke-width=".9" stroke-linecap="round" opacity=".6"/>' % SK_D)
P('<path d="M-5 27 C-2 28.4 2 28.4 5.4 26.8" fill="none" stroke="%s" stroke-width="1" stroke-linecap="round" opacity=".5"/>' % SK_D)   # knuckle
P(poly([(8.6, 42), (8.8, 53), (4, 64), (0, 68), (3, 57), (6, 44)], SK_D, ' opacity=".3"'))
P('</g>')
# place it: right of the Point, over the counter's edge, tilted a little
PHX, PHY, ROT = 404, 300, -7
add('<g class="pz-hand"><g transform="translate(%s %s) rotate(%s)">%s</g></g>' % (PHX, PHY, ROT, ''.join(ph)))

svg = ('<svg class="pz-art" viewBox="0 0 %d %d" aria-hidden="true" focusable="false">'
       '<clipPath id="pz-frame"><rect width="%d" height="%d"/></clipPath><g clip-path="url(#pz-frame)">%s</g></svg>') % (W, H, W, H, ''.join(out))

html = '''<section id="cp-partners" class="cp" data-tone="cobalt" data-head="cobalt" aria-labelledby="cp-partners-h">
  <div class="wrap cp-split flip">
    <div>
      <p class="eyebrow" data-reveal>Clear Partners</p>
      <h2 id="cp-partners-h" class="display cp-h" data-reveal>Local shops<br> pay you more.</h2>
      <p class="cp-lead" data-reveal>At Clear Partners, scan the code at the counter instead of tapping the card. Every purchase earns 3%.</p>
    </div>
    <figure class="pz" data-reveal role="img" aria-label="At the counter of Mirasol, a neighbourhood panadería, a phone scans the QR code on the Clear counter display. $18.50 paid, and the purchase earns 3% as a Clear Partner.">
      <div class="pz-box">
        ''' + svg + '''
        <div class="sticker pz-rate"><span class="ico"><svg viewBox="0 0 20 20"><use href="#mark" x="2" y="2" width="16" height="16"/></svg></span><span><span class="pz-k">Clear Partner</span><span class="sticker-big">3%</span></span></div>
        <div class="sticker sticker--green pz-done"><span class="ico"><svg viewBox="0 0 20 20"><use href="#i-check"/></svg></span><span><b>$18.50 paid</b><span class="pz-k">Mirasol</span></span></div>
      </div>
    </figure>
  </div>
</section>
'''
open('/home/claude/cm/site/sections/cp-partners.html', 'w').write(html)
print('ok', len(html))
