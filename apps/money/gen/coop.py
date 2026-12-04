#!/usr/bin/env python3
"""Generate the co-op illustration (.art-coop).

   python3 gen/coop.py

Writes site/art/coop.svg.html and swaps the identical <div class="art-coop"> into
site/sections/owned.html. Flat, layered colour planes only: no gradients, no
filters, no blur. One oblique camera for every building: depth d is drawn as
(+0.5d, -0.28d), so each building shows its right side and its roof the same way.
"""
import os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
W, H = 1280, 560
G = 484                      # the shared ground line (front plane of every building)
DX, DY = 0.5, -0.28          # oblique depth vector per unit of depth

def f(v):
    s = ('%.1f' % v).rstrip('0').rstrip('.')
    return '0' if s == '-0' else s

def pts(p):
    return ' '.join(f(x) + ',' + f(y) for x, y in p)

def poly(p, fill, extra=''):
    return '<path d="M%sZ" fill="%s"%s/>' % (' L'.join(f(x) + ' ' + f(y) for x, y in p), fill, extra)

def rect(x, y, w, h, fill, extra=''):
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="%s"%s/>' % (f(x), f(y), f(w), f(h), fill, extra)

def back(p, d):
    """push a point d units into depth"""
    return (p[0] + DX * d, p[1] + DY * d)

# ---------------------------------------------------------------- palette
INK = '#16211D'
SKY = ['#16211D', '#17241F', '#192722', '#1B2B26']      # posterised night, darkest at the top
STAR = '#DFE3DE'
MOON = '#DFE3DE'
RIDGE, RIDGE_SH = '#23323F', '#1C2933'                   # San Bernardino range, cobalt-slate
SNOW, SNOW_SH = '#8592BE', '#5E6A91'
HILL, HILL_SH = '#1C2A27', '#192522'
YARD = '#1A2622'
LAWN = '#1B3027'
PATH = '#2A3833'
WALK, WALK_J = '#25332E', '#1E2A26'
KERB_TOP, KERB = '#4A5952', '#2C3A34'
ROAD, LANE = '#16211D', '#34423C'      # the street is the ink band itself
FRAME = '#131C19'
GLASS, GLASS_R = '#1D2925', '#24322D'
TRIM = '#76837B'
ROOF, ROOF_PLANE, SEAM = '#151E1B', '#2B3732', '#24302B'
EAVE_SH = '#000000'   # used at low opacity as a solid band, never blurred
LEAF, LEAF_LIT, TRUNK = '#1D3027', '#284035', '#121A17'
PALM, PALM_LIT, PALM_SKIRT = '#1B2A24', '#2A3D34', '#15201C'
GREEN_L = '#6FCB9F'

# lit window colours and their interior-shadow companions
LIT = {
    'amber': ('#E3B667', '#B98B40', '#D6A85A'),
    'honey': ('#EBC98A', '#C4A160', '#DFBB7B'),
    'cream': ('#F0DDB0', '#CCB27F', '#E5CF9F'),
    'low':   ('#C99A4E', '#9F7737', '#BB8D45'),
    'tv':    ('#7C8CC5', '#5664A0', '#6F7FB9'),
    'you':   ('#6FCB9F', '#3F9C72', '#62BC91'),
}

out = []
add = out.append

# ---------------------------------------------------------------- windows
def window(x, y, w, h, lit=None, detail=None, mullion=True, sill=True, you=False):
    """front-facing window, x/y = top-left of the opening (frame drawn outside it)"""
    cls = 'cg-win cg-you' if you else 'cg-win'
    s = ['<g class="%s">' % cls]
    s.append(rect(x - 2, y - 2, w + 4, h + 4, FRAME))
    s.append(rect(x, y, w, h, GLASS))
    s.append(poly([(x + w * .18, y), (x + w * .42, y), (x + w * .12, y + h), (x, y + h), (x, y + h * .55)], GLASS_R))
    if lit:
        c, d = LIT[lit][:2]
        s.append('<g class="cg-lit%s">' % (' cg-lit-you' if you else ''))
        s.append(rect(x, y, w, h, c))
        s.append(rect(x, y + h * .78, w, h * .22, LIT[lit][2] if len(LIT[lit]) > 2 else c))
        if detail == 'curtains':
            s.append(rect(x, y, w * .22, h, d))
            s.append(rect(x + w * .78, y, w * .22, h, d))
        elif detail == 'blind':
            s.append(rect(x, y, w, h * .42, d))
            s.append(rect(x, y + h * .42, w, 1.2, FRAME))
        elif detail == 'plant':
            px, py = x + w * .72, y + h
            s.append(rect(px - 3.5, py - 6, 7, 6, d))
            s.append(poly([(px, py - 6), (px - 6, py - 15), (px - 1.5, py - 8.5)], d))
            s.append(poly([(px, py - 6), (px + 1, py - 19), (px + 2, py - 7)], d))
            s.append(poly([(px + .5, py - 6), (px + 7, py - 13), (px + 2.5, py - 6)], d))
        elif detail == 'lamp':
            lx = x + w * .3
            s.append(rect(lx - .5, y, 1, h * .3, d))
            s.append(poly([(lx - 4, y + h * .3 + 4), (lx + 4, y + h * .3 + 4), (lx + 2.5, y + h * .3), (lx - 2.5, y + h * .3)], d))
        elif detail == 'floorlamp':
            lx = x + w * .25
            s.append(rect(lx - .6, y + h * .45, 1.2, h * .55, d))
            s.append(poly([(lx - 3.5, y + h * .45), (lx + 3.5, y + h * .45), (lx + 2.2, y + h * .3), (lx - 2.2, y + h * .3)], d))
        elif detail == 'shelf':
            s.append(rect(x, y + h * .62, w, 1.4, d))
            for i in range(4):
                s.append(rect(x + 3 + i * 4.2, y + h * .62 - 5 - (i % 2) * 2, 2.6, 5 + (i % 2) * 2, d))
        elif detail == 'sofa':
            s.append(rect(x + w * .15, y + h * .72, w * .7, h * .28, d))
        s.append(rect(x, y, w, 2.2, d))          # the wall's thickness, as a solid reveal
        s.append(rect(x, y, 1.6, h, d))
        s.append('</g>')
    if mullion:
        s.append(rect(x + w / 2 - 1, y, 2, h, FRAME))
    if sill:
        s.append(rect(x - 3, y + h + 2, w + 6, 2.4, TRIM))
    s.append('</g>')
    return ''.join(s)

def side_window(x1, u, v, du, dv, lit=None):
    """window on a right side face whose front edge is at x = x1; u = depth, v = y at the front edge"""
    p = [back((x1, v), u), back((x1, v), u + du), back((x1, v + dv), u + du), back((x1, v + dv), u)]
    q = [back((x1, v + 1.5), u + 1.5), back((x1, v + 1.5), u + du - 1.5), back((x1, v + dv - 1.5), u + du - 1.5), back((x1, v + dv - 1.5), u + 1.5)]
    s = ['<g class="cg-win">', poly(p, FRAME), poly(q, GLASS)]
    if lit:
        c, d = LIT[lit][:2]
        s.append('<g class="cg-lit">' + poly(q, d) + '</g>')   # side glass reads a step darker
    s.append(poly([back((x1, v + dv), u - 1), back((x1, v + dv), u + du + 1), back((x1, v + dv + 2), u + du + 1), back((x1, v + dv + 2), u - 1)], '#5C6962'))
    s.append('</g>')
    return ''.join(s)

def door(x, y, w, h, color='#1A2420', lit_transom=None):
    s = [rect(x - 2, y - 2, w + 4, h + 2, FRAME), rect(x, y, w, h, color)]
    if lit_transom:
        s.append('<g class="cg-win"><g class="cg-lit">' + rect(x, y, w, 4, LIT[lit_transom][0]) + '</g></g>')
        s.append(rect(x, y + 4, w, 1.4, FRAME))
    s.append(rect(x + w - 4.5, y + h * .55, 1.6, 1.6, TRIM))
    return ''.join(s)

def porch_light(x, y):
    return rect(x - 1.6, y, 3.2, 4.2, '#F0DDB0') + rect(x - 2.4, y - 1.2, 4.8, 1.4, FRAME)

# ---------------------------------------------------------------- building shells
def gable(x0, x1, ywall, ybase, ph, depth, wall, side, ov=5, t=3.5, seams=6, lap=None, lap_side=None, step=6):
    """front-gabled shell: side wall, roof plane (right slope), fascia, front wall, gable"""
    xm = (x0 + x1) / 2
    s = ph / ((x1 - x0) / 2)
    yp = ywall - ph
    # right side wall
    add(poly([(x1, ywall), back((x1, ywall), depth), back((x1, ybase), depth), (x1, ybase)], side))
    # eave shadow on the side wall: a solid band, the shape of the overhang
    add(poly([(x1, ywall), back((x1, ywall), depth), back((x1, ywall + 9), depth), (x1, ywall + 9)], EAVE_SH, ' opacity=".28"'))
    # roof plane (right slope) seen from above, standing-seam lines along the depth
    P = (xm, yp - t)
    R = (x1 + ov, ywall + ov * s - t)
    add(poly([P, R, back(R, depth), back(P, depth)], ROOF_PLANE))
    for i in range(1, seams):
        a = i / seams
        q = (P[0] + (R[0] - P[0]) * a, P[1] + (R[1] - P[1]) * a)
        b = back(q, depth)
        add('<path d="M%s %sL%s %s" stroke="%s" stroke-width="1"/>' % (f(q[0]), f(q[1]), f(b[0]), f(b[1]), SEAM))
    add('<path d="M%s %sL%s %s" stroke="%s" stroke-width="1.2"/>' % (f(P[0]), f(P[1]), f(back(P, depth)[0]), f(back(P, depth)[1]), '#3E4C45'))
    # side eave fascia (the roof edge running back)
    Rb = (x1 + ov, ywall + ov * s)
    add(poly([R, Rb, back(Rb, depth), back(R, depth)], ROOF))
    # front wall + gable triangle
    add(rect(x0, ywall, x1 - x0, ybase - ywall, wall))
    add(poly([(x0, ywall), (xm, yp), (x1, ywall)], wall))
    if lap:
        # lap siding: crisp course lines, across the wall and up into the gable
        y = ybase - step
        while y > yp + 3:
            if y >= ywall:
                a_, b_ = x0, x1
            else:
                hw = (y - yp) / s
                a_, b_ = xm - hw, xm + hw
            add(rect(a_, y, b_ - a_, .9, lap))
            y -= step
        y = ybase - step
        while y > ywall + 9:
            add(poly([(x1, y), back((x1, y), depth), back((x1, y + .9), depth), (x1, y + .9)], lap_side))
            y -= step
    # gable eave shadow: a thin solid chevron under the fascia
    add(poly([(x0, ywall), (xm, yp), (x1, ywall), (x1, ywall + 5), (xm, yp + 5), (x0, ywall + 5)], EAVE_SH, ' opacity=".22"'))
    # fascia chevron
    L = (x0 - ov, ywall + ov * s)
    add(poly([L, (L[0], L[1] - t), P, R, Rb, (xm, yp)], ROOF))
    return xm, yp

def flat_box(x0, x1, ytop, ybase, depth, wall, side, top):
    add(poly([(x1, ytop), back((x1, ytop), depth), back((x1, ybase), depth), (x1, ybase)], side))
    add(poly([(x0, ytop), (x1, ytop), back((x1, ytop), depth), back((x0, ytop), depth)], top))
    add(rect(x0, ytop, x1 - x0, ybase - ytop, wall))

# ================================================================ SKY
def sky():
    add(rect(-400, -600, W + 800, 1200, SKY[0]))
    # crescent moon: two circles, no glow
    mx, my, r = 1104, 92, 15
    add('<path d="M%s %sA%s %s 0 1 0 %s %sA%s %s 0 1 1 %s %sZ" fill="%s"/>' % (
        f(mx + 4), f(my - r + .6), r, r, f(mx + 4), f(my + r - .6), r * .86, r * .86, f(mx + 4), f(my - r + .6), MOON))
    stars = [(96, 74, 1.1, .7), (182, 132, .8, .5), (248, 52, 1.2, .8), (318, 108, .8, .45), (402, 40, 1, .6),
             (468, 128, .8, .5), (548, 66, 1.1, .7), (612, 150, .7, .4), (742, 48, 1, .65), (826, 118, .8, .45),
             (902, 62, 1.2, .75), (968, 146, .8, .5), (1130, 152, .9, .55), (1186, 58, 1.1, .7), (1238, 124, .8, .5),
             (40, 150, .8, .45), (350, 176, .7, .4), (706, 110, .8, .5), (1010, 196, .7, .4), (150, 206, .7, .35),
             (560, 196, .7, .35), (860, 186, .7, .4), (1220, 196, .7, .35), (20, 40, 1, .6), (1270, 30, 1, .6),
             (-40, 110, 1, .6), (-120, 60, 1.1, .7), (1330, 90, 1, .6), (1400, 150, .8, .45), (-200, 170, .8, .45),
             (660, 24, 1, .6), (290, 0, 1, .6), (980, 10, 1, .6), (-60, -30, 1, .6), (1340, -20, 1, .6)]
    add('<g class="cg-stars">' + ''.join('<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="%s"/>' % (f(x), f(y), f(r), STAR, o) for x, y, r, o in stars) + '</g>')

# ================================================================ RIDGELINE
def ridges():
    base = 470
    far = [(-420, 378), (-300, 340), (-210, 360), (-120, 322), (-40, 344), (40, 318), (110, 338), (190, 300),
           (262, 326), (330, 304), (392, 332), (470, 314), (536, 340), (610, 322), (676, 348), (748, 316),
           (818, 290), (880, 306), (950, 270), (1000, 238), (1050, 268), (1118, 262), (1186, 296), (1252, 284),
           (1320, 318), (1400, 300), (1520, 352), (1700, 370)]
    add(poly(far + [(1700, base), (-420, base)], RIDGE))
    # shade facets on the right flank of each peak (light from the upper left)
    for i in range(1, len(far) - 1):
        (px, py), (nx, ny) = far[i], far[i + 1]
        if py < far[i - 1][1] and py < ny:
            foot = (px + (nx - px) * .35, base)
            add(poly([(px, py), (nx, ny), (nx + (nx - px) * .1, base), foot], RIDGE_SH))
    # snow on San Gorgonio, the highest peak: crisp caps, lit and shade side
    px, py = 1000, 238
    lf = lambda t: (px + (950 - px) * t, py + (270 - py) * t)      # point down the left flank
    rf = lambda t: (px + (1050 - px) * t, py + (268 - py) * t)     # point down the right flank
    add(poly([(px, py), lf(.42), (983, 254), (989, 250), (994, 256), (1000, 251)], SNOW))
    add(poly([(px, py), (1000, 251), (1006, 255), (1012, 251), (1017, 256), rf(.44)], SNOW_SH))
    # foothills
    hills = [(-420, 420), (-260, 404), (-120, 414), (0, 398), (120, 410), (240, 392), (360, 404), (470, 396),
             (590, 410), (700, 398), (820, 406), (930, 390), (1050, 402), (1160, 388), (1280, 400), (1420, 392), (1700, 410)]
    d = 'M%s %s' % (f(hills[0][0]), f(hills[0][1]))
    for i in range(1, len(hills)):
        (ax, ay), (bx, by) = hills[i - 1], hills[i]
        mx = (ax + bx) / 2
        d += ' C%s %s %s %s %s %s' % (f(mx), f(ay), f(mx), f(by), f(bx), f(by))
    add('<path d="%s L1700 %s L-420 %sZ" fill="%s"/>' % (d, base + 20, base + 20, HILL))
    # far porch lights on the foothills, static and small
    for x, y in [(-60, 420), (22, 414), (150, 418), (306, 409), (338, 414), (452, 412), (566, 420),
                 (760, 414), (896, 409), (1004, 414), (1046, 419), (1132, 404), (1250, 412), (1290, 416), (1340, 408)]:
        add(rect(x, y, 2.2, 1.6, '#C99A4E', ' opacity=".75"'))
    # back yards: one ground plane every lot sits on
    add(rect(-400, 446, W + 800, 60, YARD))
    add(rect(-400, 446, W + 800, 1.2, '#22302B'))

# ================================================================ TREES / PALMS / DETAILS
tree_n = [0]
def tree(x, yb, h, r):
    tree_n[0] += 1
    cid = 'cg-tc%d' % tree_n[0]
    cy = yb - h
    add(poly([(x - 1.8, yb), (x - 1.2, cy + r * .4), (x + 1.2, cy + r * .4), (x + 1.8, yb)], TRUNK))
    add('<clipPath id="%s"><circle cx="%s" cy="%s" r="%s"/></clipPath>' % (cid, f(x), f(cy), f(r)))
    add('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (f(x), f(cy), f(r), LEAF_LIT))
    add('<circle cx="%s" cy="%s" r="%s" fill="%s" clip-path="url(#%s)"/>' % (f(x + r * .26), f(cy + r * .24), f(r), LEAF, cid))

def cypress(x, yb, h, w):
    top = yb - h
    add(rect(x - 1, yb - 4, 2, 4, TRUNK))
    add('<path d="M%s %s C%s %s %s %s %s %s C%s %s %s %s %s %sZ" fill="%s"/>' % (
        f(x), f(top), f(x - w * .7), f(top + h * .3), f(x - w * .6), f(yb - 6), f(x), f(yb - 3),
        f(x + w * .6), f(yb - 6), f(x + w * .7), f(top + h * .3), f(x), f(top), LEAF))
    add('<path d="M%s %s C%s %s %s %s %s %sZ" fill="%s"/>' % (
        f(x), f(top), f(x - w * .7), f(top + h * .3), f(x - w * .6), f(yb - 6), f(x), f(yb - 3), LEAF_LIT))

def palm(x, yb, h, lean, size=1.0):
    tx, ty = x + lean, yb - h
    add('<path d="M%s %s Q%s %s %s %s L%s %s Q%s %s %s %sZ" fill="%s"/>' % (
        f(x - 3.2), f(yb), f(x - 2.6 + lean * .2), f(yb - h * .55), f(tx - 2), f(ty),
        f(tx + 2), f(ty), f(x + 2.6 + lean * .2), f(yb - h * .55), f(x + 3.2), f(yb), PALM))
    # the skirt of old fronds, a clean zigzag
    sk = 14 * size
    zz = [(tx - 6 * size, ty + 2)]
    n = 6
    for i in range(n + 1):
        xx = tx - 4 * size + 8 * size * i / n
        zz.append((xx, ty + sk - (0 if i % 2 == 0 else 3.5 * size)))
    zz.append((tx + 6 * size, ty + 2))
    add(poly(zz, PALM_SKIRT))
    # crown: fan of fronds, each a crisp leaf
    import math
    angs = [-170, -146, -122, -101, -79, -58, -34, -10, 166, 14]
    for k, a in enumerate(angs):
        L = (24 if abs(a + 90) < 60 else 27) * size
        ar = math.radians(a)
        cx_, cy_ = tx, ty
        ex, ey = cx_ + L * math.cos(ar), cy_ + L * math.sin(ar) + abs(math.cos(ar)) * 9 * size
        mx_, my_ = cx_ + L * .55 * math.cos(ar), cy_ + L * .55 * math.sin(ar) - 2 * size
        nx, ny = -(ey - cy_), (ex - cx_)
        nl = math.hypot(nx, ny) or 1
        wv = 3.6 * size
        nx, ny = nx / nl * wv, ny / nl * wv
        col = PALM_LIT if a < -90 or a > 90 else PALM
        add('<path d="M%s %s Q%s %s %s %s Q%s %s %s %sZ" fill="%s"/>' % (
            f(cx_), f(cy_), f(mx_ + nx), f(my_ + ny), f(ex), f(ey), f(mx_ - nx), f(my_ - ny), f(cx_), f(cy_), col))
    add('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (f(tx), f(ty), f(3 * size), PALM))

def hedge(x0, x1, y, h):
    add(rect(x0, y - h, x1 - x0, h, LEAF))
    add(rect(x0, y - h, x1 - x0, 2, LEAF_LIT))

def picket(x0, x1, yb, h, step=5):
    s = []
    x = x0
    while x <= x1 - 1.5:
        s.append(rect(x, yb - h, 1.6, h, '#3B4943'))
        x += step
    s.append(rect(x0, yb - h + 2.5, x1 - x0, 1.4, '#3B4943'))
    s.append(rect(x0, yb - 3.5, x1 - x0, 1.4, '#3B4943'))
    add(''.join(s))

def lamp(x, yb, h, pool=True):
    if pool:
        add('<ellipse cx="%s" cy="%s" rx="22" ry="3.2" fill="#2E3D37"/>' % (f(x + 6), f(yb - 2.5)))
    add(rect(x - 1, yb - h, 2, h, '#2A3733'))
    add(rect(x - 1, yb - h, 9, 1.6, '#2A3733'))
    add(rect(x + 3.5, yb - h + 1.6, 6, 2.6, '#F0DDB0'))

def car(x, yb):
    """a parked hatchback in brand cobalt, flat planes only; x = rear bumper, yb = tyre line"""
    body, shade, glass = '#24409E', '#1C3380', '#131C19'
    add(poly([(x, yb - 6), (x + 2, yb - 15), (x + 14, yb - 17), (x + 22, yb - 27), (x + 50, yb - 27), (x + 60, yb - 17), (x + 72, yb - 15), (x + 74, yb - 6)], body))
    add(rect(x, yb - 8, 74, 4, shade))
    add(poly([(x + 24, yb - 25), (x + 36, yb - 25), (x + 36, yb - 17), (x + 17, yb - 17)], glass))
    add(poly([(x + 38.5, yb - 25), (x + 49, yb - 25), (x + 57, yb - 17), (x + 38.5, yb - 17)], glass))
    add(rect(x + 72, yb - 14, 2, 3, '#F0DDB0'))
    add(rect(x, yb - 14, 2, 3, '#9E3A2E'))
    for wx in (x + 15, x + 59):
        add('<circle cx="%s" cy="%s" r="6" fill="#0E1512"/>' % (f(wx), f(yb - 6)))
        add('<circle cx="%s" cy="%s" r="2.4" fill="#4A5952"/>' % (f(wx), f(yb - 6)))

def chimney(xm, yp, x1, yw, s, a, d, t=3.5, ov=5):
    """a brick chimney standing on the right roof slope: a point a of the way from ridge to eave, d deep"""
    P = (xm, yp - t)
    R_ = (x1 + ov, yw + ov * s - t)
    B = back((P[0] + (R_[0] - P[0]) * a, P[1] + (R_[1] - P[1]) * a), d)
    w, dd, hh = 11, 12, 22
    top = B[1] - hh
    # side face first, its foot runs along the depth (parallel to the roof slope's seams)
    r0 = (B[0] + w / 2, B[1] + w / 2 * s)
    add(poly([(r0[0], top + w / 2 * s * 0), back((r0[0], top), dd), back(r0, dd), r0], '#3B2E26'))
    add(poly([(B[0] - w / 2, top), (B[0] + w / 2, top), r0, (B[0] - w / 2, B[1] - w / 2 * s)], '#5A4536'))
    for k in range(1, 6):
        yy = top + k * 4
        add(rect(B[0] - w / 2, yy, w, .8, '#4A382C'))
    add(poly([(B[0] - w / 2 - 1.5, top - 2.5), (B[0] + w / 2 + 1.5, top - 2.5), back((B[0] + w / 2 + 1.5, top - 2.5), dd), back((B[0] - w / 2 - 1.5, top - 2.5), dd)], '#6B5A4C'))
    add(rect(B[0] - w / 2 - 1.5, top - 2.5, w + 3, 2.5, '#4A382C'))

# ================================================================ BUILDINGS
def adu():
    # backyard cottage behind the house, 56 units back: smaller, a shed roof, its own lit windows
    d0 = 50
    x0w, x1w = 398, 462
    yb = G
    fx0, fyb = back((x0w, yb), d0)
    fx1, _ = back((x1w, yb), d0)
    yt_l, yt_r = fyb - 54, fyb - 44          # shed roof: high at the left, low at the right
    depth = 36
    # side wall
    add(poly([(fx1, yt_r), back((fx1, yt_r), depth), back((fx1, fyb), depth), (fx1, fyb)], '#3A433D'))
    # roof plane
    add(poly([(fx0 - 4, yt_l - 3), (fx1 + 4, yt_r - 3 + 4 * (yt_r - yt_l) / (fx1 - fx0)), back((fx1 + 4, yt_r - 3 + 4 * (yt_r - yt_l) / (fx1 - fx0)), depth), back((fx0 - 4, yt_l - 3), depth)], ROOF_PLANE))
    add(poly([(fx0, yt_l), (fx1, yt_r), (fx1, fyb), (fx0, fyb)], '#4F5A53'))
    xx = fx0 + 5
    while xx < fx1 - 2:
        add(rect(xx, yt_l + (xx - fx0) * (yt_r - yt_l) / (fx1 - fx0), 1.1, fyb - yt_l - (xx - fx0) * (yt_r - yt_l) / (fx1 - fx0), '#48524C'))
        xx += 6
    add(poly([(fx0, yt_l), (fx1, yt_r), (fx1, yt_r + 4), (fx0, yt_l + 4)], EAVE_SH, ' opacity=".22"'))
    sl = (yt_r - yt_l) / (fx1 - fx0)
    add(poly([(fx0 - 4, yt_l - 4 * sl - 3), (fx1 + 4, yt_r + 4 * sl - 3), (fx1 + 4, yt_r + 4 * sl), (fx0 - 4, yt_l - 4 * sl)], ROOF))
    # glazed door + window
    add(door(fx0 + 9, fyb - 30, 14, 30, color='#1A2420'))
    add('<g class="cg-win"><g class="cg-lit">' + rect(fx0 + 11.5, fyb - 27, 9, 13, LIT['honey'][0]) + '</g></g>')
    add(window(fx0 + 33, fyb - 36, 22, 20, lit='amber', detail='plant'))
    add(porch_light(fx0 + 27.5, fyb - 32))
    return fx0, fx1

def duplex():
    x0, x1, yw = 80, 240, G - 92
    gable(x0, x1, yw, G, 56, 60, '#38435A', '#29324A', seams=8, lap='#323C53', lap_side='#252D43')
    # party line between the two homes
    add(rect(159, yw, 2, G - yw, '#2E3850'))
    # floor band
    add(rect(x0, G - 46, x1 - x0, 2, '#2E3850'))
    # attic: one window, centred under the peak
    add(window(160 - 7, yw - 30, 14, 16, lit='low', mullion=False, sill=False))
    # upper floor: four windows
    for cx, lit, det in [(104, 'amber', 'curtains'), (140, None, None), (180, 'cream', 'lamp'), (216, 'honey', None)]:
        add(window(cx - 12, yw + 10, 24, 26, lit=lit, detail=det))
    # ground: outer windows + two doors under one canopy
    add(window(104 - 12, G - 36, 24, 24, lit='tv', detail='sofa'))
    add(window(216 - 12, G - 36, 24, 24, lit=None))
    add(door(140 - 8, G - 34, 16, 34, color='#24304A', lit_transom='honey'))
    add(door(180 - 8, G - 34, 16, 34, color='#24304A', lit_transom='honey'))
    add(poly([(124, G - 39), (196, G - 39), (196, G - 36), (124, G - 36)], ROOF))
    add(porch_light(160, G - 32))
    # side wall: one window per floor
    add(side_window(x1, 16, yw + 12, 22, 24, lit='amber'))
    add(side_window(x1, 16, G - 36, 22, 24))

def house():
    x0, x1, yw = 268, 392, G - 72
    xm, yp = gable(x0, x1, yw, G, 46, 64, '#4F5A53', '#3A433D', seams=7, lap='#48524C', lap_side='#353D38', step=5)
    chimney(xm, yp, x1, yw, 46 / ((x1 - x0) / 2), .62, 44)
    # attic window, centred under the peak
    add(window(xm - 7, yw - 30, 14, 18, lit='honey', detail=None, mullion=False, sill=False))
    # porch across the left half: shed roof on two posts
    add(rect(276, G - 44, 64, 44, '#465049'))                       # porch shade on the wall
    add(window(296 - 12, G - 38, 24, 26, lit='amber', detail='floorlamp'))
    add(door(318, G - 36, 15, 36, color='#2C3631', lit_transom='cream'))
    add(poly([(270, G - 48), (344, G - 48), (344, G - 44), (270, G - 44)], ROOF))
    add(poly([(270, G - 52), (344, G - 52), (344, G - 48), (270, G - 48)], ROOF_PLANE))
    for px in (274, 338):
        add(rect(px - 1.5, G - 44, 3, 44, TRIM))
    add(rect(270, G - 4, 74, 4, '#3A433D'))                         # porch deck
    add(porch_light(313, G - 34))
    # picture window on the right
    add(window(366 - 18, G - 44, 36, 28, lit='cream', detail='curtains'))
    # side wall window
    add(side_window(x1, 30, G - 46, 24, 26, lit='low'))

def apartment():
    x0, x1, ytop = 492, 812, G - 262
    depth = 64
    ret = 420                                                       # top of the ground floor
    flat_box(x0, x1, ytop, G, depth, '#3A4B44', '#29362F', '#2E3B35')
    # inner parapet line on the roof
    add(poly([back((x0, ytop), 4), back((x1, ytop), 4), back((x1, ytop), 6), back((x0, ytop), 6)], '#26322D'))
    # parapet cap + its shadow
    add(rect(x0 - 3, ytop - 2, x1 - x0 + 6, 4, '#56675E'))
    add(rect(x0, ytop + 2, x1 - x0, 12, '#34443D'))
    # floor slabs
    for k in range(4):
        y = ret - 46 * (k + 1)
        add(rect(x0, y, x1 - x0, 2.4, '#33433C'))
    # side face: floor lines + one window per floor
    for k in range(5):
        y = ret - 46 * k
        add(poly([(x1, y), back((x1, y), depth), back((x1, y + 2.4), depth), (x1, y + 2.4)], '#233029'))
    side_lit = ['amber', None, 'honey', 'cream']
    for k in range(4):
        add(side_window(x1, 18, ret - 46 * (k + 1) + 8, 28, 30, lit=side_lit[k]))
    add(side_window(x1, 18, ret + 12, 28, 40, lit='cream'))
    # residential floors: 6 columns
    cols = [527 + 50 * i for i in range(6)]
    plan = {  # (floor from the bottom, col): (lit, detail)
        (3, 0): ('amber', 'curtains'), (3, 1): ('cream', None), (3, 2): (None, None), (3, 3): ('you', None),
        (3, 4): ('honey', 'lamp'), (3, 5): ('amber', 'plant'),
        (2, 0): (None, None), (2, 1): ('honey', 'floorlamp'), (2, 2): ('tv', None), (2, 3): ('cream', 'blind'),
        (2, 4): ('amber', None), (2, 5): ('cream', None),
        (1, 0): ('honey', 'blind'), (1, 1): ('cream', None), (1, 2): ('amber', 'plant'), (1, 3): (None, None),
        (1, 4): ('low', None), (1, 5): ('cream', 'lamp'),
        (0, 0): ('cream', None), (0, 1): (None, None), (0, 2): ('honey', None), (0, 3): ('amber', 'curtains'),
        (0, 4): ('cream', 'floorlamp'), (0, 5): ('honey', 'blind'),
    }
    you_xy = None
    for (k, c), (lit, det) in plan.items():
        cx = cols[c]
        wy = ret - 46 * (k + 1) + 8
        add(window(cx - 17, wy, 34, 30, lit=lit, detail=det, you=(lit == 'you')))
        if lit == 'you':
            you_xy = (cx, wy)
    # balconies on two columns, floors 0-2
    for k in range(3):
        for c in (1, 4):
            cx = cols[c]
            yb = ret - 46 * k - 2
            add(rect(cx - 24, yb - 1, 48, 3.2, '#56675E'))
            add(rect(cx - 24, yb - 14, 48, 13, '#2F3E38', ' opacity=".82"'))
            add(rect(cx - 24, yb - 15, 48, 1.6, '#6E7E76'))
            add(rect(cx - 24, yb - 14, 1.4, 13, '#6E7E76'))
            add(rect(cx + 22.6, yb - 14, 1.4, 13, '#6E7E76'))
    # ground floor: two shops + the lobby
    add(rect(x0, ret, x1 - x0, 4, '#2C3A34'))
    for sx0, sx1 in ((502, 618), (686, 802)):
        add(rect(sx0 - 2, 432 - 2, sx1 - sx0 + 4, G - 4 - 432 + 2, FRAME))
        add(rect(sx0, 432, sx1 - sx0, G - 4 - 432, GLASS))
        add('<g class="cg-win"><g class="cg-lit">')
        add(rect(sx0, 432, sx1 - sx0, G - 4 - 432, LIT['cream'][0]))
        add(rect(sx0, 432, sx1 - sx0, 9, LIT['honey'][0]))
        # shelves and a counter, as solid shapes
        for row in (0, 1):
            yy = 452 + row * 11
            add(rect(sx0 + 6, yy, (sx1 - sx0) * .44, 1.6, LIT['cream'][1]))
            for i in range(7):
                add(rect(sx0 + 8 + i * 6.5, yy - 4 - (i % 3), 3.4, 4 + (i % 3), LIT['cream'][1]))
        add(rect(sx1 - 40, 462, 30, 18, LIT['cream'][1]))
        add('</g></g>')
        n = 3
        for i in range(1, n):
            add(rect(sx0 + (sx1 - sx0) * i / n - 1, 432, 2, G - 4 - 432, FRAME))
        add(rect(sx0, 441, sx1 - sx0, 1.6, FRAME))
    # crisp light cast onto the sidewalk by the shop glass
    # lobby
    add(door(633, 438, 38, 46, color='#1A2420'))
    add('<g class="cg-win"><g class="cg-lit">' + rect(633, 438, 38, 46, LIT['honey'][0]) + rect(633, 438, 38, 6, LIT['amber'][0]) + '</g></g>')
    add(rect(651, 444, 2, 40, FRAME))
    add(rect(633, 444, 38, 1.4, FRAME))
    add(rect(645, 462, 1.6, 8, FRAME))
    add(rect(657.4, 462, 1.6, 8, FRAME))
    add(rect(622, 430, 60, 4, '#56675E'))
    add(rect(622, 434, 60, 2, '#1E2A25'))
    # the C mark above the canopy
    add('<g transform="translate(652 425) scale(.028)" fill="#E3B667"><path d="M 148.28 -64 A 161.5 161.5 0 1 0 148.28 64 L 74.22 64 A 98 98 0 1 1 74.22 -64 Z"/><path d="M 0 -8 H 114 V 8 H 0 Z"/><circle r="34"/><circle cx="131.5" r="25.25" fill="none" stroke="#E3B667" stroke-width="15.5"/></g>')
    # roof: solar on the left, a pergola with string lights on the right
    for i in range(5):
        px = 510 + i * 24
        a, b = back((px, ytop), 14), back((px + 20, ytop), 14)
        c, d = back((px + 20, ytop - 9), 34), back((px, ytop - 9), 34)
        add(rect(px + 9, ytop - 9, 1.4, 9, '#141D1A'))
        add(poly([a, b, c, d], '#263C7A'))
        add('<path d="M%s %sL%s %s" stroke="#3D55A0" stroke-width="1"/>' % (f((a[0] + d[0]) / 2), f((a[1] + d[1]) / 2), f((b[0] + c[0]) / 2), f((b[1] + c[1]) / 2)))
        add(poly([a, b, (b[0], b[1] + 1.6), (a[0], a[1] + 1.6)], '#141D1A'))
    # pergola: back frame, rafters, then the front frame
    px0, px1, ph_ = 732, 798, 28
    def post(x, d):
        bx, by = back((x, ytop), d)
        add(rect(bx - 1.1, by - ph_, 2.2, ph_, '#121B17'))
        return bx, by - ph_
    def beam(p, q, w=2.2):
        add('<path d="M%s %sL%s %s" stroke="#121B17" stroke-width="%s"/>' % (f(p[0]), f(p[1]), f(q[0]), f(q[1]), w))
    bl, br = post(px0, 30), post(px1, 30)
    beam(bl, br)
    for i in range(1, 6):
        x = px0 + (px1 - px0) * i / 6
        beam((x, back((x, ytop), 6)[1] - ph_), back((x, back((x, ytop), 6)[1] - ph_), 24), 1.4)
    fl, fr = post(px0, 6), post(px1, 6)
    beam(fl, bl); beam(fr, br)
    beam((fl[0] - 4, fl[1]), (fr[0] + 4, fr[1]), 2.6)
    ytop_l = fl[1] + 2
    # string lights: crisp bulbs on a thin wire
    wx0, wx1 = fl[0], fr[0]
    wire = 'M%s %s Q%s %s %s %s' % (f(wx0), f(ytop_l), f((wx0 + wx1) / 2), f(ytop_l + 14), f(wx1), f(ytop_l))
    add('<path d="%s" fill="none" stroke="#141D1A" stroke-width=".8"/>' % wire)
    for i in range(1, 12):
        t = i / 12
        bx = (1 - t) ** 2 * wx0 + 2 * (1 - t) * t * (wx0 + wx1) / 2 + t * t * wx1
        by = (1 - t) ** 2 * ytop_l + 2 * (1 - t) * t * (ytop_l + 14) + t * t * ytop_l
        add('<circle class="cg-bulb" cx="%s" cy="%s" r="1.25" fill="#F0DDB0"/>' % (f(bx), f(by + 1.2)))
    # planters on the roof
    for x in (718, 812):
        bx, by = back((x, ytop), 12)
        add(rect(bx - 6, by - 7, 12, 7, '#1E2A25'))
        add('<circle cx="%s" cy="%s" r="5.5" fill="%s"/>' % (f(bx), f(by - 10), LEAF))
    return you_xy

def townhomes():
    x0, n, uw = 900, 4, 66
    yw, ph, depth = G - 138, 32, 60
    walls = ['#3D4E46', '#384460', '#4A4C44', '#3D4E46']
    trims = ['#33433C', '#2F3A53', '#3E4039', '#33433C']
    lits = [
        [('amber', 'plant'), ('cream', None), ('honey', 'curtains'), (None, None), ('low', None)],
        [('cream', 'lamp'), (None, None), ('amber', None), ('honey', 'blind'), ('cream', None)],
        [(None, None), ('honey', None), ('tv', None), ('cream', 'floorlamp'), ('amber', None)],
        [('honey', None), ('amber', 'curtains'), ('cream', None), (None, None), ('honey', 'plant')],
    ]
    attic = ['honey', None, 'low', 'cream']
    for i in range(n):
        ux0, ux1 = x0 + uw * i, x0 + uw * (i + 1)
        xm, yp = gable(ux0, ux1, yw, G, ph, depth, walls[i], '#2B3732', ov=3, t=3, seams=4)
        # floor bands
        for k in (1, 2):
            add(rect(ux0, G - 46 * k, uw, 2, trims[i]))
        # attic: one round window centred under the peak
        add('<circle cx="%s" cy="%s" r="5.6" fill="%s"/>' % (f(xm), f(yw - 11), FRAME))
        if attic[i]:
            add('<g class="cg-win"><circle cx="%s" cy="%s" r="4" fill="%s"/><g class="cg-lit"><circle cx="%s" cy="%s" r="4" fill="%s"/></g></g>' % (
                f(xm), f(yw - 11), GLASS, f(xm), f(yw - 11), LIT[attic[i]][0]))
        else:
            add('<circle cx="%s" cy="%s" r="4" fill="%s"/>' % (f(xm), f(yw - 11), GLASS))
        cl, cr = ux0 + 18, ux1 - 18
        L = lits[i]
        # two upper floors: two windows each
        add(window(cl - 10, yw + 10, 20, 26, lit=L[0][0], detail=L[0][1]))
        add(window(cr - 10, yw + 10, 20, 26, lit=L[1][0], detail=L[1][1]))
        add(window(cl - 10, yw + 56, 20, 26, lit=L[2][0], detail=L[2][1]))
        add(window(cr - 10, yw + 56, 20, 26, lit=L[3][0], detail=L[3][1]))
        # ground: door on the outside of each pair, a window beside it
        dl = (i % 2 == 0)
        dx = cl if dl else cr
        wx = cr if dl else cl
        add(door(dx - 8, G - 34, 16, 30, color='#1A2420', lit_transom='honey'))
        add(rect(dx - 11, G - 4, 22, 4, '#56675E'))
        add(rect(dx - 13, G - 2, 26, 2, '#4A5952'))
        add(window(wx - 10, G - 38, 20, 24, lit=L[4][0], detail=L[4][1]))
        if i in (0, 2):
            add(rect(wx - 12, G - 12, 24, 5, '#4A3A2E'))
            for j in range(5):
                add('<circle cx="%s" cy="%s" r="2.6" fill="%s"/>' % (f(wx - 9.5 + j * 4.75), f(G - 12.5), LEAF_LIT if j % 2 else LEAF))
        add(porch_light(dx + (14 if dl else -14), G - 28))
    # end wall of the terrace
    xr = x0 + uw * n
    for k, lit in enumerate(['amber', None, 'honey']):
        add(side_window(xr, 16, yw + 10 + 46 * k, 22, 26, lit=lit))

# ================================================================ ASSEMBLE
def scene():
    add('<g class="cg-scene">')
    sky()
    ridges()
    # shared green + path between the apartments and the terrace
    add(poly([(812, G), (900, G), back((900, G), 120), back((812, G), 120)], LAWN))
    add(poly([(846, G), (866, G), back((866, G), 120), back((846, G), 120)], PATH))
    # side-yard path between the house and the cottage
    add(poly([(394, G), (410, G), back((410, G), 70), back((394, G), 70)], PATH))
    # cast shadows on the ground: solid shapes off each building's right side
    for x1, d in ((240, 60), (392, 64), (1164, 60)):
        add(poly([(x1, G), back((x1, G), d), (back((x1, G), d)[0] + 22, back((x1, G), d)[1]), (x1 + 22, G)], EAVE_SH, ' opacity=".2"'))
    a0 = adu()
    duplex()
    house()
    you = apartment()
    townhomes()
    # front gardens, fences, trees and palms on the shared street
    palm(254, G, 196, 5, 1.05)
    cypress(398, G, 62, 12)
    picket(408, 490, G, 11)
    hedge(82, 128, G, 8)
    hedge(192, 238, G, 8)
    hedge(346, 390, G, 7)
    tree(872, G, 58, 24)
    add(rect(884, G - 8, 16, 2, '#3B4943'))           # bench on the green
    add(rect(885, G - 6, 1.6, 6, '#3B4943'))
    add(rect(896.4, G - 6, 1.6, 6, '#3B4943'))
    tree(26, G, 52, 22)
    palm(1222, G, 224, 6, 1.05)
    palm(1266, G, 156, -4, .9)
    palm(-30, G, 140, 6, .95)
    lamp(58, G + 6, 64)
    lamp(838, G + 6, 64)
    lamp(1196, G + 6, 64)
    # sidewalk, kerb, street
    add(rect(-400, G, W + 800, 10, WALK))
    for x in range(-380, W + 400, 34):
        add(rect(x, G, 1.2, 10, WALK_J))
    # light from the shop windows, as flat shapes on the sidewalk
    for sx0, sx1 in ((502, 618), (686, 802), (633, 671)):
        add('<g class="cg-lit">' + poly([(sx0, G), (sx1, G), (sx1 + 4, G + 10), (sx0 - 4, G + 10)], '#33433C') + '</g>')
    add(rect(-400, G + 10, W + 800, 2, KERB_TOP))
    add(rect(-400, G + 12, W + 800, 3, KERB))
    add(rect(-400, G + 15, W + 800, 200, ROAD))
    for x in range(-380, W + 400, 64):
        add(rect(x, 530, 30, 2, LANE))
    car(950, G + 26)

    # the callout for your window
    yx, yy = you
    add('<g class="cg-you-mark">')
    add('<rect class="cg-you-ring" x="%s" y="%s" width="42" height="38" fill="none" stroke="%s" stroke-width="1.5" opacity=".55"/>' % (f(yx - 21), f(yy - 4), GREEN_L))
    add('<path class="cg-you-line" d="M%s %s V%s" stroke="%s" stroke-width="1.5"/>' % (f(yx), f(yy - 4), f(164), GREEN_L))
    add('<circle class="cg-you-dot" cx="%s" cy="164" r="3.2" fill="%s"/>' % (f(yx), GREEN_L))
    add('<text class="cg-you-label" x="%s" y="150" text-anchor="middle">You</text>' % f(yx + 1))
    add('</g>')
    add('</g>')

scene()
svg = ''.join(out)
label = ('Night over the Inland Empire. A co-op neighbourhood on one street, in front of the San Bernardino '
         'mountains: an apartment building, a terrace of townhomes, a duplex, a house and its backyard cottage, '
         'their windows lit by members. One window, yours, glows green.')
html = ('<div class="art-coop" role="img" aria-label="%s">\n'
        '<svg class="art-coop__svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">\n'
        '%s\n</svg>\n</div>\n') % (label, W, H, svg)
open(os.path.join(ROOT, 'art', 'coop.svg.html'), 'w').write(html)
sec = os.path.join(ROOT, 'sections', 'owned.html')
s = open(sec).read()
a = s.index('<div class="art-coop"')
b = s.index('</figure>', a)
s = s[:a] + html + '    ' + s[b:]
open(sec, 'w').write(s)
# demo page carries its own copy too
demo = os.path.join(ROOT, 'art-coop.html')
d = open(demo).read()
a = d.index('<div class="art-coop"')
b = d.index('</svg>\n</div>', a) + len('</svg>\n</div>\n')
d = d[:a] + html + d[b:]
open(demo, 'w').write(d)
print('wrote', len(html), 'bytes')
