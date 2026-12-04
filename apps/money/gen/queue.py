#!/usr/bin/env python3
"""Generate the waitlist illustration (.art-queue), "Get in line."

   python3 gen/queue.py

A line of neighbours on the sidewalk of the co-op's own street, in daylight. The same
world as the co-op scene (gen/coop.py): the same building types, the same oblique camera
(depth d is drawn as (+0.5d, -0.28d), so every building shows its right side and its roof
the same way), flat colour planes only. No gradients, filters, blur or glow.

Scale: a person is 28 units tall (about 1.75 m, so 16 units to the metre). A door is 34
(1.2 people). A storey is 44. The two-storey duplex is 4.7 people tall to its ridge.

Writes:
  site/art/queue.svg.html        the markup (one root, .art-queue)
  site/sections/join.html        the same markup, inside <div class="queue wrap">
  site/art-queue.html            the demo page, same markup
  site/art/queue.css             only the generated layout block between the @gen markers
  site/css/join.css              everything after "The waitlist illustration (art/queue.css)"
  site/js/join.js                everything after "The waitlist illustration (art/queue.js)"
Edit art/queue.css and art/queue.js by hand; this script copies them into the section files.
"""
import os, re, math, itertools

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')

# ---------------------------------------------------------------- stage
H = 200                      # scene units from the section edge to the top of the art box
XL, XR = -1000, 1000         # the street is drawn this wide; the box shows the middle of it
G = -36                      # the front plane of every building
WB, WF = -22, -6             # sidewalk: back edge, front edge (top of the kerb)
FEET = -13                   # where the line stands, a little behind the middle of the walk
DX, DY = 0.5, -0.28          # oblique depth vector per unit of depth (same as the co-op)
FS = 28 / 180                # people are drawn at 180 units tall and placed at 28

def f(v):
    s = ('%.1f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def poly(p, fill, extra=''):
    return '<path d="M%sZ" fill="%s"%s/>' % (' L'.join(f(x) + ' ' + f(y) for x, y in p), fill, extra)

def rect(x, y, w, h, fill, extra=''):
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="%s"%s/>' % (f(x), f(y), f(w), f(h), fill, extra)

def circ(x, y, r, fill, extra=''):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s"%s/>' % (f(x), f(y), f(r), fill, extra)

def line(x1, y1, x2, y2, stroke, w, extra=''):
    return '<path d="M%s %sL%s %s" stroke="%s" stroke-width="%s"%s/>' % (f(x1), f(y1), f(x2), f(y2), stroke, f(w), extra)

def back(p, d):
    return (p[0] + DX * d, p[1] + DY * d)

# ---------------------------------------------------------------- palette (daylight on paper)
INK = '#16211D'
PAPER, PAPER2, PAPER3 = '#DFE3DE', '#E9ECE7', '#F2F4F1'
RIDGE, RIDGE_SH = '#D3D8DA', '#CAD0D4'          # San Bernardino range, hazy cobalt-grey
SNOW, SNOW_SH = '#EEF0EC', '#DCE0E2'
HILL, HILL_SH = '#CCD4CB', '#C3CCC2'
YARD_BACK = '#C4CEC3'
LAWN, LAWN_LIT = '#B4C6B0', '#BFCFBB'
GRAVEL = '#D2CDBE'
PATH, PATH_SIDE = '#E6E3DA', '#CFCBBF'
WALK, WALK_J, WALK_EDGE = '#E8EBE6', '#D3D8D2', '#C3C9C2'
KERB_LIP, KERB = '#F2F4F1', '#BCC3BB'
TRIM = '#F2F4F1'
GLASS, GLASS_R = '#3A4A52', '#4E626B'
FRAME_D = '#2B3833'
ROOF, ROOF_PLANE, SEAM = '#2B3732', '#56625C', '#4C5852'
SHADE = '#16211D'                               # used at low opacity as a solid shape, never blurred
LEAF, LEAF_LIT = '#2F6A4E', '#3F7D5E'
JAC, JAC_LIT = '#6F7EBB', '#8796CC'             # jacaranda: the street's one cobalt tree
TRUNK = '#5B4A3C'
PALM, PALM_LIT, PALM_SKIRT, PALM_TRUNK, PALM_TRUNK_SH = '#3E6E55', '#558A6C', '#8F8166', '#9C8D74', '#857760'
GREEN_L = '#6FCB9F'

LIT = {   # warm windows: (light, interior shade, sill-light band)
    'amber': ('#E3B667', '#C29548', '#D9AC5E'),
    'honey': ('#EBC98A', '#CDA866', '#E2BF80'),
    'cream': ('#F0DDB0', '#D4BE8C', '#E8D3A4'),
}

out = []
add = out.append

# ================================================================ BUILDING PARTS
def window(x, y, w, h, frame=TRIM, lit=None, detail=None, mullion=True, sill=True, blind=False, transom=False):
    """front window, x/y = top-left of the glass; the frame is drawn around it"""
    s = [rect(x - 1.6, y - 1.6, w + 3.2, h + 3.2, frame), rect(x, y, w, h, GLASS)]
    if lit:
        c, d, b = LIT[lit]
        s.append(rect(x, y, w, h, c))
        s.append(rect(x, y + h * .78, w, h * .22, b))
        if detail == 'curtains':
            s.append(rect(x, y, w * .2, h, d)); s.append(rect(x + w * .8, y, w * .2, h, d))
        elif detail == 'lamp':
            lx = x + w * .3
            s.append(rect(lx - .4, y, .8, h * .3, d))
            s.append(poly([(lx - 3, y + h * .3 + 3), (lx + 3, y + h * .3 + 3), (lx + 2, y + h * .3), (lx - 2, y + h * .3)], d))
        elif detail == 'plant':
            px, py = x + w * .72, y + h
            s.append(rect(px - 3, py - 5, 6, 5, d))
            s.append(poly([(px, py - 5), (px - 5, py - 12), (px - 1.2, py - 7)], d))
            s.append(poly([(px, py - 5), (px + .8, py - 15), (px + 1.8, py - 6)], d))
            s.append(poly([(px + .4, py - 5), (px + 6, py - 11), (px + 2.2, py - 5)], d))
        s.append(rect(x, y, w, 1.8, d)); s.append(rect(x, y, 1.4, h, d))      # the wall's thickness
    else:
        # daylight glass: a dark pane with one crisp reflection band
        s.append(poly([(x + w * .22, y), (x + w * .46, y), (x + w * .16, y + h), (x, y + h), (x, y + h * .62)], GLASS_R))
        if blind:
            s.append(rect(x, y, w, h * .38, '#D9DED7')); s.append(rect(x, y + h * .38, w, 1, '#B9C0B9'))
        elif detail == 'curtains':
            s.append(rect(x, y, w * .2, h, '#E4E8E2')); s.append(rect(x + w * .8, y, w * .2, h, '#E4E8E2'))
    if transom:
        s.append(rect(x, y + h * .28, w, 1.6, frame))
    if mullion:
        s.append(rect(x + w / 2 - .8, y, 1.6, h, frame))
    if sill:
        s.append(rect(x - 3, y + h + 1.6, w + 6, 2.2, frame))
        s.append(rect(x - 3, y + h + 3.8, w + 6, 1, SHADE, ' opacity=".14"'))
    return ''.join(s)

def side_window(x1, u, v, du, dv, frame='#D5DAD4', glass='#2F3D44', lit=None):
    """window on a right side face whose front edge is at x = x1; u = depth, v = y at the front edge"""
    p = [back((x1, v), u), back((x1, v), u + du), back((x1, v + dv), u + du), back((x1, v + dv), u)]
    q = [back((x1, v + 1.4), u + 1.4), back((x1, v + 1.4), u + du - 1.4), back((x1, v + dv - 1.4), u + du - 1.4), back((x1, v + dv - 1.4), u + 1.4)]
    s = [poly(p, frame), poly(q, LIT[lit][1] if lit else glass)]
    s.append(poly([back((x1, v + dv), u - 1), back((x1, v + dv), u + du + 1), back((x1, v + dv + 1.8), u + du + 1), back((x1, v + dv + 1.8), u - 1)], frame))
    return ''.join(s)

def door(x, y, w, h, color, frame=TRIM, glass=False):
    s = [rect(x - 1.8, y - 1.8, w + 3.6, h + 1.8, frame), rect(x, y, w, h, color)]
    if glass:
        s.append(rect(x + w * .25, y + 4, w * .5, h * .3, GLASS))
    s.append(rect(x + w - 3.6, y + h * .54, 1.6, 1.6, '#C9A35E'))
    return ''.join(s)

def gable(x0, x1, ywall, ybase, ph, depth, wall, side, ov=4, t=3, seams=6, lap=None, lap_side=None, step=5):
    """front-gabled shell (as in the co-op scene): side wall, roof plane, fascia, front wall, gable"""
    xm = (x0 + x1) / 2
    s = ph / ((x1 - x0) / 2)
    yp = ywall - ph
    add(poly([(x1, ywall), back((x1, ywall), depth), back((x1, ybase), depth), (x1, ybase)], side))
    if lap_side:
        y = ybase - step
        while y > ywall + 8:
            add(poly([(x1, y), back((x1, y), depth), back((x1, y + .8), depth), (x1, y + .8)], lap_side))
            y -= step
    add(poly([(x1, ywall), back((x1, ywall), depth), back((x1, ywall + 8), depth), (x1, ywall + 8)], SHADE, ' opacity=".16"'))
    P = (xm, yp - t)
    R = (x1 + ov, ywall + ov * s - t)
    add(poly([P, R, back(R, depth), back(P, depth)], ROOF_PLANE))
    for i in range(1, seams):
        a = i / seams
        q = (P[0] + (R[0] - P[0]) * a, P[1] + (R[1] - P[1]) * a)
        b = back(q, depth)
        add(line(q[0], q[1], b[0], b[1], SEAM, .9))
    add(line(P[0], P[1], back(P, depth)[0], back(P, depth)[1], '#6B7771', 1.4))     # ridge cap
    Rb = (x1 + ov, ywall + ov * s)
    add(poly([R, Rb, back(Rb, depth), back(R, depth)], ROOF))
    add(rect(x0, ywall, x1 - x0, ybase - ywall, wall))
    add(poly([(x0, ywall), (xm, yp), (x1, ywall)], wall))
    if lap:
        y = ybase - step
        while y > yp + 3:
            if y >= ywall:
                a_, b_ = x0, x1
            else:
                hw = (y - yp) / s
                a_, b_ = xm - hw, xm + hw
            add(rect(a_, y, b_ - a_, .8, lap))
            y -= step
    # eave shadow under the fascia: a thin solid chevron
    add(poly([(x0, ywall), (xm, yp), (x1, ywall), (x1, ywall + 4), (xm, yp + 4), (x0, ywall + 4)], SHADE, ' opacity=".14"'))
    L = (x0 - ov, ywall + ov * s)
    add(poly([L, (L[0], L[1] - t), P, R, Rb, (xm, yp)], ROOF))
    return xm, yp, s

def flat_box(x0, x1, ytop, ybase, depth, wall, side, top):
    add(poly([(x1, ytop), back((x1, ytop), depth), back((x1, ybase), depth), (x1, ybase)], side))
    add(poly([(x0, ytop), (x1, ytop), back((x1, ytop), depth), back((x0, ytop), depth)], top))
    add(rect(x0, ytop, x1 - x0, ybase - ytop, wall))

def chimney(xm, yp, x1, yw, s, a, d, t=3, ov=4):
    """a brick chimney standing on the right roof slope"""
    P = (xm, yp - t)
    R_ = (x1 + ov, yw + ov * s - t)
    B = back((P[0] + (R_[0] - P[0]) * a, P[1] + (R_[1] - P[1]) * a), d)
    w, dd, hh = 9, 9, 18
    top = B[1] - hh
    r0 = (B[0] + w / 2, B[1] + w / 2 * s)
    add(poly([(r0[0], top), back((r0[0], top), dd), back(r0, dd), r0], '#7A4A33'))
    add(poly([(B[0] - w / 2, top), (B[0] + w / 2, top), r0, (B[0] - w / 2, B[1] - w / 2 * s)], '#9C6246'))
    for k in range(1, 5):
        add(rect(B[0] - w / 2, top + k * 3.6, w, .7, '#87543B'))
    add(poly([(B[0] - w / 2 - 1.2, top - 2), (B[0] + w / 2 + 1.2, top - 2), back((B[0] + w / 2 + 1.2, top - 2), dd), back((B[0] - w / 2 - 1.2, top - 2), dd)], '#B07A5E'))
    add(rect(B[0] - w / 2 - 1.2, top - 2, w + 2.4, 2, '#87543B'))

def cast(x1, d, w=18, y=G, op=.1):
    """the flat shadow a building throws onto the ground off its right side"""
    a = back((x1, y), d)
    add(poly([(x1, y), a, (a[0] + w, a[1]), (x1 + w, y)], SHADE, ' opacity="%s"' % op))

# ================================================================ BACKDROP
def ridges():
    base = G - 4
    far = [(-1500, -104), (-1320, -124), (-1180, -111), (-1040, -138), (-930, -121), (-820, -142), (-700, -126), (-590, -147), (-470, -130), (-360, -151), (-250, -135), (-140, -145), (-40, -132), (60, -148), (170, -138), (290, -158), (380, -176), (450, -164), (540, -152), (650, -169), (760, -145), (880, -157), (1000, -133), (1130, -145), (1260, -123), (1400, -133), (1500, -118)]
    add(poly(far + [(1500, base), (-1500, base)], RIDGE))
    for i in range(1, len(far) - 1):
        (px, py), (nx, ny) = far[i], far[i + 1]
        if py < far[i - 1][1] and py < ny:
            foot = (px + (nx - px) * .4, base)
            add(poly([(px, py), (nx, ny), (nx + (nx - px) * .1, base), foot], RIDGE_SH))
    # San Gorgonio: the highest peak keeps a little snow
    px, py = 380, -176
    lf = lambda t: (px + (290 - px) * t, py + (-158 - py) * t)
    rf = lambda t: (px + (450 - px) * t, py + (-164 - py) * t)
    add(poly([(px, py), lf(.36), (360, -168.5), (365, -171), (370, -168), (375, -170.5)], SNOW))
    add(poly([(px, py), (375, -170.5), (381, -167.5), (387, -170), (392, -167), rf(.5)], SNOW_SH))
    hills = [(-1500, -75), (-1320, -87), (-1150, -78), (-980, -92), (-800, -81), (-640, -94), (-480, -81), (-320, -90), (-160, -78), (0, -89), (160, -76), (330, -92), (500, -80), (680, -90), (860, -78), (1040, -89), (1220, -76), (1400, -86), (1500, -81)]
    d = 'M%s %s' % (f(hills[0][0]), f(hills[0][1]))
    for i in range(1, len(hills)):
        (ax, ay), (bx, by) = hills[i - 1], hills[i]
        mx = (ax + bx) / 2
        d += ' C%s %s %s %s %s %s' % (f(mx), f(ay), f(mx), f(by), f(bx), f(by))
    add('<path d="%s L1500 %s L-1500 %sZ" fill="%s"/>' % (d, base, base, HILL))
    add(rect(XL, G - 16, XR - XL, 16, YARD_BACK))           # back yards: one ground plane every lot sits on

# ================================================================ PLANTS
tree_n = [0]
def tree(x, yb, h, r, leaf=LEAF, lit=LEAF_LIT, trunk=TRUNK):
    tree_n[0] += 1
    cid = 'aq-tc%d' % tree_n[0]
    cy = yb - h
    add(poly([(x - 1.6, yb), (x - 1, cy + r * .4), (x + 1, cy + r * .4), (x + 1.6, yb)], trunk))
    add('<clipPath id="%s"><circle cx="%s" cy="%s" r="%s"/></clipPath>' % (cid, f(x), f(cy), f(r)))
    add(circ(x, cy, r, lit))
    add(circ(x + r * .28, cy + r * .24, r, leaf, ' clip-path="url(#%s)"' % cid))

def jacaranda(x, yb):
    """a jacaranda in bloom: a short trunk forking into limbs under a wide umbrella of blossom"""
    T = '#5B4A3C'
    add(poly([(x - 2.2, yb), (x - 1.6, yb - 24), (x + 1.6, yb - 24), (x + 2.2, yb)], T))
    for (ax, ay, bx, by, w) in ((x - .6, yb - 22, x - 20, yb - 48, 1.6), (x + .4, yb - 22, x + 18, yb - 50, 1.6),
                                (x, yb - 23, x - 2, yb - 56, 1.3), (x - 12, yb - 38, x - 30, yb - 50, 1)):
        add(poly([(ax - w, ay), (bx - w * .5, by), (bx + w * .5, by), (ax + w, ay)], T))
    lobes = [(x - 30, yb - 54, 13, 9), (x - 16, yb - 63, 15, 11), (x + 2, yb - 67, 16, 11.5), (x + 19, yb - 62, 15, 10.5),
             (x + 31, yb - 53, 11, 8), (x - 6, yb - 53, 15, 9.5), (x + 13, yb - 51, 13, 8.5), (x - 22, yb - 49, 10, 7)]
    tree_n[0] += 1
    cid = 'aq-tc%d' % tree_n[0]
    el = lambda cx, cy, rx, ry, extra='': '<ellipse cx="%s" cy="%s" rx="%s" ry="%s"%s/>' % (f(cx), f(cy), f(rx), f(ry), extra)
    add('<clipPath id="%s">%s</clipPath>' % (cid, ''.join(el(*l) for l in lobes)))
    add('<g fill="%s">%s</g>' % (JAC_LIT, ''.join(el(*l) for l in lobes)))
    add('<g fill="%s" clip-path="url(#%s)">%s</g>' % (JAC, cid, ''.join(el(cx + rx * .26, cy + ry * .5, rx, ry) for cx, cy, rx, ry in lobes)))
    # blossom clusters catching the light, on the upper left of the big lobes
    add('<g fill="#A0AADA">%s</g>' % ''.join(el(cx - rx * .42, cy - ry * .4, rx * .16, ry * .14) + el(cx - rx * .12, cy - ry * .6, rx * .12, ry * .1) for cx, cy, rx, ry in lobes))
    # fallen blossom on the walk below: a few flat petals
    for dx_, dy_ in ((-16, -9), (-9, -15), (-3, -10), (6, -13), (12, -8), (19, -16), (24, -11), (-22, -14), (30, -9), (-28, -10)):
        add('<ellipse cx="%s" cy="%s" rx="1.3" ry=".55" fill="%s"/>' % (f(x + dx_), f(dy_), JAC_LIT))

def cypress(x, yb, h, w):
    top = yb - h
    add(rect(x - .8, yb - 3, 1.6, 3, TRUNK))
    add('<path d="M%s %s C%s %s %s %s %s %s C%s %s %s %s %s %sZ" fill="%s"/>' % (
        f(x), f(top), f(x - w * .7), f(top + h * .3), f(x - w * .6), f(yb - 5), f(x), f(yb - 2.5),
        f(x + w * .6), f(yb - 5), f(x + w * .7), f(top + h * .3), f(x), f(top), LEAF))
    add('<path d="M%s %s C%s %s %s %s %s %sZ" fill="%s"/>' % (
        f(x), f(top), f(x - w * .7), f(top + h * .3), f(x - w * .6), f(yb - 5), f(x), f(yb - 2.5), LEAF_LIT))

def palm(x, yb, h, lean, size=1.0):
    tx, ty = x + lean, yb - h
    add('<path d="M%s %s Q%s %s %s %s L%s %s Q%s %s %s %sZ" fill="%s"/>' % (
        f(x - 2.6), f(yb), f(x - 2.1 + lean * .2), f(yb - h * .55), f(tx - 1.6), f(ty),
        f(tx + 1.6), f(ty), f(x + 2.1 + lean * .2), f(yb - h * .55), f(x + 2.6), f(yb), PALM_TRUNK_SH))
    add('<path d="M%s %s Q%s %s %s %s L%s %s Q%s %s %s %sZ" fill="%s"/>' % (
        f(x - 2.6), f(yb), f(x - 2.1 + lean * .2), f(yb - h * .55), f(tx - 1.6), f(ty),
        f(tx), f(ty), f(x + lean * .2), f(yb - h * .55), f(x), f(yb), PALM_TRUNK))
    sk = 11 * size
    zz = [(tx - 5 * size, ty + 2)]
    for i in range(7):
        xx = tx - 3.4 * size + 6.8 * size * i / 6
        zz.append((xx, ty + sk - (0 if i % 2 == 0 else 3 * size)))
    zz.append((tx + 5 * size, ty + 2))
    add(poly(zz, PALM_SKIRT))
    angs = [-170, -146, -122, -101, -79, -58, -34, -10, 166, 14]
    for a in angs:
        L = (20 if abs(a + 90) < 60 else 23) * size
        ar = math.radians(a)
        ex, ey = tx + L * math.cos(ar), ty + L * math.sin(ar) + abs(math.cos(ar)) * 7.5 * size
        mx_, my_ = tx + L * .55 * math.cos(ar), ty + L * .55 * math.sin(ar) - 1.6 * size
        nx, ny = -(ey - ty), (ex - tx)
        nl = math.hypot(nx, ny) or 1
        wv = 3 * size
        nx, ny = nx / nl * wv, ny / nl * wv
        col = PALM_LIT if a < -90 or a > 90 else PALM
        add('<path d="M%s %s Q%s %s %s %s Q%s %s %s %sZ" fill="%s"/>' % (
            f(tx), f(ty), f(mx_ + nx), f(my_ + ny), f(ex), f(ey), f(mx_ - nx), f(my_ - ny), f(tx), f(ty), col))
    add(circ(tx, ty, 2.4 * size, PALM))

def shrub(x, yb, r, leaf=LEAF, lit=LEAF_LIT):
    tree_n[0] += 1
    cid = 'aq-tc%d' % tree_n[0]
    add('<clipPath id="%s"><ellipse cx="%s" cy="%s" rx="%s" ry="%s"/></clipPath>' % (cid, f(x), f(yb), f(r * 1.25), f(r)))
    add('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>' % (f(x), f(yb), f(r * 1.25), f(r), lit))
    add('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" clip-path="url(#%s)"/>' % (f(x + r * .35), f(yb + r * .3), f(r * 1.25), f(r), leaf, cid))

def agave(x, yb, s=1.0):
    """drought planting, Inland Empire front yards: a flat rosette of blades"""
    for a, L, c in ((-160, 9, '#7FA593'), (-128, 11, '#6D9483'), (-100, 12, '#7FA593'), (-76, 12, '#6D9483'), (-50, 11, '#7FA593'), (-20, 9, '#6D9483')):
        ar = math.radians(a)
        ex, ey = x + L * s * math.cos(ar), yb + L * s * math.sin(ar)
        nx, ny = -math.sin(ar) * 1.5 * s, math.cos(ar) * 1.5 * s
        add(poly([(x - nx, yb - ny * .3), (ex, ey), (x + nx, yb + ny * .3)], c))

def hedge(x0, x1, y, h):
    add(rect(x0, y - h, x1 - x0, h, LEAF))
    add(rect(x0, y - h, x1 - x0, 1.8, LEAF_LIT))

def picket(x0, x1, yb, h, step=3.4, gate=None):
    """a low picket fence along the back edge of the walk; gate = (xa, xb) leaves an opening"""
    s = []
    x = x0
    while x <= x1 - 1:
        if not (gate and gate[0] - .5 < x < gate[1]):
            s.append(poly([(x, yb), (x, yb - h + 1), (x + .6, yb - h), (x + 1.2, yb - h + 1), (x + 1.2, yb)], TRIM))
        x += step
    for yy in (yb - h + 2.4, yb - 3):
        if gate:
            s.append(rect(x0, yy, gate[0] - x0, 1, '#C9CFC8'))
            s.append(rect(gate[1], yy, x1 - gate[1], 1, '#C9CFC8'))
        else:
            s.append(rect(x0, yy, x1 - x0, 1, '#C9CFC8'))
    add(''.join(s))

def lamp(x, yb, h):
    add(rect(x - .9, yb - h, 1.8, h, '#4B5751'))
    add(rect(x - .9, yb - h, 8, 1.4, '#4B5751'))
    add(rect(x + 3, yb - h + 1.4, 5.4, 2.2, '#E9ECE7'))

# ================================================================ BUILDINGS
def bungalow_home(x0):
    """The home the line leads to: a green Craftsman bungalow, porch light on, front door open."""
    w = 128
    x1, yw, ph, depth = x0 + w, G - 52, 38, 60
    WALL, SIDE, LAP, LAP_S = '#2E7A5C', '#1F5B45', '#2A7055', '#1C5540'
    pl, pr = x0 + 2, x0 + 74
    xm, yp, s = gable(x0, x1, yw, G, ph, depth, WALL, SIDE, seams=7, lap=LAP, lap_side=LAP_S, step=4.6)
    chimney(xm, yp, x1, yw, s, .34, 26)
    # attic: a three-light window centred under the peak
    aw, ah = 22, 13
    add(window(xm - aw / 2, yw - 22, aw, ah, lit='honey', mullion=False, sill=True))
    add(rect(xm - aw / 2 + aw / 3 - .7, yw - 22, 1.4, ah, TRIM))
    add(rect(xm - aw / 2 + aw * 2 / 3 - .7, yw - 22, 1.4, ah, TRIM))
    # porch bay (left), under a shed roof on two tapered columns standing on stone piers
    add(rect(pl, G - 42, pr - pl, 38, '#25684D'))                         # porch shade on the wall
    # the open door: warm light inside, the leaf swung in against the left jamb
    dx0, dw, dh = x0 + 46, 16, 34
    col_r = pl + 4 + 2.6                      # the left column's outer edge at the pier
    pwx = (col_r + 4.2 + dx0 - 1.8) / 2       # centred between the pier and the door frame
    add(window(pwx - 10, G - 34, 20, 22, lit='amber', detail='lamp'))
    add(rect(dx0 - 1.8, G - 4 - dh - 1.8, dw + 3.6, dh + 1.8, TRIM))
    add(rect(dx0, G - 4 - dh, dw, dh, LIT['cream'][0]))
    add(rect(dx0, G - 4 - 6, dw, 6, LIT['honey'][0]))                   # the hall floor, catching light
    add(poly([(dx0, G - 4 - dh), (dx0 + 4.5, G - 4 - dh + 2), (dx0 + 4.5, G - 4 - 1.5), (dx0, G - 4)], '#1C5540'))
    add('<rect class="aq-doordim" x="%s" y="%s" width="%s" height="%s" fill="#1C5540"/>' % (f(dx0 + 4.5), f(G - 4 - dh), f(dw - 4.5), f(dh)))
    # porch light beside the door
    lx = (dx0 + dw + 1.8 + pr - 4 - 1.7) / 2              # centred between the door frame and the column
    add(rect(lx - 1.3, G - 30, 2.6, 3.6, '#F0DDB0'))
    add('<rect class="aq-lamp" x="%s" y="%s" width="2.6" height="3.6" fill="#B9BFB8"/>' % (f(lx - 1.3), f(G - 30)))
    add(rect(lx - 2, G - 31.2, 4, 1.4, ROOF))
    # porch roof: a shed band with its fascia, then the columns
    add(poly([(pl - 3, G - 47), (pr + 3, G - 47), (pr + 3, G - 43), (pl - 3, G - 43)], ROOF_PLANE))
    add(rect(pl - 3, G - 43, pr - pl + 6, 3.4, ROOF))
    add(rect(pl - 3, G - 39.6, pr - pl + 6, 2.4, SHADE, ' opacity=".14"'))
    for px in (pl + 4, pr - 4):
        add(poly([(px - 2.6, G - 16), (px - 1.7, G - 39.6), (px + 1.7, G - 39.6), (px + 2.6, G - 16)], TRIM))
        add(rect(px - 4.2, G - 16, 8.4, 12, '#8E958E'))
        add(rect(px - 4.6, G - 17.4, 9.2, 1.6, '#A9AFA9'))
        for yy in (G - 12, G - 8):
            add(rect(px - 4.2, yy, 8.4, .7, '#7D847D'))
    # porch deck and steps down to the walk
    add(rect(pl - 3, G - 4, pr - pl + 6, 4, '#A9AFA9'))
    add(rect(pl - 3, G - 4, pr - pl + 6, 1, '#C9CEC8'))
    # right bay: a picture window, centred in the bay, with a transom
    bx0, bx1 = pr, x1
    pw = 34
    add(window((bx0 + bx1) / 2 - pw / 2, G - 40, pw, 26, lit='cream', detail='curtains', transom=True))
    # flower box under it
    fx = (bx0 + bx1) / 2
    add(rect(fx - 19, G - 9.4, 38, 4.4, '#8A5512'))
    for j in range(7):
        add(circ(fx - 15 + j * 5, G - 10, 2.3, '#E3B667' if j % 2 else '#3F7D5E'))
    # side wall: one window, centred in the side
    add(side_window(x1, depth / 2 - 12, G - 40, 24, 24, lit='amber'))
    return dict(door=(dx0, dw), x1=x1, depth=depth)

def duplex(x0):
    w = 156
    x1, yw, ph, depth = x0 + w, G - 80, 40, 58
    xm, yp, s = gable(x0, x1, yw, G, ph, depth, '#7584AA', '#5C6A93', seams=8, lap='#6D7CA3', lap_side='#55638B', step=5)
    add(rect(xm - .8, yw, 1.6, G - yw, '#6979A0'))                       # party line between the two homes
    add(rect(x0, G - 41, w, 2, '#6979A0'))                                # floor band
    add(window(xm - 7, yw - 25, 14, 13, mullion=False))                   # attic, centred under the peak
    cols = [x0 + w * k / 8 for k in (1, 3, 5, 7)]
    ups = [('curtains', False), (None, True), (None, False), ('curtains', False)]
    for cx, (det, bl) in zip(cols, ups):
        add(window(cx - 10, yw + 9, 20, 22, detail=det, blind=bl))
    add(window(cols[0] - 10, G - 34, 20, 22, detail='curtains'))
    add(window(cols[3] - 10, G - 34, 20, 22, blind=True))
    for cx in (cols[1], cols[2]):
        add(door(cx - 8, G - 34, 16, 34, '#8A5512', glass=True))
    add(poly([(cols[1] - 14, G - 40), (cols[2] + 14, G - 40), (cols[2] + 14, G - 37), (cols[1] - 14, G - 37)], ROOF))
    add(rect(cols[1] - 14, G - 37, cols[2] - cols[1] + 28, 2, SHADE, ' opacity=".14"'))
    add(side_window(x1, depth / 2 - 11, yw + 9, 22, 22))
    add(side_window(x1, depth / 2 - 11, G - 34, 22, 22))
    return dict(x1=x1, depth=depth)

def townhomes(x0, n=4, uw=66, walls=None, sides=None, bands=None):
    yw, ph, depth = G - 120, 28, 58
    walls = walls or ['#8DA596', '#C2AC80', '#7584AA', '#8DA596']
    sides = sides or ['#6E8677', '#A28E64', '#5C6A93', '#6E8677']
    bands = bands or ['#809888', '#B39F74', '#6D7CA3', '#809888']
    doors = ['#16211D', '#0E6B4E', '#8A5512', '#24409E']
    for i in range(n):
        ux0, ux1 = x0 + uw * i, x0 + uw * (i + 1)
        xm, yp, s = gable(ux0, ux1, yw, G, ph, depth, walls[i], sides[i], ov=3, t=2.6, seams=4)
        for k in (1, 2):
            add(rect(ux0, G - 40 * k, uw, 1.8, bands[i]))
        add(circ(xm, yw - 10, 5, TRIM))                                  # round attic window, centred under the peak
        add(circ(xm, yw - 10, 3.6, GLASS))
        add(poly([(xm - 1.4, yw - 13.4), (xm + 1, yw - 13.4), (xm - 2.4, yw - 6.6), (xm - 3.6, yw - 8)], GLASS_R))
        cl, cr = ux0 + uw * .27, ux1 - uw * .27
        for k in (2, 1):
            yy = G - 40 * k - 40 + 8
            add(window(cl - 9, yy, 18, 22, detail='curtains' if (i + k) % 3 == 0 else None, blind=(i + k) % 3 == 1))
            add(window(cr - 9, yy, 18, 22, blind=(i + k) % 4 == 2))
        dl = (i % 2 == 0)
        dx, wx = (cl, cr) if dl else (cr, cl)
        add(door(dx - 8, G - 34, 16, 31, doors[i % 4], glass=True))
        add(rect(dx - 11, G - 3, 22, 3, '#C9CEC8'))
        add(window(wx - 9, G - 34, 18, 22, detail='curtains' if i % 2 else None))
        if i in (0, 2):
            add(rect(wx - 11, G - 11.4, 22, 4.2, '#8A5512'))
            for j in range(5):
                add(circ(wx - 8.4 + j * 4.2, G - 12, 2.1, '#3F7D5E' if j % 2 else '#E3B667'))
    xr = x0 + uw * n
    for k in range(3):
        add(side_window(xr, depth / 2 - 11, G - 40 * k - 32, 22, 22))
    return dict(x1=xr, depth=depth)

def apartment(x0):
    """the co-op's apartment building: shops on the street, three floors of homes, solar on the roof"""
    w = 300
    x1, ytop, depth = x0 + w, G - 130, 62
    ret = G - 50                                                          # top of the ground floor
    flat_box(x0, x1, ytop, G, depth, '#6F857B', '#55685F', '#8A9C93')
    add(poly([back((x0, ytop), 4), back((x1, ytop), 4), back((x1, ytop), 6), back((x0, ytop), 6)], '#7C8E85'))
    add(rect(x0 - 2.6, ytop - 2, w + 5.2, 4, '#98AAA1'))
    add(rect(x0, ytop + 2, w, 8, '#677C72'))
    for k in range(2):
        add(rect(x0, ret - 40 * (k + 1), w, 2, '#64796F'))
    for k in range(3):
        y = ret - 40 * k
        add(poly([(x1, y), back((x1, y), depth), back((x1, y + 2), depth), (x1, y + 2)], '#4B5D55'))
    for k in range(2):
        add(side_window(x1, depth / 2 - 13, ret - 40 * (k + 1) + 8, 26, 24, frame='#43544C'))
    cols = [x0 + w * (2 * i + 1) / 12 for i in range(6)]
    plan = {(2, 0): 'curtains', (2, 3): 'blind', (1, 1): 'plant', (1, 4): 'curtains', (0, 2): 'blind', (0, 5): 'curtains',
            (2, 5): 'blind', (0, 0): 'curtains'}
    for k in range(2):
        for c, cx in enumerate(cols):
            det = plan.get((k, c))
            wy = ret - 40 * (k + 1) + 8
            if det == 'plant':
                add(window(cx - 14, wy, 28, 24, frame=FRAME_D, lit='honey', detail='plant'))
            else:
                add(window(cx - 14, wy, 28, 24, frame=FRAME_D, detail=det if det == 'curtains' else None, blind=(det == 'blind')))
    # ground floor: a shop either side of the lobby, green awnings
    add(rect(x0, ret, w, 3, '#5C7066'))
    lob = (x0 + w / 2)
    for sx0, sx1 in ((x0 + 10, lob - 26), (lob + 26, x1 - 10)):
        add(rect(sx0 - 1.6, ret + 10, sx1 - sx0 + 3.2, G - ret - 10, FRAME_D))
        add(rect(sx0, ret + 12, sx1 - sx0, G - ret - 14, GLASS))
        add(poly([(sx0 + (sx1 - sx0) * .1, ret + 12), (sx0 + (sx1 - sx0) * .26, ret + 12), (sx0 + (sx1 - sx0) * .14, G - 2), (sx0 - 0, G - 2)], GLASS_R))
        for i in range(1, 3):
            add(rect(sx0 + (sx1 - sx0) * i / 3 - .8, ret + 12, 1.6, G - ret - 14, FRAME_D))
        # awning: a flat slanted plane, scalloped edge drawn as one shape
        aw0, aw1 = sx0 - 3, sx1 + 3
        add(poly([(aw0, ret + 4), (aw1, ret + 4), (aw1 + 1, ret + 11), (aw0 - 1, ret + 11)], '#0E6B4E'))
        n = int((aw1 - aw0) / 8)
        for i in range(n):
            if i % 2 == 0:
                a_ = aw0 - 1 + (aw1 - aw0 + 2) * i / n
                b_ = aw0 - 1 + (aw1 - aw0 + 2) * (i + 1) / n
                add(poly([(a_ + (b_ - a_) * .0, ret + 4.4), (b_, ret + 4.4), (b_ + .3, ret + 11), (a_ + .3, ret + 11)], '#1A8962'))
        add(rect(aw0 - 1, ret + 11, aw1 - aw0 + 2, 1.6, SHADE, ' opacity=".16"'))
    # lobby: glazed doors under a canopy, the Clear mark above
    add(rect(lob - 17, G - 40, 34, 40, FRAME_D))
    add(rect(lob - 15.4, G - 38.4, 30.8, 38.4, LIT['honey'][0]))
    add(rect(lob - .8, G - 38.4, 1.6, 38.4, FRAME_D))
    add(rect(lob - 15.4, G - 32, 30.8, 1.2, FRAME_D))
    add(rect(lob - 6, G - 22, 1.4, 7, FRAME_D)); add(rect(lob + 4.6, G - 22, 1.4, 7, FRAME_D))
    add(rect(lob - 24, G - 45, 48, 3.6, '#98AAA1'))
    add(rect(lob - 24, G - 41.4, 48, 1.8, SHADE, ' opacity=".18"'))
    add('<g transform="translate(%s %s) scale(.028)" fill="#E3B667"><path d="M 148.28 -64 A 161.5 161.5 0 1 0 148.28 64 L 74.22 64 A 98 98 0 1 1 74.22 -64 Z"/><path d="M 0 -8 H 114 V 8 H 0 Z"/><circle r="34"/><circle cx="131.5" r="25.25" fill="none" stroke="#E3B667" stroke-width="15.5"/></g>' % (f(lob - 1.4), f(G - 49.6)))
    add(rect(lob - 18, G, 36, 0, FRAME_D))
    # roof: solar on the left, planters
    for i in range(5):
        px = x0 + 14 + i * 22
        a, b = back((px, ytop), 12), back((px + 18, ytop), 12)
        c, d = back((px + 18, ytop - 8), 30), back((px, ytop - 8), 30)
        add(rect(px + 8, ytop - 8, 1.2, 8, '#4B5751'))
        add(poly([a, b, c, d], '#24409E'))
        add(line((a[0] + d[0]) / 2, (a[1] + d[1]) / 2, (b[0] + c[0]) / 2, (b[1] + c[1]) / 2, '#3A5CC9', .8))
        add(poly([a, b, (b[0], b[1] + 1.4), (a[0], a[1] + 1.4)], '#1C3281'))
    for x in (x0 + 150, x0 + 196, x0 + 242):
        bx, by = back((x, ytop), 12)
        add(rect(bx - 5, by - 6, 10, 6, '#5C6C64'))
        add(circ(bx, by - 9, 5, LEAF_LIT))
        add(circ(bx + 1.4, by - 8, 4, LEAF))
    return dict(x1=x1, depth=depth)

def adu(x0, d0=52):
    """backyard cottage behind the home: a shed roof, its own front door"""
    fx0, fyb = back((x0, G), d0)
    fx1 = fx0 + 58
    yt_l, yt_r = fyb - 50, fyb - 40
    depth = 34
    add(poly([(fx1, yt_r), back((fx1, yt_r), depth), back((fx1, fyb), depth), (fx1, fyb)], '#958A70'))
    sl = (yt_r - yt_l) / (fx1 - fx0)
    add(poly([(fx0 - 3, yt_l - 3 * sl - 2.6), (fx1 + 3, yt_r + 3 * sl - 2.6), back((fx1 + 3, yt_r + 3 * sl - 2.6), depth), back((fx0 - 3, yt_l - 3 * sl - 2.6), depth)], ROOF_PLANE))
    add(poly([(fx0, yt_l), (fx1, yt_r), (fx1, fyb), (fx0, fyb)], '#B6AA8D'))
    xx = fx0 + 5
    while xx < fx1 - 2:
        add(rect(xx, yt_l + (xx - fx0) * sl, .9, fyb - yt_l - (xx - fx0) * sl, '#ABA083'))
        xx += 5.5
    add(poly([(fx0, yt_l), (fx1, yt_r), (fx1, yt_r + 3.6), (fx0, yt_l + 3.6)], SHADE, ' opacity=".14"'))
    add(poly([(fx0 - 3, yt_l - 3 * sl - 2.6), (fx1 + 3, yt_r + 3 * sl - 2.6), (fx1 + 3, yt_r + 3 * sl), (fx0 - 3, yt_l - 3 * sl)], ROOF))
    add(door(fx0 + 9, fyb - 31, 14, 31, '#0E6B4E', glass=True))
    add(window(fx0 + 31, fyb - 34, 20, 18, detail='curtains'))
    return dict(x1=fx1, base=fyb)

def bungalow2(x0, wall='#B9A983', side='#99895F', lap='#AE9E78', lap_s='#8F8158'):
    """a neighbour's bungalow (wide screens only)"""
    w = 124
    x1, yw, ph, depth = x0 + w, G - 52, 38, 58
    xm, yp, s = gable(x0, x1, yw, G, ph, depth, wall, side, seams=6, lap=lap, lap_side=lap_s, step=4.6)
    add(window(xm - 8, yw - 23, 16, 12, mullion=False))
    add(window(x0 + 18, G - 38, 26, 24, detail='curtains'))
    add(door(x0 + w / 2 - 8, G - 38, 16, 34, '#16211D', glass=True))       # centred in the wall
    add(window(x1 - 44, G - 38, 26, 24, blind=True))
    add(rect(x0 + w / 2 - 16, G - 44, 32, 3, ROOF))
    add(rect(x0 + w / 2 - 16, G - 4, 32, 4, '#A9AFA9'))
    add(side_window(x1, depth / 2 - 12, G - 38, 24, 24))
    return dict(x1=x1, depth=depth)

# ================================================================ PEOPLE
# Drawn at about 180 units tall, feet on y = 0, facing right (toward home), then placed at FS.
# Flat shading: each material is a flat base plus a flat lighter plane on the lit (left, sunward)
# side; the plane is a clipped copy of the shape, never a filter or gradient.
MAT = {
    'ink':    ('#1C2924', '#33443D'),
    'ink2':   ('#26352F', '#3E4F47'),
    'grey':   ('#5A635E', '#7B847F'),
    'light':  ('#A4ACA7', '#C8CEC8'),
    'paper':  ('#D9DED7', '#F3F5F1'),
    'green':  ('#0E6A4D', '#1A8962'),
    'greenl': ('#5BB388', '#8ED6B1'),
    'amber':  ('#8F5A17', '#B37528'),
    'amberl': ('#D3A14F', '#EAC784'),
    'cobalt': ('#22409F', '#3A5CC9'),
    'cobaltl': ('#6676B5', '#8C9AD0'),
    'box':    ('#C39752', '#DDB673'),
    't1':     ('#D3A257', '#E8C07A'),
    't2':     ('#A9732F', '#C68E48'),
    't3':     ('#83531A', '#A16A2A'),
    't4':     ('#5C3A10', '#7D5221'),
}
SLEEVE = {'ink': '#131E1A', 'ink2': '#1C2A24', 'grey': '#4B544F', 'light': '#939B96', 'paper': '#C6CCC5',
          'green': '#0A5A42', 'greenl': '#4CA479', 'cobalt': '#1B3587', 'cobaltl': '#5565A6'}
NECK = {'t1': '#B5853D', 't2': '#8C5B22', 't3': '#6A4213', 't4': '#4A2E0B'}
TONE = {k: MAT[k][0] for k in ('t1', 't2', 't3', 't4')}

_ids = itertools.count(1)
def _uid(): return 'aqc%d' % next(_ids)

def _lit(el, base, light, dx, dy):
    cid = _uid()
    return (f'<clipPath id="{cid}">{el}/></clipPath><g clip-path="url(#{cid})">'
            f'{el} fill="{light}"/>{el} fill="{base}" transform="translate({f(dx)} {f(dy)})"/></g>')

def P(d, fill, extra='', lit=(3, 1)):
    if fill.startswith('@'):
        base, light = MAT[fill[1:]]
        return _lit(f'<path d="{d}"', base, light, *lit)
    return f'<path d="{d}" fill="{fill}"{extra}/>'

def S(d, stroke, w, extra=''):
    if stroke.startswith('@'):
        key = stroke[1:]
        base, light = SLEEVE.get(key, MAT[key][0]), MAT[key][1]
        cap = f'fill="none" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"'
        return (f'<path d="{d}" {cap} stroke="{light}" transform="translate(-2 -.4)"/>'
                f'<path d="{d}" {cap} stroke="{base}"/>')
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'

def E(cx, cy, rx, ry, fill, extra='', lit=(2.6, .8)):
    if fill.startswith('@'):
        base, light = MAT[fill[1:]]
        return _lit(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}"', base, light, *lit)
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"{extra}/>'

def C(cx, cy, r, fill, extra='', lit=(2, .6)):
    if fill.startswith('@'): return E(cx, cy, r, r, fill, extra, lit)
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}"{extra}/>'

def R(x, y, w, h, fill, rx=0, extra='', lit=(2.4, .8)):
    if fill.startswith('@'):
        base, light = MAT[fill[1:]]
        return _lit(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}"', base, light, *lit)
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}"{extra}/>'

def leg(hx, hy, ax, ay, wt, wb, fill):
    return P(f'M{f(hx-wt/2)} {f(hy+wt/2)} A{f(wt/2)} {f(wt/2)} 0 0 1 {f(hx+wt/2)} {f(hy+wt/2)} L{f(ax+wb/2)} {f(ay)} L{f(ax-wb/2)} {f(ay)} Z', fill, lit=(2.6, 0))

def shoe(x0, l, h, fill, sole=None):
    d = f'M{f(x0)} 0 V{f(-h+2.5)} Q{f(x0)} {f(-h)} {f(x0+2.5)} {f(-h)} H{f(x0+l-h*1.1)} C{f(x0+l-h*.3)} {f(-h)} {f(x0+l)} {f(-h*.55)} {f(x0+l)} 0 Z'
    s = P(d, fill)
    if sole: s += R(x0, -2.4, l, 2.4, sole, 1.2)
    return s

def head(cx, cy, rx, ry, tone):
    return E(cx, cy, rx, ry, '@' + tone, lit=(3, .6))

def neck(cx, top, bot, w, tone):
    return R(cx - w/2, top, w, bot - top, NECK[tone], w/2)

def hand(x, y, tone, r=4.6): return C(x, y, r, TONE[tone])

def torso(x1, x2, top, hem, flare=0, r=10):
    cx = (x1 + x2) / 2
    return (f'M{f(x1)} {f(top+r)} C{f(x1)} {f(top+2)} {f(cx-(x2-x1)*.28)} {f(top)} {f(cx)} {f(top)} '
            f'C{f(cx+(x2-x1)*.3)} {f(top)} {f(x2)} {f(top+3)} {f(x2)} {f(top+r)} '
            f'L{f(x2+flare)} {f(hem-4)} Q{f(x2+flare)} {f(hem)} {f(x2+flare-4)} {f(hem)} '
            f'L{f(x1-flare+4)} {f(hem)} Q{f(x1-flare)} {f(hem)} {f(x1-flare)} {f(hem-4)} Z')

LIT5 = (-5, 1.2)    # torso shading: the base is pushed right, leaving a lit plane down the left side

# ---- the neighbours. Each returns (svg parts, body centre x, (x0, width, height)) in figure units.
def plant():
    """Front of the line: long light coat, carrying a potted plant home."""
    t = 't4'; g = []
    g += [leg(25, -62, 22, -6, 11, 9, '@ink'), leg(33, -62, 38, -6, 11, 9, '@ink')]
    g += [shoe(13, 18, 7.5, '#16211D'), shoe(30, 18, 7.5, '#16211D')]
    g += [P('M18 -172 C16 -158 15 -146 17 -136 L30 -136 L29 -166 Z', '#16211D')]
    g += [P(torso(11, 46, -156, -52, 4, 13), '@paper', lit=LIT5)]
    g += [S('M54 -116 Q58 -134 62 -150 M56 -116 Q60 -146 70 -160 M58 -116 Q68 -130 78 -134', '#0A5440', 3)]
    g += [P('M62 -150 C54 -158 54 -172 60 -180 C68 -172 70 -160 62 -150 Z', '@green'),
          P('M70 -160 C62 -170 64 -186 74 -192 C82 -184 82 -168 70 -160 Z', '@greenl'),
          P('M78 -134 C80 -146 92 -152 100 -146 C96 -136 88 -132 78 -134 Z', '@green'),
          P('M55 -118 C48 -126 50 -140 58 -146 C65 -138 64 -126 55 -118 Z', '@greenl')]
    g += [hand(69, -98, t, 4.4)]
    g += [P('M42 -118 L70 -118 L66 -88 Q66 -85 63 -85 L49 -85 Q46 -85 46 -88 Z', '@amber', lit=(-4, 0)), R(40, -122, 32, 7, '#A8691C', 2)]
    g += [S('M34 -146 Q35 -121 45 -103', '@paper', 11), hand(48, -101, t)]
    g += [neck(30, -168, -154, 7.5, t), head(32, -174, 10.5, 12, t)]
    g += [P('M20.5 -172 C19 -186 28 -190 34 -189 C41 -188 44 -183 44 -178 C37 -180 31 -178 28 -171 L27 -160 C23 -160 20.5 -165 20.5 -172 Z', '#16211D')]
    return g, 30, (5, 96, 193)

def grandma():
    """Grandma in a long coat holding a small kid's hand. Kid in a raincoat and rain boots."""
    t, k = 't4', 't1'; g = []
    g += [leg(22, -48, 20, -6, 9, 7, '#2A3934'), leg(29, -48, 32, -6, 9, 7, '#2A3934')]
    g += [shoe(12, 16, 7, '#16211D'), shoe(25, 16, 7, '#16211D')]
    g += [P(torso(10, 41, -141, -44, 4, 12), '@grey', lit=LIT5)]
    g += [S('M18 -138 Q28 -132 37 -139', '#6FC398', 8), S('M35 -134 L38 -112', '#55B286', 6.5)]
    g += [S('M33 -128 Q39 -111 45.5 -100', '@grey', 10.5)]
    g += [neck(27, -148, -137, 7.5, t), head(28, -153, 10.5, 11.5, t)]
    g += [P('M16.5 -151 C15.5 -163 23 -166 30 -165 C37 -164 40.5 -160 40.5 -156 C34 -158 28 -156 25.5 -149 L25 -139 C20 -139 16.5 -144 16.5 -151 Z', '@paper')]
    g += [leg(58, -42, 57, -14, 7, 6.5, TONE[k]), leg(64, -42, 66, -14, 7, 6.5, TONE[k])]
    g += [P('M53 -18 H61 V-3 L64 -3 Q65 0 63 0 H53 Z', '#E3B667'), P('M62 -18 H70 V-3 L73 -3 Q74 0 72 0 H62 Z', '@amberl')]
    g += [P(torso(50, 72, -84, -34, 3.5, 9), '@greenl', lit=LIT5)]
    g += [C(60, -94, 11.5, '@greenl'), E(64.5, -92, 7, 8.4, '@' + k)]
    g += [hand(46.5, -98.5, t, 4.6)]
    g += [S('M57 -78 Q52 -87 50 -94', '@greenl', 6.5), C(49.6, -96, 3.4, TONE[k])]
    return g, 40, (0, 77, 167)

def shoulders():
    """Dad with a kid on his shoulders. The kid waves."""
    t, k = 't4', 't2'; g = []
    g += [leg(24, -86, 22, -6, 15, 10.5, '@ink2'), leg(35, -86, 39, -6, 15, 10.5, '@ink2')]
    g += [shoe(13, 19, 8, '#F2F4F1', '#A7ADA8'), shoe(32, 19, 8, '#F2F4F1', '#A7ADA8')]
    g += [P(torso(13, 47, -156, -80, 0, 13), '@paper', lit=LIT5)]
    g += [S('M24 -176 L18 -166 L19 -144', TONE[k], 7.5), E(19.5, -141, 5, 3.6, '#16211D')]
    g += [R(21, -216, 21, 42, '@light', 9), R(21, -200, 21, 5, '#6FCB9F'), R(21, -189, 21, 5, '#6FCB9F')]
    g += [head(33, -229, 9.5, 10, k), C(25, -236, 5, '#16211D'), C(33, -240, 4.6, '#16211D'),
          P('M24.5 -231 C25 -239 31 -241 36 -240 C40 -239 42 -236 42 -233 C37 -235 32 -234 29 -230 Z', '#16211D')]
    g += [S('M37 -207 Q45 -213 48 -226', TONE[k], 6.5), C(48.5, -228, 3.8, TONE[k]), S('M35 -208 L40 -211', '@light', 8.5)]
    g += [neck(30, -166, -154, 8, t), head(32, -172, 10.5, 12, t)]
    g += [C(25, -178, 5, '#16211D'), C(30.5, -182, 5.2, '#16211D'), C(36.5, -181.5, 4.8, '#16211D'), C(41, -177.5, 3.8, '#16211D'), C(22.5, -172, 4.2, '#16211D')]
    g += [S('M24.5 -207 Q18.5 -197 22 -187', '@light', 7), C(23, -184.5, 3.8, TONE[k])]
    g += [S('M37 -178 L46 -170 L45.5 -146', TONE[k], 8), S('M35 -180 L42 -173', '#0E6A4D', 9.5), E(47, -142.5, 5.4, 3.8, '#16211D')]
    g += [S('M37 -148 L40 -125 L45.5 -149', TONE[t], 9), S('M36.5 -150 L38 -137', '@paper', 11), hand(45.5, -151, t, 4.6)]
    return g, 30, (6.5, 47, 246)

def box():
    """Overalls, cap turned back, carrying a moving box."""
    t = 't2'; g = []
    g += [leg(25, -88, 22, -6, 15, 11, '@ink'), leg(35, -88, 40, -6, 15, 11, '@ink')]
    g += [shoe(12, 20, 10, '#4A2E0C', '#2A1A06'), shoe(33, 20, 10, '#4A2E0C', '#2A1A06')]
    g += [P(torso(12, 48, -158, -84, 0, 14), '@paper', lit=LIT5)]
    g += [P('M16 -130 L44 -130 L46 -84 L14 -84 Z', '@ink'), S('M19 -131 L22 -156 M41 -131 L39 -156', '#16211D', 3.5)]
    g += [P('M34 -138 L66 -138 L74 -143 L42 -143 Z', '#EBD09B'), P('M66 -138 L74 -143 L74 -110 L66 -105 Z', '#B98B45'),
          P('M34 -138 H66 V-105 H34 Z', '#D3A85E'), R(47, -138, 6, 33, '#E2BE7C')]
    g += [S('M37 -150 L38.5 -113 Q38.5 -103 48 -103 L57 -103', '#B9BFB8', 11), S('M37 -150 L38.5 -113 Q38.5 -103 48 -103 L57 -103', '#E4E8E2', 8.6),
          hand(62, -104.5, t, 4.6)]
    g += [neck(31, -168, -156, 8, t), head(33, -172, 10.5, 12, t)]
    g += [P('M22 -174 C21 -185 28 -188 34 -188 C41 -188 44 -182 44 -175 Z', '@ink2'),
          P('M23 -177 L11 -174 C10 -172 12 -171 14 -171 L23 -172 Z', '#16211D')]
    return g, 31, (5.5, 70, 190)

def dog():
    """Puffer jacket, beanie, a dog on a lead."""
    t = 't1'; g = []
    g += [leg(25, -88, 22, -6, 14, 10, '@ink'), leg(35, -88, 40, -6, 14, 10, '@ink')]
    g += [shoe(13, 19, 8, '#F2F4F1', '#A7ADA8'), shoe(33, 19, 8, '#F2F4F1', '#A7ADA8')]
    g += [P(torso(10, 50, -158, -84, 1, 15), '@ink2', lit=LIT5)]
    for y in (-131, -110):
        g += [S(f'M11 {y} Q30 {y+3} 50 {y}', '#111A16', 2.6)]
    g += [S('M51 -103 Q66 -60 100 -52', '#16211D', 3)]                      # lead, out of the fist to the collar
    g += [S('M34 -146 Q40 -122 49 -108', '@ink2', 12), hand(50.5, -104.5, t, 5)]
    g += [neck(30, -168, -156, 8, t), head(32, -172, 10.5, 12, t)]
    g += [P('M20 -170 C19 -164 21 -160 25 -160 L26 -168 Z', '#16211D')]
    g += [P('M21 -175 C20 -187 27 -192 33 -192 C40 -192 44 -186 44 -176 Z', '@paper'),
          R(19.5, -178, 26, 7, '#C5CAC5', 3.5), C(31, -194, 5, '#E9ECE7')]
    g += [R(71, -32, 7, 32, '#5E3A0E', 3.5), R(96, -32, 7, 32, '#5E3A0E', 3.5)]
    g += ['<g class="aq-tail">' + S('M68 -44 Q60 -50 58 -62', '#8A5512', 6) + '</g>']
    g += [P('M65 -38 C65 -48 73 -53 86 -53 L99 -53 C105 -53 108 -49 108 -42 L108 -33 C108 -27 104 -25 98 -25 L72 -25 C67 -25 65 -29 65 -33 Z', '@amber')]
    g += [R(66, -32, 7, 32, '@amber', 3.5, lit=(-1.8, 0)), R(101, -32, 7, 32, '@amber', 3.5, lit=(-1.8, 0))]
    g += [P('M98 -50 L106 -64 L116 -58 L108 -44 Z', '#8F5A17')]
    g += [P('M103 -66 C103 -74 110 -77 116 -75 C120 -74 122 -70 122 -67 L130 -64 C132 -63 132 -58 129 -57 L114 -55 C107 -55 103 -59 103 -66 Z', '@amber')]
    g += [C(130.5, -61.5, 2.4, '#16211D'), P('M106 -70 C104 -66 104 -60 108 -58 C110 -62 111 -67 110 -71 Z', '#5E3A0E')]
    g += [S('M99 -53 Q105 -49 110 -55', '#6FCB9F', 4)]
    return g, 32, (2.5, 131.5, 200)

def wheelchair():
    """In a wheelchair, hands on the push rims, a green tee and a denim jacket."""
    t = 't3'; g = []
    W_ = '#16211D'
    wx, wy, wr = 36, -33, 31
    g += [C(wx, wy, wr, 'none', f' stroke="{W_}" stroke-width="5.5"'), C(wx, wy, wr - 6, 'none', ' stroke="#A7ADA8" stroke-width="2.6"'),
          C(wx, wy, 4, '#C5CAC5')]
    g += [S('M28 -64 L72 -64 M26 -64 L22 -122 L13 -124 M64 -64 L80 -22', '#3A4A44', 4.5)]   # seat rail, back post + push handle, leg rest
    g += [S('M76 -16 L94 -16', '#3A4A44', 4.5), C(88, -8, 8, W_), C(88, -8, 3, '#C5CAC5'), S('M86 -16 L88 -8', '#3A4A44', 3.5)]   # footplate, caster
    # body: back against the chair, thighs level, shins down to the footplate
    g += [P('M30 -70 L66 -74 Q74 -74 74 -66 L74 -62 L30 -60 Z', '@cobaltl')]
    g += [P('M64 -70 L76 -68 L84 -22 L74 -22 Z', '@cobaltl', lit=(-2.6, 0))]
    g += ['<g transform="translate(0 -17)">' + shoe(72, 21, 8.5, '#F2F4F1', '#A7ADA8') + '</g>']
    g += [P(torso(22, 54, -128, -64, 0, 12), '@green', lit=LIT5)]
    # arm down to the rim: hand closes on the top front of the push rim
    ang = math.radians(-58)
    hx, hy = wx + (wr - 4) * math.cos(ang), wy + (wr - 4) * math.sin(ang)
    g += [S(f'M40 -120 Q44 -96 {f(hx - 1)} {f(hy - 3)}', '@green', 10.5), hand(hx, hy, t, 4.8)]
    g += [neck(39, -140, -126, 7.5, t), head(41, -146, 10.5, 12, t)]
    g += [P('M30 -150 C29 -160 36 -163 42 -162 C49 -161 52 -157 52 -151 C47 -153 40 -153 36 -149 C33 -147 31 -146 30 -150 Z', '#16211D')]
    return g, 42, (2.5, 99.5, 163)

def coffee():
    """Shorter, curly puff, cropped jacket, skirt, coffee."""
    t = 't3'; g = []
    g += [leg(22, -64, 21, -6, 9, 7, '#16211D'), leg(29, -64, 32, -6, 9, 7, '#16211D')]
    g += [shoe(13, 15, 6.5, '#2A3934'), shoe(26, 15, 6.5, '#2A3934')]
    g += [P('M15 -90 L37 -90 L43 -58 Q43 -55 40 -55 L12 -55 Q9 -55 9.5 -58 Z', '@ink2')]
    g += [P(torso(12, 40, -122, -82, 0, 11), '@amberl', lit=LIT5)]
    g += [P('M20 -122 L27 -112 L34 -122 Z', '#E9ECE7')]
    g += [S('M29 -116 L32 -97 L40.5 -107', '@amberl', 9.5)]
    g += [P('M39 -123 L51 -123 L49 -102 L41 -102 Z', '@paper'), R(39.6, -117, 11.2, 6, '#0E6B4E', 1), R(38, -127, 14, 4.5, '#2A3934', 2)]
    g += [hand(43, -108.5, t, 4.4)]
    g += [neck(28, -131, -120, 6.5, t)]
    g += [C(19, -141, 9.5, '#16211D'), C(22.5, -149, 8.5, '#16211D'), C(15.5, -133, 6.5, '#16211D'), C(29, -151, 6.5, '#16211D')]
    g += [head(29, -137, 9.5, 11, t), P('M21 -142 C21 -149 28 -152 34 -150 C37 -149 38.5 -146 38.5 -144 C33 -146 27 -144 24 -139 Z', '#16211D')]
    return g, 27, (5, 48.5, 159)

def bike():
    """Walking a bike, helmet on."""
    t = 't3'; g = []
    g += [leg(56, -88, 52, -6, 14, 10, '@grey'), leg(67, -88, 72, -6, 14, 10, '@grey')]
    g += [shoe(43, 18, 7.5, '#16211D'), shoe(64, 18, 7.5, '#16211D')]
    g += [P(torso(45, 78, -154, -82, 1, 12), '@ink', lit=LIT5)]
    g += [neck(62, -164, -150, 7.5, t), head(64, -170, 10.5, 12, t)]
    g += [P('M52 -170 C52 -183 60 -187 67 -186 C74 -185 77 -179 76 -171 Z', '@greenl'), R(51, -172, 27, 3.8, '#0E6B4E', 1.9)]
    W_ = '#16211D'
    for cx in (30, 120):
        g += [C(cx, -30, 27.5, 'none', f' stroke="{W_}" stroke-width="5.5"'), C(cx, -30, 3.6, '#C5CAC5')]
    g += [S('M30 -30 L66 -28 L56 -78 Z', '#C99A4E', 4.2), S('M56 -78 L106 -80 L66 -28', '#E3B667', 4.6), S('M106 -80 L110 -64 L120 -30', '#C99A4E', 4.2)]
    g += [S('M106 -80 L104.5 -95 Q104 -97.5 101 -97.5 L91 -97.5', '#16211D', 3.6)]
    g += [S('M56 -78 L55.6 -84', '#16211D', 3)]
    g += [P('M47 -84 Q47 -88 52 -88 L64 -87 Q67 -86 65 -83 L50 -82 Q47 -82 47 -84 Z', '#16211D')]
    g += [C(66, -28, 6.5, 'none', ' stroke="#16211D" stroke-width="2.6"')]
    g += [S('M71 -136 Q80 -112 94 -98.5', '@ink', 10.5), hand(95.5, -97.5, t, 4.8)]
    return g, 64, (1, 148, 188)

def greens():
    """Tall woman, long green coat, tote bag with groceries."""
    t = 't1'; g = []
    g += [leg(23, -54, 21, -6, 9, 7, '#1E2C27'), leg(31, -54, 35, -6, 9, 7, '#1E2C27')]
    g += [R(16.5, -24, 9, 18, '#16211D', 2), R(30.5, -24, 9, 18, '#16211D', 2)]
    g += [shoe(13, 17, 8, '#16211D'), shoe(29, 17, 8, '#16211D')]
    g += [P(torso(13, 43, -162, -48, 5.5, 12), '@green', lit=LIT5)]
    g += [R(12, -116, 33, 5, '#0A5440', 2.5)]
    g += [S('M22 -112 L27 -158 L41 -112', '#C5CAC5', 3)]
    g += [P('M19.5 -113 L13.5 -139 Q13 -143.5 17 -142 L25.5 -113 Z', '#D3A14F'),
          P('M25 -113 C19.5 -119 19.5 -129 23 -135 C28 -130 29 -121 25 -113 Z', '#5BB388'),
          P('M27 -113 C25 -122 27 -131 32 -135 C34.5 -127 32.5 -119 27 -113 Z', '#8ED6B1')]
    g += [P('M19 -114 L44 -114 L46 -82 Q46 -78 42 -78 L21 -78 Q17 -78 17 -82 Z', '@paper')]
    g += [S('M33 -152 Q32.5 -133 38 -121', '@green', 10.5), hand(39.2, -118.5, t, 4.6)]
    g += [neck(28, -172, -160, 7.5, t), head(30, -178, 10.5, 12, t)]
    g += [C(21, -192, 6.5, '#16211D'),
          P('M19.5 -179 C18 -190 26 -193 32 -192 C38 -191 41 -187 41 -183 C35 -185 28 -183 24 -176 C22 -172 20 -173 19.5 -179 Z', '#16211D')]
    return g, 28, (1, 49, 200)

def hoodie():
    """Teen with headphones, hoodie and a backpack."""
    t = 't2'; g = []
    g += [leg(24, -86, 21, -6, 14, 10, '@light'), leg(34, -86, 39, -6, 14, 10, '@light')]
    g += [shoe(13, 19, 8, '#F2F4F1', '#A7ADA8'), shoe(32, 19, 8, '#F2F4F1', '#A7ADA8')]
    g += [E(22, -146, 10, 7, '#0A5440')]
    g += [P(torso(13, 47, -149, -78, 1.5, 12), '@green', lit=LIT5)]
    g += [R(13, -84, 35, 6, '#0A5440', 3)]
    g += [P('M15 -137 C6 -137 2 -130 2 -121 L2 -96 C2 -90 6 -87 12 -87 L17 -87 Z', '@light'), R(2, -110, 13, 11, '#8F9792', 2.5)]
    g += [S('M21 -142 C25 -128 25 -112 23 -96', '#16211D', 3.5)]
    g += [S('M34 -138 Q37 -114 41 -96', '@green', 11), hand(42, -91, t, 4.8)]
    g += [neck(30, -158, -146, 7.5, t), head(32, -165, 10.5, 12, t)]
    g += [P('M21 -166 C20 -177 27 -180 34 -179 C40 -178 43 -174 43 -169 C37 -171 30 -170 27 -164 C25 -161 23 -161 21 -163 Z', '#16211D')]
    g += [S('M25 -165 C25 -180 41 -182 41 -170', '#E3B667', 3.8), E(25.5, -164, 4.6, 6.2, '#E3B667')]
    return g, 32, (0, 50, 182)

def stroller():
    """Pushing a stroller, the baby asleep under a green hood."""
    t = 't2'; g = []
    g += [leg(25, -86, 22, -6, 14, 10, '@ink2'), leg(35, -86, 40, -6, 14, 10, '@ink2')]
    g += [shoe(13, 19, 8, '#8A5512'), shoe(33, 19, 8, '#8A5512')]
    g += [P(torso(12, 47, -156, -80, 1, 13), '@light', lit=LIT5)]
    # stroller: frame from the handle down to the wheels, a bassinet, a hood
    g += [S('M68 -112 L78 -70 L84 -10 M78 -70 L124 -70 L122 -10', '#2A3934', 4)]
    g += [P('M74 -86 L130 -86 Q130 -52 104 -50 L94 -50 Q76 -52 74 -86 Z', '@greenl')]
    g += [P('M100 -86 L130 -86 Q132 -114 106 -122 Q98 -104 100 -86 Z', '@green', lit=(-2.4, .6))]
    g += [P('M74 -86 L98 -86 L98 -80 L74 -80 Z', '#E9ECE7')]                  # the blanket
    g += [C(101, -91, 6.2, TONE['t1']), P('M95.5 -94 C96 -99 101 -100 105 -98 L104 -94 Z', '#16211D')]   # the baby, asleep under the hood
    g += [C(84, -9, 9, '#16211D'), C(84, -9, 3, '#C5CAC5'), C(122, -9, 9, '#16211D'), C(122, -9, 3, '#C5CAC5')]
    g += [S('M62 -116 L72 -114', '#16211D', 5)]                              # the handle grip
    g += [S('M36 -146 Q44 -124 64 -116', '@light', 11), hand(66, -115, t, 4.8)]
    g += [neck(30, -166, -154, 8, t), head(32, -172, 10.5, 12, t)]
    g += [P('M21 -174 C20 -186 28 -189 34 -188 C41 -187 44 -182 44 -176 C38 -179 31 -178 27 -171 Z', '#16211D'),
          C(20, -176, 6.5, '#16211D')]
    return g, 30, (5, 130, 190)

def cane():
    """Older man, flat cap, cardigan, walking cane. A little stooped."""
    t = 't3'; g = []
    g += [leg(24, -76, 22, -6, 14, 10, '@ink'), leg(33, -76, 36, -6, 14, 10, '@ink')]
    g += [shoe(14, 18, 7.5, '#4A2E0C'), shoe(29, 18, 7.5, '#4A2E0C')]
    g += [P('M12 -114 C12 -128 21 -136 32 -135 C43 -134 49 -126 48 -114 L47 -74 Q47 -69 42 -69 L17 -69 Q12 -69 12 -74 Z', '@grey')]
    g += [S('M55.5 -87 L58.5 -1', '#6B4210', 4), S('M47.5 -83.5 Q47.5 -91 51.5 -91 Q55.5 -91 55.5 -87', '#6B4210', 4)]
    g += [S('M37 -125 Q43 -106 51 -93', '@grey', 10.5), hand(52, -90, t, 4.8)]
    g += [P('M33 -135 L40 -140 L44 -131 L37 -128 Z', NECK[t])]
    g += [head(43, -147, 10.5, 12, t)]
    g += [E(34.5, -145, 3.6, 5, '#E9ECE7')]
    g += [P('M32 -150 C32 -160 40 -162 47 -160 C51 -159 53 -156 53 -153 L58 -151.5 C58.5 -149.5 56.5 -149 55 -149 L33 -148 Z', '@ink2')]
    return g, 31, (7.5, 52.5, 163)

def phone():
    """Reading on a phone held in both hands, a cobalt-light overshirt."""
    t = 't1'; g = []
    g += [leg(25, -86, 23, -6, 13.5, 10, '@grey'), leg(35, -86, 37, -6, 13.5, 10, '@grey')]
    g += [shoe(15, 18, 7.5, '#16211D', '#E9ECE7'), shoe(29, 18, 7.5, '#16211D', '#E9ECE7')]
    g += [P(torso(12, 47, -154, -80, 0, 13), '@amberl', lit=LIT5)]
    g += [P('M12 -142 C12 -152 18 -154 24 -154 L26 -80 L16 -80 Q12 -80 12 -84 Z', '@ink2')]       # open overshirt
    g += [R(42, -134, 8, 14, '#16211D', 2), R(43.4, -132.6, 5.2, 11, '#C9D1EE', 1)]
    g += [S('M33 -146 L37 -122 L44 -125', '@ink2', 10), hand(45, -125, t, 4.6)]
    g += [neck(31, -164, -152, 7.5, t), head(34, -168, 10.5, 12, t)]
    g += [P('M23 -170 C22 -181 29 -184 36 -183 C42 -182 45 -178 45 -173 C39 -175 33 -173 29 -168 L27 -150 C22 -152 21 -160 23 -170 Z', '#5C3A10')]
    return g, 31, (10, 40, 182)

def skate():
    """Teen with a skateboard held at the side, cap on backwards."""
    t = 't4'; g = []
    g += [leg(24, -80, 22, -6, 13, 10, '@ink'), leg(34, -80, 38, -6, 13, 10, '@ink')]
    g += [shoe(13, 18, 8, '#16211D', '#E9ECE7'), shoe(31, 18, 8, '#16211D', '#E9ECE7')]
    g += [P(torso(13, 45, -148, -76, 1, 12), '@cobaltl', lit=LIT5)]
    # the board, deck facing us, held upright against the near leg
    g += [R(44, -116, 10, 92, '@amber', 5, lit=(-2, 0)), R(42.6, -104, 2.8, 8, '#16211D', 1.4), R(42.6, -44, 2.8, 8, '#16211D', 1.4)]
    g += [S('M33 -140 Q36 -120 45 -112', '@cobaltl', 10.5), hand(47, -110, t, 4.8)]
    g += [neck(29, -158, -146, 7.5, t), head(31, -164, 10.5, 12, t)]
    g += [P('M20 -167 C20 -179 27 -181 33 -181 C39 -181 42 -176 42 -168 Z', '@ink2'), P('M21 -170 L9 -167 C8 -165 10 -164 12 -164 L21 -165 Z', '#16211D')]
    return g, 29, (6, 50, 181)

def scrubs():
    """Off a shift: scrubs, a lunch bag in hand."""
    t = 't2'; g = []
    g += [leg(25, -86, 23, -6, 14, 11, '@greenl'), leg(35, -86, 38, -6, 14, 11, '@greenl')]
    g += [shoe(14, 18, 7.5, '#F2F4F1', '#A7ADA8'), shoe(30, 18, 7.5, '#F2F4F1', '#A7ADA8')]
    g += [P(torso(13, 47, -154, -82, 0, 12), '@greenl', lit=LIT5)]
    g += [P('M24 -154 L30 -144 L36 -154 Z', '#4CA479')]
    g += [R(30, -96, 18, 16, '@ink2', 3), S('M33 -96 Q39 -106 45 -96', '#16211D', 3)]     # lunch bag, handle in the fist
    g += [S('M33 -146 Q36 -122 39 -104', '@greenl', 10.5), hand(39.5, -101, t, 4.8)]
    g += [neck(30, -164, -152, 7.5, t), head(32, -170, 10.5, 12, t)]
    g += [P('M21 -171 C20 -182 27 -185 34 -184 C40 -183 43 -179 43 -174 C37 -176 31 -175 27 -170 C25 -167 23 -167 21 -169 Z', '#16211D'),
          C(19.5, -168, 5.5, '#16211D')]
    return g, 31, (8, 41, 187)

YOU_OUTLINE = ('M30 -156 C41 -156 48 -150 48 -139 L48 -90 C48 -85.5 46 -83 43.5 -83 L42 -4 C42 -1.5 40 0 37.5 0 L22.5 0 '
               'C20 0 18 -1.5 18 -4 L16.5 -83 C14 -83 12 -85.5 12 -90 L12 -139 C12 -150 19 -156 30 -156 Z')

def you_filled():
    t = 't2'; g = []
    g += [leg(25, -88, 23, -6, 13.5, 10, '@ink2'), leg(35, -88, 37, -6, 13.5, 10, '@ink2')]
    g += [shoe(15, 18, 7.5, '#F2F4F1', '#7C8CC5'), shoe(29, 18, 7.5, '#F2F4F1', '#7C8CC5')]
    g += [P(torso(12, 48, -156, -82, 0, 14), '@cobalt', lit=LIT5), R(12, -88, 36, 6, '#1C3281', 3)]
    # phone held up in front, screen lit green; the hand wraps its lower edge
    g += [R(42, -142, 10, 17, '#16211D', 2.4), R(43.6, -140.4, 6.8, 13, '#6FCB9F', 1.2)]
    g += [S('M35 -146 L37.5 -121 L44 -127', '@cobalt', 10.5), hand(46.5, -127.5, t, 4.6)]
    g += [neck(30, -165, -154, 7.5, t), head(31, -170, 10.5, 12, t)]
    g += [P('M20 -170 C19 -181 26 -184 33 -183 C39 -182 42 -178 42 -173 C36 -175 30 -174 26 -168 C24 -165 22 -165 20 -167 Z', '#16211D')]
    return g

# back of the line <- front. Slot 0 stands at the gate.
LINE = [('plant', plant), ('grandma', grandma), ('coffee', coffee), ('box', box), ('wheelchair', wheelchair),
        ('bike', bike), ('cane', cane), ('shoulders', shoulders), ('dog', dog), ('greens', greens),
        ('stroller', stroller), ('hoodie', hoodie), ('phone', phone), ('skate', skate), ('scrubs', scrubs)]
# The neighbour just in front of your spot stands under your tag, so the tallest (the kid on
# shoulders, the coat with the bun) never take a slot that ends a layout; see the check below.
GAP = [0, 8, 7, 8, 8.5, 8, 7.5, 8.5, 8, 7, 8.5, 8, 7.5, 7, 8]          # space behind each neighbour, in scene units
YOU_BOX = (11, 38)                                                          # the you figure, x0 and width

def shadow(cx, x0, x1):
    """flat shadows on the walk, thrown back and to the right (the sun is low on the left)"""
    w = (x1 - x0)
    return ('<ellipse cx="%s" cy="%s" rx="%s" ry="1.5" fill="%s" opacity=".09"/>' % (f(cx + 3.5), f(FEET - .7), f(w / 2 + 3), SHADE) +
            '<ellipse cx="%s" cy="%s" rx="%s" ry=".9" fill="%s" opacity=".16"/>' % (f(cx + .6), f(FEET - .2), f(min(w, 9) / 2 + 1), SHADE))

def place(parts, cx):
    return '<g transform="translate(%s %s) scale(%s)">%s</g>' % (f(cx), f(FEET), ('%.4f' % FS).rstrip('0'), ''.join(parts))

def people(lead_x):
    """lay the line out from the gate backwards; returns markup and every slot's x (the next free spot too)"""
    xs, html = [], []
    right_edge = None
    for i, (name, fn) in enumerate(LINE):
        g, bcx, (bx0, bw, _) = fn()
        L, Rr = (bx0 - bcx) * FS, (bx0 + bw - bcx) * FS
        if i == 0:
            x = lead_x
        else:
            x = prev_left - GAP[i] - Rr
        xs.append(x)
        prev_left = x + L
        sh = shadow(x, x + L, x + Rr)
        html.append('<g class="aq-p" data-n="%s" style="--i:%d"><g class="aq-step">%s%s</g></g>' % (name, i, sh, place(g, x - bcx * FS)))
    return html, xs, prev_left

# ================================================================ ASSEMBLE
LEAD_X = -2          # the front of the line, just short of the gate
HOME_X0 = -12        # the home's front-left corner

def scene():
    add('<g class="aq-world">')
    ridges()
    # ---- back row of the street (left to right, so each side wall tucks behind its neighbour)
    bungalow2(-820)
    cypress(-680, G, 52, 10)
    tw = townhomes(-640)
    palm(-384, G, 140, 4, .95)
    dp = duplex(-320)
    cast(dp['x1'], dp['depth'], 16)
    jacaranda(-150, G)
    # the cottage sits behind the home
    adu(HOME_X0 + 118)
    home = bungalow_home(HOME_X0)
    cast(home['x1'], home['depth'], 16)
    palm(150, G, 112, -3, .8)
    ap = apartment(214)
    tree(540, G, 52, 21)
    townhomes(574, walls=['#C2AC80', '#8DA596', '#B9A983', '#7584AA'], sides=['#A28E64', '#6E8677', '#99895F', '#5C6A93'],
              bands=['#B39F74', '#809888', '#AE9E78', '#6D7CA3'])
    palm(856, G, 150, 5, 1)
    bungalow2(880, wall='#7584AA', side='#5C6A93', lap='#6D7CA3', lap_s='#55638B')
    # ---- front yards: one band between the walk and the houses, then plantings and the fence
    add(rect(XL, G, XR - XL, WB - G, LAWN))
    add(rect(XL, G, XR - XL, 1, '#A9BBA5'))
    # gravel (drought) yards in front of the duplex and the terrace
    for a_, b_ in ((-640, -376), (-320, -164)):
        add(rect(a_, G + 1, b_ - a_, WB - G - 1, GRAVEL))
    for x in (-610, -548, -480, -420, -296, -250, -196):
        agave(x, WB - 3, .9)
    for x in (-112, -96, -74):
        shrub(x, WB - 4, 4.4)
    # the home's front path, from the gate back to the porch steps
    dx0, dw = home['door']
    top_l, top_r = dx0 - 1, dx0 + dw + 1
    d = (WB - G) / -DY
    bl_, br_ = top_l - DX * d, top_r - DX * d
    add(poly([(bl_, WB), (br_, WB), (top_r, G), (top_l, G)], PATH))
    add(poly([(br_, WB), (br_ + 1.2, WB), (top_r + 1.2, G), (top_r, G)], PATH_SIDE))
    # steps up to the porch, at the head of the path
    add(rect(top_l - 2, G - 1.6, top_r - top_l + 4, 1.6, '#C9CEC8'))
    add(rect(top_l - 2, G, top_r - top_l + 4, 1, '#B4BAB3'))
    # planting either side of the path
    shrub(HOME_X0 + 8, WB - 4, 5)
    shrub(HOME_X0 + 100, WB - 6, 6)
    shrub(HOME_X0 + 118, WB - 4, 4.6)
    agave(HOME_X0 + 84, WB - 2, .8)
    # white picket along the home's lot, open at the path, the gate swung in
    gx0, gx1 = bl_ - 1, br_ + 1
    picket(HOME_X0 - 6, HOME_X0 + 146, WB, 8.4, gate=(gx0, gx1))
    # gate posts either side of the opening; the gate stands open
    for gx in (gx0 - 1.6, gx1):
        add(rect(gx, WB - 10.4, 1.8, 10.4, TRIM))
        add(rect(gx - .4, WB - 11.2, 2.6, 1.2, '#C9CFC8'))
    # lawn strip and a lamp in front of the apartments, a bench on the green
    lamp(204, WB, 46)
    lamp(-176, WB, 46)
    # ---- the sidewalk, the kerb, the section edge
    add(rect(XL, WB, XR - XL, WF - WB, WALK))
    add(rect(XL, WB, XR - XL, 1.1, WALK_EDGE))
    jd = (WF - WB) / -DY
    for x in range(XL, XR, 30):
        add(line(x, WF, x + DX * jd, WB, WALK_J, .9))
    add(rect(XL, WF, XR - XL, 1.6, KERB_LIP))
    add(rect(XL, WF + 1.6, XR - XL, -WF - 1.6, KERB))
    # the open door spills a little light down the path
    add('</g>')
    return home

def build():
    out.clear()
    home = scene()
    world = ''.join(out)
    plist, xs, back_left = people(LEAD_X)
    return world, plist, xs, back_left, home

world, plist, XS, BACK_LEFT, HOME = build()

# the free spots: you stand GAP behind the last visible neighbour. you's body centre is at 30 (figure units).
def you_x(n):
    """centre x of your spot when n neighbours are showing"""
    g, bcx, (bx0, bw, _) = LINE[n - 1][1]()
    left = XS[n - 1] + (bx0 - bcx) * FS
    yr = (YOU_BOX[0] + YOU_BOX[1] - 30) * FS
    return left - 8 - yr

you_parts = you_filled()
ghost = ('<g class="aq-ghost"><circle cx="31" cy="-170" r="11.5"/><path d="%s"/></g>' % YOU_OUTLINE)
you_svg = ('<g class="aq-you"><g class="aq-you-in">'
           '<g class="aq-spot"><ellipse cx="0" cy="%s" rx="7.6" ry="1.9" class="aq-spot-fill"/><ellipse cx="0" cy="%s" rx="7.6" ry="1.9" class="aq-spot-ring"/></g>'
           '<g transform="translate(%s %s) scale(%s)">%s'
           '<g class="aq-me">%s</g></g>'
           '<g class="aq-me-sh">%s</g>'
           '</g></g>') % (f(FEET + .3), f(FEET + .3), f(-30 * FS), f(FEET), ('%.4f' % FS).rstrip('0'), ghost, ''.join(you_parts), shadow(0, -5, 5))

# ---------------------------------------------------------------- layouts
# (name, media query, zoom, shift x, neighbours showing). The box shows the scene centred on the
# section; zoom and shift pick the framing; your spot follows the last neighbour.
# (name, min width, max width, zoom, shift x). The box shows the scene centred on the section;
# zoom and shift pick the framing. The number of neighbours showing is worked out from the
# narrowest width of each range, so your spot and its tag always clear the content edge.
LAYOUTS = [
    ('wide',   1392, None, 1.0,   0),
    ('desk',   1200, 1391.98, 1.0, 0),
    ('lap',    900, 1199.98, 1.12, 0),
    ('tab',    700, 899.98, 1.16, -10),
    ('tabs',   561, 699.98, 1.16, -14),
    ('phonel', 480, 560.98, 1.16, -12),
    ('phone',  421, 479.98, 1.16, -12),
    ('phones', 380, 420.98, 1.25, -8),
    ('tiny',   320, 379.98, 1.25, -10),
]

def art_u(w): return min(max(280, .3 * w), 460) / H
def content_half(w): return min(1280, w - 2 * min(max(20, .04 * w), 56)) / 2

def fits(lo, hi, z, sx):
    """how many neighbours can show across a width range so your tag (centred on your spot) stays inside the content"""
    bound = -1e9
    w = lo
    while w <= (hi or 2560):
        tag = 106 if w <= 560 else 100
        bound = max(bound, -(content_half(w) - tag / 2 - 4) / (art_u(w) * z) - sx)
        w += 4
    n = len(LINE)
    while n > 1 and you_x(n) < bound:
        n -= 1
    return n

def layout_css():
    s = ['/* @gen:layout (written by gen/queue.py; edit LAYOUTS there) */']
    for name, lo, hi, z, sx in LAYOUTS:
        n = fits(lo, hi, z, sx)
        mq = '(min-width: %spx)' % lo if hi is None else '(min-width: %spx) and (max-width: %spx)' % (lo, hi)
        if name == 'tiny': mq = '(max-width: %spx)' % hi
        hide = '.art-queue .aq-p:nth-child(n+%d) { display: none; }' % (n + 1) if n < len(LINE) else ''
        s.append('@media %s {  /* %s: %d neighbours */\n  .art-queue { --z: %s; --sx: %s; --you-x: %s; }%s\n}' % (
            mq, name, n, f(z), f(sx), f(you_x(n)), ('\n  ' + hide) if hide else ''))
    s.append('/* @gen:end */')
    return '\n'.join(s)

label = ('Neighbours stand in line on the sidewalk of a co-op street in the Inland Empire, past a duplex, '
         'townhomes and an apartment building, toward a green bungalow with its front door open. '
         'At the back of the line, an empty spot waits for you.')
VB = '%d %d %d %d' % (XL, -H, XR - XL, H)
html = ('<!-- Clear Money · waitlist illustration ("Get in line."). Generated by gen/queue.py. Styles: art/queue.css · behaviour: art/queue.js -->\n'
        '<div class="art-queue" role="img" aria-label="%s">\n'
        '  <svg class="aq-svg" viewBox="%s" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">\n'
        '  <g class="aq-scene">\n%s\n  <g class="aq-line">%s</g>\n  %s\n  </g>\n  </svg>\n'
        '  <span class="aq-tag" aria-hidden="true"><span class="aq-tag-a">Your spot</span><span class="aq-tag-b">You&rsquo;re in</span></span>\n'
        '</div>\n') % (label, VB, world, ''.join(plist), you_svg)

def splice(path, start, end, new, include_end=False):
    s = open(path).read()
    a = s.index(start)
    b = s.index(end, a)
    if include_end: b += len(end)
    s = s[:a] + new + s[b:]
    open(path, 'w').write(s)

if __name__ == '__main__':
    A = lambda p: os.path.join(ROOT, p)
    open(A('art/queue.svg.html'), 'w').write(html)
    # section: the contents of <div class="queue wrap">
    splice(A('sections/join.html'), '<!-- Clear Money · waitlist illustration', '  </div>\n</section>', html)
    # demo page
    splice(A('art-queue.html'), '<!-- Clear Money · waitlist illustration', '  </div>\n</section>', html)
    # css: write the generated layout block into art/queue.css, then copy the whole file into join.css
    css = open(A('art/queue.css')).read()
    css = re.sub(r'/\* @gen:layout.*?/\* @gen:end \*/', lambda m: layout_css(), css, flags=re.S)
    open(A('art/queue.css'), 'w').write(css)
    jc = open(A('css/join.css')).read()
    mark = '/* ---------- The waitlist illustration (art/queue.css) ---------- */\n'
    jc = jc[:jc.index(mark) + len(mark)] + css
    open(A('css/join.css'), 'w').write(jc)
    js = open(A('art/queue.js')).read()
    jj = open(A('js/join.js')).read()
    mark = '/* ---------- The waitlist illustration (art/queue.js) ---------- */\n'
    jj = jj[:jj.index(mark) + len(mark)] + js
    open(A('js/join.js'), 'w').write(jj)
    print('wrote', len(html), 'bytes;', 'slots', [round(x, 1) for x in XS])
    for name, lo, hi, z, sx in LAYOUTS:
        n = fits(lo, hi, z, sx)
        if LINE[n - 1][0] in ('shoulders', 'greens', 'dog'): print('  !! a tall neighbour stands under your tag in', name)
        print('  %-7s %4d+  z=%s sx=%s  %2d neighbours, you at %.1f' % (name, lo, z, sx, n, you_x(n)))
