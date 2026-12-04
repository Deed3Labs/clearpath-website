#!/usr/bin/env python3
"""Generate the Rewards page home illustration (#rw-home, "15,000 points. Your home.").

   python3 gen/home.py

Evening on a co-op street, drawn on the cobalt band: a Spanish courtyard building, the
member's Craftsman bungalow (centre), a duplex with a backyard cottage (ADU) behind it,
and a stucco cottage. The sky and the road are the band itself. The same world as the
home page's co-op and street scenes (gen/coop.py, gen/queue.py): the same oblique camera
(depth d is drawn as (+0.5d, -0.28d), so every building shows its right side and its
roof the same way), flat colour planes only. No gradients, filters, blur or glow.

Scale: 16 units to the metre. A person is 28 units tall, a door 34, a storey 44.

The member's home starts dark; on enter js/rw-home.js switches its lights on in order
(porch, door, front rooms, attic, kitchen) and the "Yours" tag appears. The markup is
drawn in that final, lit state, which is what reduced motion and no-JS show.

Writes the markup into site/sections/rw-home.html between the @gen:home markers.
"""
import os, math, itertools

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')

# ---------------------------------------------------------------- stage
W, H = 900, 280            # the viewBox; the member's home is centred on x = 450 (js/css use these too)
XL, XR = -80, 980          # the street is drawn a little wider than the box
G = 236                    # front plane of every building
WB, WF = G + 13, G + 25    # sidewalk: back edge, front edge (top of the kerb)
DX, DY = 0.5, -0.28        # oblique depth vector per unit of depth (same as the co-op)
FS = 28 / 180              # people are drawn at 180 units tall and placed at 28
HOME_C = 450

def f(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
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

# ---------------------------------------------------------------- palette (blue hour on cobalt)
STAR = '#DFE3DE'
RIDGE, RIDGE_SH = '#1D3891', '#1A3284'            # San Bernardino range, a step darker than the band
SNOW, SNOW_SH = '#5A6DBA', '#4A5DAA'
HILL = '#1A2F7C'
YARD = '#182A6E'                                  # the back yards: one ground plane every lot sits on
LAWN, LAWN_LIT = '#1F4A47', '#24524E'
PATH, PATH_SIDE = '#7E86A6', '#5F6888'
WALK, WALK_J, WALK_EDGE = '#5266A8', '#4A5D9E', '#6476B4'
KERB_LIP, KERB = '#7D8DC4', '#2F4AA6'
LANE = '#3654B4'
SHADE = '#0B1433'                                 # used at low opacity as a solid shape, never blurred
TRIM = '#C5CCCB'                                  # painted trim, in evening light
TRIM_SH = '#9AA2A6'
GLASS, GLASS_R = '#1B2752', '#25356B'             # unlit glass holds the evening sky
FRAME_D = '#22242C'                               # dark casements on the stucco
ROOF, ROOF_PLANE, SEAM, RIDGE_CAP = '#1E2438', '#3D4560', '#353C55', '#58607C'
TILE, TILE_SH, TILE_TOP, TILE_LINE = '#9A5A43', '#7A4433', '#86503C', '#7D4635'
LEAF, LEAF_LIT, TRUNK = '#1C403E', '#255250', '#2A2A33'
OLIVE, OLIVE_LIT = '#3D5C55', '#4D6E66'
PALM, PALM_LIT, PALM_SKIRT, PALM_TRUNK, PALM_TRUNK_SH = '#1D4441', '#28554F', '#4A4A4C', '#5A5866', '#46455A'
GREEN, GREEN_L = '#0E6B4E', '#6FCB9F'

LIT = {   # lit windows: (light, interior shade, floor-light band)
    'amber': ('#E3B667', '#BE9044', '#D9AC5E'),
    'honey': ('#EBC98A', '#C8A462', '#E2BF80'),
    'cream': ('#F0DDB0', '#CDB683', '#E8D3A4'),
    'low':   ('#C99A4E', '#A27836', '#BD8F45'),
    'tv':    ('#8796CF', '#6271AE', '#7A89C4'),
}

out = []
add = out.append
_ids = itertools.count(1)
def uid(p='hm'): return '%s%d' % (p, next(_ids))

# ================================================================ BUILDING PARTS
def lit_group(inner, step=None):
    if step is None:
        return '<g class="hm-lit">' + inner + '</g>'
    return '<g class="hm-on" data-step="%s">%s</g>' % (step, inner)

def window(x, y, w, h, frame=TRIM, lit=None, detail=None, mullion=True, sill=True, transom=False, step=None,
           arch=False, sill_col=None):
    """front window, x/y = top-left of the glass; the frame is drawn around it.
       step: the member's home; its light is a separate layer that switches on in order."""
    s = []
    if arch:
        r = w / 2
        shape = lambda x_, y_, w_, h_: 'M%s %sV%sA%s %s 0 0 1 %s %sV%sZ' % (f(x_), f(y_ + h_), f(y_ + w_ / 2), f(w_ / 2), f(w_ / 2), f(x_ + w_), f(y_ + w_ / 2), f(y_ + h_))
        cid = uid('hmw')
        s.append('<path d="%s" fill="%s"/>' % (shape(x - 1.6, y - 1.6, w + 3.2, h + 1.6), frame))
        s.append('<clipPath id="%s"><path d="%s"/></clipPath>' % (cid, shape(x, y, w, h)))
        s.append('<g clip-path="url(#%s)">' % cid)
    else:
        s.append(rect(x - 1.6, y - 1.6, w + 3.2, h + 3.2, frame))
    s.append(rect(x, y, w, h, GLASS))
    s.append(poly([(x + w * .2, y), (x + w * .44, y), (x + w * .14, y + h), (x, y + h), (x, y + h * .6)], GLASS_R))
    if lit:
        c, d, b = LIT[lit]
        g = [rect(x, y, w, h, c), rect(x, y + h * .78, w, h * .22, b)]
        if detail == 'curtains':
            g += [rect(x, y, w * .2, h, d), rect(x + w * .8, y, w * .2, h, d)]
        elif detail == 'lamp':
            lx = x + w * .3
            g += [rect(lx - .4, y, .8, h * .3, d), poly([(lx - 3, y + h * .3 + 3), (lx + 3, y + h * .3 + 3), (lx + 2, y + h * .3), (lx - 2, y + h * .3)], d)]
        elif detail == 'floorlamp':
            lx = x + w * .24
            g += [rect(lx - .5, y + h * .42, 1, h * .58, d), poly([(lx - 3.2, y + h * .42), (lx + 3.2, y + h * .42), (lx + 2, y + h * .26), (lx - 2, y + h * .26)], d)]
        elif detail == 'plant':
            px, py = x + w * .72, y + h
            g += [rect(px - 3, py - 5, 6, 5, d), poly([(px, py - 5), (px - 5, py - 12), (px - 1.2, py - 7)], d),
                  poly([(px, py - 5), (px + .8, py - 15), (px + 1.8, py - 6)], d), poly([(px + .4, py - 5), (px + 6, py - 11), (px + 2.2, py - 5)], d)]
        elif detail == 'blind':
            g += [rect(x, y, w, h * .4, d), rect(x, y + h * .4, w, .9, FRAME_D)]
        elif detail == 'shelf':
            g += [rect(x, y + h * .6, w, 1.2, d)] + [rect(x + 2.5 + i * 3.6, y + h * .6 - 4 - (i % 2) * 1.6, 2.2, 4 + (i % 2) * 1.6, d) for i in range(int(w / 3.6) - 1)]
        elif detail == 'sofa':
            g += [rect(x + w * .14, y + h * .7, w * .72, h * .3, d), rect(x + w * .14, y + h * .62, w * .12, h * .38, d), rect(x + w * .74, y + h * .62, w * .12, h * .38, d)]
        g += [rect(x, y, w, 1.8, d), rect(x, y, 1.4, h, d)]          # the wall's thickness, as a solid reveal
        s.append(lit_group(''.join(g), step))
    if arch:
        s.append('</g>')
    if transom:
        s.append(rect(x, y + h * .28, w, 1.6, frame))
    if mullion:
        s.append(rect(x + w / 2 - .8, y + (w / 2 if arch else 0), 1.6, h - (w / 2 if arch else 0), frame))
    if sill:
        s.append(rect(x - 3, y + h + 1.6, w + 6, 2.2, sill_col or frame))
        s.append(rect(x - 3, y + h + 3.8, w + 6, 1, SHADE, ' opacity=".22"'))
    return ''.join(s)

def side_window(x1, u, v, du, dv, frame=TRIM_SH, lit=None, step=None):
    """window on a right side face whose front edge is at x = x1; u = depth, v = y at the front edge"""
    p = [back((x1, v), u), back((x1, v), u + du), back((x1, v + dv), u + du), back((x1, v + dv), u)]
    q = [back((x1, v + 1.4), u + 1.4), back((x1, v + 1.4), u + du - 1.4), back((x1, v + dv - 1.4), u + du - 1.4), back((x1, v + dv - 1.4), u + 1.4)]
    s = [poly(p, frame), poly(q, GLASS)]
    if lit:
        s.append(lit_group(poly(q, LIT[lit][1]), step))           # side glass reads a step darker
    s.append(poly([back((x1, v + dv), u - 1), back((x1, v + dv), u + du + 1), back((x1, v + dv + 1.8), u + du + 1), back((x1, v + dv + 1.8), u - 1)], frame))
    return ''.join(s)

def door(x, y, w, h, color, frame=TRIM, glass=None, step=None, knob='#C9A35E'):
    """glass: None, 'dark' (unlit pane) or a LIT key"""
    s = [rect(x - 1.8, y - 1.8, w + 3.6, h + 1.8, frame), rect(x, y, w, h, color)]
    # two recessed panels below the glass
    s.append(rect(x + 2.6, y + h * .5, w - 5.2, h * .18, SHADE, ' opacity=".18"'))
    s.append(rect(x + 2.6, y + h * .74, w - 5.2, h * .18, SHADE, ' opacity=".18"'))
    if glass:
        gy, gh = y + 3.4, h * .3
        s.append(rect(x + 2.6, gy, w - 5.2, gh, GLASS))
        if glass != 'dark':
            s.append(lit_group(rect(x + 2.6, gy, w - 5.2, gh, LIT[glass][0]) + rect(x + 2.6, gy + gh * .75, w - 5.2, gh * .25, LIT[glass][2]), step))
        n = 3
        for i in range(1, n):
            s.append(rect(x + 2.6 + (w - 5.2) * i / n - .5, gy, 1, gh, color))
    s.append(rect(x + w - 3.6, y + h * .54, 1.6, 1.6, knob))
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
    add(poly([(x1, ywall), back((x1, ywall), depth), back((x1, ywall + 8), depth), (x1, ywall + 8)], SHADE, ' opacity=".26"'))
    P = (xm, yp - t)
    R = (x1 + ov, ywall + ov * s - t)
    add(poly([P, R, back(R, depth), back(P, depth)], ROOF_PLANE))
    for i in range(1, seams):
        a = i / seams
        q = (P[0] + (R[0] - P[0]) * a, P[1] + (R[1] - P[1]) * a)
        b = back(q, depth)
        add(line(q[0], q[1], b[0], b[1], SEAM, .9))
    add(line(P[0], P[1], back(P, depth)[0], back(P, depth)[1], RIDGE_CAP, 1.4))     # ridge cap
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
    add(poly([(x0, ywall), (xm, yp), (x1, ywall), (x1, ywall + 4), (xm, yp + 4), (x0, ywall + 4)], SHADE, ' opacity=".2"'))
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
    add(poly([(r0[0], top), back((r0[0], top), dd), back(r0, dd), r0], '#5B3A33'))
    add(poly([(B[0] - w / 2, top), (B[0] + w / 2, top), r0, (B[0] - w / 2, B[1] - w / 2 * s)], '#7E4E40'))
    for k in range(1, 5):
        add(rect(B[0] - w / 2, top + k * 3.6, w, .7, '#6B4136'))
    add(poly([(B[0] - w / 2 - 1.2, top - 2), (B[0] + w / 2 + 1.2, top - 2), back((B[0] + w / 2 + 1.2, top - 2), dd), back((B[0] - w / 2 - 1.2, top - 2), dd)], '#94675A'))
    add(rect(B[0] - w / 2 - 1.2, top - 2, w + 2.4, 2, '#6B4136'))

def cast(x1, d, w=16, y=G, op=.16):
    """the flat shadow a building throws onto the ground off its right side"""
    a = back((x1, y), d)
    add(poly([(x1, y), a, (a[0] + w, a[1]), (x1 + w, y)], SHADE, ' opacity="%s"' % op))

def porch_light(x, y, step=None, on=True):
    lamp_ = rect(x - 1.3, y, 2.6, 3.6, '#F0DDB0')
    s = rect(x - 1.3, y, 2.6, 3.6, '#59607A')
    if on:
        s += lit_group(lamp_, step)
    return s + rect(x - 2, y - 1.2, 4, 1.4, ROOF)

# ================================================================ BACKDROP
def sky():
    stars = [(28, 22, .8, .5), (74, 58, .6, .4), (132, 16, .9, .6), (196, 44, .6, .4), (248, 10, .7, .5), (302, 66, .6, .35),
             (366, 30, .8, .55), (414, 8, .6, .4), (512, 26, .7, .45), (566, 60, .6, .35), (622, 14, .8, .55),
             (668, 48, .6, .4), (724, 22, .7, .5), (790, 54, .6, .35), (842, 18, .8, .55), (884, 64, .6, .35),
             (-30, 40, .8, .5), (940, 36, .8, .5), (160, 84, .5, .3), (470, 70, .5, .3), (700, 86, .5, .3)]
    add('<g class="hm-stars">' + ''.join(circ(x, y, r, STAR, ' opacity="%s"' % o) for x, y, r, o in stars) + '</g>')
    # the evening star, low in the west, and a thin new moon
    add(circ(96, 92, 1.4, '#F2F4F1'))
    mx, my, r = 812, 42, 9
    add('<path d="M%s %sA%s %s 0 1 0 %s %sA%s %s 0 1 1 %s %sZ" fill="#E9ECE7"/>' % (
        f(mx + 3), f(my - r + .5), r, r, f(mx + 3), f(my + r - .5), f(r * .84), f(r * .84), f(mx + 3), f(my - r + .5)))

def ridges():
    base = G - 6
    far = [(x, y - 22) for x, y in [(-120, 160), (-40, 150), (30, 158), (96, 138), (150, 148), (214, 126), (262, 136), (318, 118), (368, 128),
           (420, 112), (468, 122), (520, 100), (556, 84), (594, 98), (640, 92), (690, 112), (744, 104), (800, 124),
           (858, 116), (920, 136), (1000, 128), (1060, 146)]]
    add(poly(far + [(1060, base), (-120, base)], RIDGE))
    for i in range(1, len(far) - 1):
        (px, py), (nx, ny) = far[i], far[i + 1]
        if py < far[i - 1][1] and py < ny:
            foot = (px + (nx - px) * .4, base)
            add(poly([(px, py), (nx, ny), (nx + (nx - px) * .1, base), foot], RIDGE_SH))
    # San Gorgonio keeps a little snow: crisp caps, lit and shade side
    px, py = 556, 62
    lf = lambda t: (px + (520 - px) * t, py + (78 - py) * t)
    rf = lambda t: (px + (594 - px) * t, py + (76 - py) * t)
    add(poly([(px, py), lf(.5), (543, 70.5), (547, 68.4), (551, 71), (556, 68.6)], SNOW))
    add(poly([(px, py), (556, 68.6), (561, 71.4), (566, 69), (570, 71.6), rf(.46)], SNOW_SH))
    # foothills, then the back yards
    hills = [(-120, 186), (0, 178), (120, 188), (240, 176), (360, 186), (480, 178), (600, 190), (720, 176), (840, 186), (960, 178), (1060, 184)]
    d = 'M%s %s' % (f(hills[0][0]), f(hills[0][1]))
    for i in range(1, len(hills)):
        (ax, ay), (bx, by) = hills[i - 1], hills[i]
        mx = (ax + bx) / 2
        d += ' C%s %s %s %s %s %s' % (f(mx), f(ay), f(mx), f(by), f(bx), f(by))
    add('<path d="%s L1060 %s L-120 %sZ" fill="%s"/>' % (d, base, base, HILL))
    # far porch lights on the foothills, static and small
    for x, y in [(20, 190), (88, 186), (176, 191), (300, 184), (338, 188), (610, 193), (668, 186), (772, 184), (860, 190), (930, 186)]:
        add(rect(x, y, 2, 1.4, '#C99A4E', ' opacity=".7"'))
    add(rect(XL, G - 20, XR - XL, 20, YARD))
    add(rect(XL, G - 20, XR - XL, 1, '#1C3078'))

# ================================================================ PLANTS
def tree(x, yb, h, r, leaf=LEAF, lit=LEAF_LIT, trunk=TRUNK):
    cid = uid('hmt')
    cy = yb - h
    add(poly([(x - 1.6, yb), (x - 1, cy + r * .4), (x + 1, cy + r * .4), (x + 1.6, yb)], trunk))
    add('<clipPath id="%s"><circle cx="%s" cy="%s" r="%s"/></clipPath>' % (cid, f(x), f(cy), f(r)))
    add(circ(x, cy, r, lit))
    add(circ(x + r * .28, cy + r * .24, r, leaf, ' clip-path="url(#%s)"' % cid))

def olive(x, yb):
    """a courtyard olive: a twisting low trunk and a loose, silvery crown"""
    T = '#4A4746'
    add(poly([(x - 2, yb), (x - 3, yb - 10), (x - 1, yb - 18), (x + 1.2, yb - 18), (x, yb - 10), (x + 2, yb)], T))
    add(poly([(x - 1, yb - 16), (x - 9, yb - 26), (x - 7.6, yb - 27), (x + .4, yb - 18)], T))
    add(poly([(x + .4, yb - 17), (x + 8, yb - 28), (x + 9.4, yb - 27), (x + 1.4, yb - 16)], T))
    lobes = [(x - 11, yb - 30, 9, 6.5), (x + 1, yb - 35, 11, 7.5), (x + 11, yb - 30, 8.5, 6), (x - 3, yb - 27, 8, 5.5), (x + 6, yb - 25, 7, 5)]
    cid = uid('hmt')
    el = lambda cx, cy, rx, ry: '<ellipse cx="%s" cy="%s" rx="%s" ry="%s"/>' % (f(cx), f(cy), f(rx), f(ry))
    add('<clipPath id="%s">%s</clipPath>' % (cid, ''.join(el(*l) for l in lobes)))
    add('<g fill="%s">%s</g>' % (OLIVE_LIT, ''.join(el(*l) for l in lobes)))
    add('<g fill="%s" clip-path="url(#%s)">%s</g>' % (OLIVE, cid, ''.join(el(cx + rx * .28, cy + ry * .5, rx, ry) for cx, cy, rx, ry in lobes)))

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
    for a in [-170, -146, -122, -101, -79, -58, -34, -10, 166, 14]:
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

def cypress(x, yb, h, w):
    top = yb - h
    add(rect(x - .8, yb - 3, 1.6, 3, TRUNK))
    add('<path d="M%s %s C%s %s %s %s %s %s C%s %s %s %s %s %sZ" fill="%s"/>' % (
        f(x), f(top), f(x - w * .7), f(top + h * .3), f(x - w * .6), f(yb - 5), f(x), f(yb - 2.5),
        f(x + w * .6), f(yb - 5), f(x + w * .7), f(top + h * .3), f(x), f(top), LEAF))
    add('<path d="M%s %s C%s %s %s %s %s %sZ" fill="%s"/>' % (
        f(x), f(top), f(x - w * .7), f(top + h * .3), f(x - w * .6), f(yb - 5), f(x), f(yb - 2.5), LEAF_LIT))

def shrub(x, yb, r, leaf=LEAF, lit=LEAF_LIT):
    cid = uid('hmt')
    add('<clipPath id="%s"><ellipse cx="%s" cy="%s" rx="%s" ry="%s"/></clipPath>' % (cid, f(x), f(yb), f(r * 1.25), f(r)))
    add('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>' % (f(x), f(yb), f(r * 1.25), f(r), lit))
    add('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" clip-path="url(#%s)"/>' % (f(x + r * .35), f(yb + r * .3), f(r * 1.25), f(r), leaf, cid))

def agave(x, yb, s=1.0):
    for a, L, c in ((-160, 9, '#5E8A86'), (-128, 11, '#4F7A77'), (-100, 12, '#5E8A86'), (-76, 12, '#4F7A77'), (-50, 11, '#5E8A86'), (-20, 9, '#4F7A77')):
        ar = math.radians(a)
        ex, ey = x + L * s * math.cos(ar), yb + L * s * math.sin(ar)
        nx, ny = -math.sin(ar) * 1.5 * s, math.cos(ar) * 1.5 * s
        add(poly([(x - nx, yb - ny * .3), (ex, ey), (x + nx, yb + ny * .3)], c))

def hedge(x0, x1, y, h):
    add(rect(x0, y - h, x1 - x0, h, LEAF))
    add(rect(x0, y - h, x1 - x0, 1.8, LEAF_LIT))

def lamp(x, yb, h):
    """a street lamp on the walk, its light a flat pool on the concrete"""
    add('<ellipse cx="%s" cy="%s" rx="17" ry="2.6" fill="#6577B6"/>' % (f(x + 5), f(yb - 1)))
    add(rect(x - .9, yb - h, 1.8, h, '#1A2238'))
    add(rect(x - .9, yb - h, 8, 1.4, '#1A2238'))
    add(rect(x + 3, yb - h + 1.4, 5.4, 2.2, '#F0DDB0'))

# ================================================================ BUILDINGS
def p3(x, y, d):
    return (x + DX * d, y + DY * d)

def hip_roof(a0, a1, top, depth, rh=19, ov=3.5):
    """a low hipped roof of barrel tile over a box: the front hip and the right slope show"""
    xm, hw = (a0 + a1) / 2, (a1 - a0) / 2 + ov
    FL, FR = p3(a0 - ov, top, -ov), p3(a1 + ov, top, -ov)
    BR = p3(a1 + ov, top, depth + ov)
    RF, RB = p3(xm, top - rh, -ov + hw), p3(xm, top - rh, depth + ov - hw)
    front, right = [FL, FR, RF], [FR, BR, RB, RF]
    # right slope, in shade, its tile channels running up the slope
    cid = uid('hmr')
    add('<clipPath id="%s">%s</clipPath>' % (cid, poly(right, '#000')))
    add(poly(right, TILE_SH))
    vx, vy = xm - (a1 + ov), -rh
    g = []
    for k in range(1, 40):
        d = -ov + (depth + 2 * ov) * k / 40
        e = p3(a1 + ov, top, d)
        g.append(line(e[0], e[1], e[0] + vx, e[1] + vy, '#683A2C', .7))
    add('<g clip-path="url(#%s)">%s</g>' % (cid, ''.join(g)))
    # front hip, catching the last of the sky
    cid = uid('hmr')
    add('<clipPath id="%s">%s</clipPath>' % (cid, poly(front, '#000')))
    add(poly(front, TILE))
    mid = ((FL[0] + FR[0]) / 2, (FL[1] + FR[1]) / 2)
    vx, vy = RF[0] - mid[0], RF[1] - mid[1]
    g = []
    n = int((FR[0] - FL[0]) / 3.2)
    for k in range(1, n):
        e = (FL[0] + (FR[0] - FL[0]) * k / n, FL[1])
        g.append(line(e[0], e[1], e[0] + vx, e[1] + vy, TILE_LINE, .8))
    for t in (.25, .5, .75):
        a = (FL[0] + (RF[0] - FL[0]) * t, FL[1] + (RF[1] - FL[1]) * t)
        b = (FR[0] + (RF[0] - FR[0]) * t, FR[1] + (RF[1] - FR[1]) * t)
        g.append(line(a[0], a[1], b[0], b[1], '#8B4F3B', .6))
    add('<g clip-path="url(#%s)">%s</g>' % (cid, ''.join(g)))
    # hip ridges: a lighter cap of tile on each edge that climbs to the ridge
    add(line(FL[0], FL[1], RF[0], RF[1], '#B06E54', 1.3))
    add(line(FR[0], FR[1], RF[0], RF[1], '#A0634B', 1.3))
    add(line(RF[0], RF[1], RB[0], RB[1], '#A0634B', 1.3))
    # the eave: the rolled tile edge, then its shadow on the wall
    add(poly([FL, FR, (FR[0], FR[1] + 2.2), (FL[0], FL[1] + 2.2)], '#6E3A2B'))
    add(poly([FR, BR, (BR[0], BR[1] + 2.2), (FR[0], FR[1] + 2.2)], '#5A3024'))

def courtyard(x0):
    """Spanish courtyard apartments: two stucco wings with hipped tile roofs around a court,
       a gallery block at the back, an arched gate in a low wall between the wings."""
    ww, cw, depth = 92, 104, 92               # wing width, court width, wing depth
    top = G - 90                              # two storeys
    WALL, SIDE, TOPC = '#A49C8A', '#7A7670', '#4B4E61'
    WALL_IN = '#8F8878'                       # court-facing walls, in the building's own shade
    lx0, lx1 = x0, x0 + ww
    rx0, rx1 = lx1 + cw, lx1 + cw + ww
    bd = 58                                   # the gallery block's front face, this deep in the court
    # ---- the court floor (terracotta pavers) and the gallery block at the back
    add(poly([(lx1, G), (rx0, G), back((rx0, G), bd), back((lx1, G), bd)], '#6B4A40'))
    for k in range(1, 6):
        a, b = back((lx1, G), bd * k / 6), back((rx0, G), bd * k / 6)
        add(line(a[0], a[1], b[0], b[1], '#5E4038', .7))
    bx0, by = back((lx1, G), bd)
    bx1, _ = back((rx0, G), bd)
    btop = by - 82
    add(poly([(bx0, btop), (bx1, btop), back((bx1, btop), depth - bd), back((bx0, btop), depth - bd)], TOPC))
    add(rect(bx0, btop, bx1 - bx0, by - btop, WALL_IN))
    add(rect(bx0 - 1.5, btop - 3, bx1 - bx0 + 3, 3.4, TILE))
    add(rect(bx0, btop + .4, bx1 - bx0, 6, SHADE, ' opacity=".14"'))
    # gallery: the upper floor's walkway, a slab with an iron rail; doors open onto it
    gy = by - 42
    add(rect(bx0, gy - 1, bx1 - bx0, 3.6, '#B3AC9B'))
    add(rect(bx0, gy + 2.6, bx1 - bx0, 3, SHADE, ' opacity=".2"'))
    for i, cx in enumerate([bx0 + 24, bx0 + 54, bx0 + 84]):
        lit = ['honey', None, 'cream'][i]
        add(door(cx - 7, gy - 31, 14, 30, '#3A2B28', frame='#2A2B32', glass=lit or 'dark'))
        add(window(cx - 7, by - 34, 14, 22, frame=FRAME_D, lit=['amber', None, 'cream'][i], detail=[None, None, 'plant'][i], mullion=False, sill=False, arch=True))
        if lit:
            add(porch_light(cx + 11, gy - 25))
    add(rect(bx0, gy - 12, bx1 - bx0, 1.3, '#26262E'))
    xx = bx0 + 2
    while xx < bx1:
        add(rect(xx, gy - 11, .7, 10, '#26262E'))
        xx += 3.4
    # ---- the left wing's court-facing side, in shade
    add(poly([(lx1, top), back((lx1, top), bd), back((lx1, G), bd), (lx1, G)], SIDE))
    add(poly([(lx1, top), back((lx1, top), bd), back((lx1, top + 7), bd), (lx1, top + 7)], SHADE, ' opacity=".22"'))
    for u, v, lit in ((16, top + 14, 'low'), (16, G - 38, None)):
        add(side_window(lx1, u, v, 18, 24, frame='#5F5C58', lit=lit))
    # an olive in the court
    olive(lx1 + 30, G - 10)
    # ---- the two wings
    def wing(a0, a1, plan, side_visible):
        if side_visible:
            add(poly([(a1, top), back((a1, top), depth), back((a1, G), depth), (a1, G)], SIDE))
            for k, lit in enumerate(('amber', None)):
                for u, l2 in ((16, lit), (54, None if lit else 'honey')):
                    add(side_window(a1, u, top + 14 + 46 * k, 18, 24, frame='#5F5C58', lit=l2))
            add(poly([(a1, top), back((a1, top), depth), back((a1, top + 7), depth), (a1, top + 7)], SHADE, ' opacity=".22"'))
        add(rect(a0, top, a1 - a0, G - top, WALL))
        add(rect(a0, top, a1 - a0, 7, SHADE, ' opacity=".14"'))
        hip_roof(a0, a1, top, depth)
        # floor band and a plinth
        add(rect(a0, G - 46, a1 - a0, 1.6, '#958E7D'))
        add(rect(a0, G - 5, a1 - a0, 5, '#8A8371'))
        cols = [a0 + (a1 - a0) * k / 4 for k in (1, 3)]
        for i, cx in enumerate(cols):
            up, dn = plan[i], plan[2 + i]
            add(window(cx - 9, top + 14, 18, 26, frame=FRAME_D, lit=up[0], detail=up[1], sill_col='#B9B2A1'))
            add(window(cx - 10, G - 40, 20, 30, frame=FRAME_D, lit=dn[0], detail=dn[1], sill_col='#B9B2A1', arch=True))
        # a juliet balcony on one upper window: a short iron rail on a stone ledge
        jx = cols[plan[4]]
        add(rect(jx - 13, top + 40, 26, 2.4, '#B9B2A1'))
        add(rect(jx - 12, top + 32, 24, 1, '#26262E'))
        for k in range(9):
            add(rect(jx - 12 + k * 3, top + 32, .7, 8, '#26262E'))
    wing(lx0, lx1, [('cream', 'curtains'), (None, None), ('amber', 'floorlamp'), (None, None), 1], False)
    wing(rx0, rx1, [(None, None), ('honey', 'lamp'), (None, None), ('cream', 'shelf'), 0], True)
    # ---- the low garden wall between the wings, with an arched gate and a tiled hood over it
    wt = G - 15
    add(rect(lx1, wt, cw, 15, '#9A927F'))
    add(rect(lx1 - .5, wt - 2.2, cw + 1, 2.6, TILE))
    gx = lx1 + cw / 2
    gw, gh = 22, 32
    add(rect(gx - gw / 2 - 5, G - gh - 6, gw + 10, gh + 6, '#A49C8A'))
    shape = 'M%s %sV%sA%s %s 0 0 1 %s %sV%sZ' % (f(gx - gw / 2), f(G), f(G - gh + gw / 2), f(gw / 2), f(gw / 2), f(gx + gw / 2), f(G - gh + gw / 2), f(G))
    cid = uid('hmg')
    add('<clipPath id="%s"><path d="%s"/></clipPath><g clip-path="url(#%s)">' % (cid, shape, cid))
    add(rect(gx - gw / 2, G - gh, gw, gh, WALL_IN))
    add(rect(gx - gw / 2, G - 12, gw, 12, '#6B4A40'))
    add(rect(gx - 4, G - 28, 9, 16, '#3A2B28'))
    add(rect(gx - 2.6, G - 26, 6.2, 6.5, LIT['honey'][0]))
    add(rect(gx - gw / 2, G - gh, 2.4, gh, SHADE, ' opacity=".3"'))
    for k in range(4):                         # the iron gate, standing open against the right jamb
        add(rect(gx + gw / 2 - 5.6 + k * 1.6, G - gh + gw / 2 - 2, .6, gh - gw / 2 + 2, '#26262E'))
    add('</g>')
    add('<path d="%s" fill="none" stroke="#857E6D" stroke-width="1.4"/>' % shape)
    # the hood: a short shed roof of tile
    hy = G - gh - 7
    add(poly([(gx - gw / 2 - 8, hy), (gx + gw / 2 + 8, hy), back((gx + gw / 2 + 8, hy - 3), 8), back((gx - gw / 2 - 8, hy - 3), 8)], TILE_SH))
    xx = gx - gw / 2 - 7
    while xx < gx + gw / 2 + 8:
        a, b = (xx, hy), back((xx, hy - 3), 8)
        add(line(a[0], a[1], b[0], b[1], TILE_LINE, .8))
        xx += 3.2
    add(rect(gx - gw / 2 - 8, hy, gw + 16, 2.4, TILE))
    add(rect(gx - gw / 2 - 5, hy + 2.4, gw + 10, 1.6, SHADE, ' opacity=".2"'))
    # lanterns either side of the gate, and a potted lemon on the wall
    for lx in (gx - gw / 2 - 9, gx + gw / 2 + 5):
        add(rect(lx + 1.6, G - 27, .8, 3, '#26262E'))
        add(rect(lx, G - 24, 4, 5.4, '#26262E'))
        add(rect(lx + .8, G - 23.2, 2.4, 3.8, '#F0DDB0'))
    px = rx0 - 12
    add(rect(px - 4, wt - 8, 8, 6, '#8A4E3A'))
    add(circ(px, wt - 11, 4.6, LEAF_LIT))
    add(circ(px + 1.2, wt - 10.4, 3.6, LEAF))
    for dx, dy in ((-1.6, -12), (1.4, -9.4), (2.6, -13)):
        add(circ(px + dx, wt + dy, .9, '#E3B667'))
    return dict(x1=rx1, depth=depth)

def member_home(x0):
    """The member's home: a sage Craftsman bungalow with a deep porch. Its lights come on in order."""
    w = 132
    x1, yw, ph, depth = x0 + w, G - 60, 44, 62
    WALL, SIDE, LAP, LAP_S = '#5E8072', '#3F5B55', '#557869', '#38524C'
    xm, yp, s = gable(x0, x1, yw, G, ph, depth, WALL, SIDE, ov=5, seams=7, lap=LAP, lap_side=LAP_S, step=4.6)
    chimney(xm, yp, x1, yw, s, .5, 34)
    # Craftsman knee braces under the gable eaves
    for ex, sg in ((x0, 1), (x1, -1)):
        add(poly([(ex, yw + 1), (ex + sg * 9, yw + 1 - 9 * s), (ex + sg * 9, yw + 1 - 9 * s + 2), (ex + sg * 1.6, yw + 3.6)], TRIM_SH))
    # attic: a pair of windows centred under the peak (step 4)
    add(window(xm - 15, yw - 27, 13, 17, lit='honey', detail=None, mullion=False, step=4))
    add(window(xm + 2, yw - 27, 13, 17, lit='honey', detail='lamp', mullion=False, step=4))
    # gable vent stripes above them
    # ---- porch across the left: shed roof on tapered columns standing on stone piers
    pl, pr = x0 + 3, x0 + 88
    add(rect(pl, G - 44, pr - pl, 40, '#4F6F63'))                          # porch shade on the wall
    # the porch window, the front door, the porch light
    add(window(x0 + 16, G - 36, 24, 24, lit='amber', detail='floorlamp', step=3))
    dx0 = x0 + 58
    add(door(dx0, G - 4 - 34, 16, 34, GREEN, glass='cream', step=2))
    add(porch_light(dx0 + 22.5, G - 30, step=1))
    # porch roof: fascia band and its shadow, then the columns
    add(poly([(pl - 3, G - 50), (pr + 3, G - 50), (pr + 3, G - 46), (pl - 3, G - 46)], ROOF_PLANE))
    add(rect(pl - 3, G - 46, pr - pl + 6, 3.6, ROOF))
    add(rect(pl - 3, G - 42.4, pr - pl + 6, 2.4, SHADE, ' opacity=".2"'))
    # porch deck, its light pool (step 1), the doormat
    add(rect(pl - 3, G - 4, pr - pl + 6, 4, '#7D8183'))
    add(rect(pl - 3, G - 4, pr - pl + 6, 1, '#999DA0'))
    add(lit_group(poly([(dx0 - 12, G - 4), (dx0 + 34, G - 4), (dx0 + 36, G), (dx0 - 14, G)], '#B9A57E') +
                  rect(dx0 - 12, G - 4, 46, 1, '#D7C28F'), 1))
    add(rect(dx0 - 2, G - 4.6, 20, 1.6, GREEN_L))                          # the doormat
    for px in (pl + 4, pr - 4):
        add(poly([(px - 2.4, G - 16), (px - 1.6, G - 42.4), (px + 1.6, G - 42.4), (px + 2.4, G - 16)], TRIM))
        add(rect(px - 4.2, G - 16, 8.4, 12, '#7C7A80'))
        add(rect(px - 4.6, G - 17.4, 9.2, 1.6, '#9C9AA0'))
        for yy in (G - 12.4, G - 8.4):
            add(rect(px - 4.2, yy, 8.4, .7, '#68666C'))
    # steps down from the door to the front path
    add(rect(dx0 - 4, G - 1.6, 24, 1.6, '#999DA0'))
    # ---- the right bay: a picture window with a transom, a flower box under it (step 3)
    bx = (pr + x1) / 2
    add(window(bx - 17, G - 42, 34, 28, lit='cream', detail='curtains', transom=True, step=3))
    add(rect(bx - 19, G - 10.4, 38, 4.4, '#7A4A1C'))
    for j in range(7):
        add(circ(bx - 15 + j * 5, G - 11, 2.2, '#E3B667' if j % 2 else '#2F6A4E'))
    # side wall: the kitchen window (step 5)
    add(side_window(x1, depth / 2 - 12, G - 42, 24, 24, lit='amber', step=5))
    return dict(x1=x1, depth=depth, door=(dx0, 16), xm=xm, yp=yp)

def duplex(x0):
    w = 156
    x1, yw, ph, depth = x0 + w, G - 84, 40, 58
    xm, yp, s = gable(x0, x1, yw, G, ph, depth, '#8C7E62', '#655C4E', seams=8, lap='#82755A', lap_side='#5B5347', step=5)
    add(rect(xm - .8, yw, 1.6, G - yw, '#7D7056'))                       # party line between the two homes
    add(rect(x0, G - 42, w, 2, '#7D7056'))                                # floor band
    add(window(xm - 7, yw - 25, 14, 13, mullion=False))
    cols = [x0 + w * k / 8 for k in (1, 3, 5, 7)]
    ups = [('honey', 'curtains'), (None, None), (None, None), ('tv', None)]
    for cx, (lit, det) in zip(cols, ups):
        add(window(cx - 10, yw + 10, 20, 22, lit=lit, detail=det))
    add(window(cols[0] - 10, G - 35, 20, 22, lit='amber', detail='sofa'))
    add(window(cols[3] - 10, G - 35, 20, 22))
    add(door(cols[1] - 8, G - 34, 16, 34, '#2D3E6B', glass='honey'))
    add(door(cols[2] - 8, G - 34, 16, 34, '#7A4A1C', glass='dark'))
    add(poly([(cols[1] - 14, G - 40), (cols[2] + 14, G - 40), (cols[2] + 14, G - 37), (cols[1] - 14, G - 37)], ROOF))
    add(rect(cols[1] - 14, G - 37, cols[2] - cols[1] + 28, 2, SHADE, ' opacity=".2"'))
    add(porch_light(xm, G - 33))
    add(side_window(x1, depth / 2 - 11, yw + 10, 22, 22, lit='low'))
    add(side_window(x1, depth / 2 - 11, G - 35, 22, 22))
    return dict(x1=x1, depth=depth, cols=cols)

def adu(x0, d0=52):
    """backyard cottage behind the duplex: a shed roof, board and batten, its own front door"""
    fx0, fyb = back((x0, G), d0)
    fx1 = fx0 + 58
    yt_l, yt_r = fyb - 50, fyb - 40
    depth = 34
    add(poly([(fx1, yt_r), back((fx1, yt_r), depth), back((fx1, fyb), depth), (fx1, fyb)], '#565A6A'))
    sl = (yt_r - yt_l) / (fx1 - fx0)
    add(poly([(fx0 - 3, yt_l - 3 * sl - 2.6), (fx1 + 3, yt_r + 3 * sl - 2.6), back((fx1 + 3, yt_r + 3 * sl - 2.6), depth), back((fx0 - 3, yt_l - 3 * sl - 2.6), depth)], ROOF_PLANE))
    add(poly([(fx0, yt_l), (fx1, yt_r), (fx1, fyb), (fx0, fyb)], '#7A7F8C'))
    xx = fx0 + 5
    while xx < fx1 - 2:
        add(rect(xx, yt_l + (xx - fx0) * sl, .9, fyb - yt_l - (xx - fx0) * sl, '#6E7380'))
        xx += 5.5
    add(poly([(fx0, yt_l), (fx1, yt_r), (fx1, yt_r + 3.6), (fx0, yt_l + 3.6)], SHADE, ' opacity=".2"'))
    add(poly([(fx0 - 3, yt_l - 3 * sl - 2.6), (fx1 + 3, yt_r + 3 * sl - 2.6), (fx1 + 3, yt_r + 3 * sl), (fx0 - 3, yt_l - 3 * sl)], ROOF))
    add(door(fx0 + 9, fyb - 31, 14, 31, '#0E6B4E', glass='honey'))
    add(window(fx0 + 31, fyb - 34, 20, 18, lit='amber', detail='plant'))
    return dict(x1=fx1, base=fyb)

def cottage(x0):
    """a white stucco cottage with a low gable and a tiled stoop"""
    w = 120
    x1, yw, ph, depth = x0 + w, G - 50, 30, 60
    gable(x0, x1, yw, G, ph, depth, '#A9ABA9', '#777B88', seams=6)
    add(window(x0 + 16, G - 38, 26, 24, detail=None))
    add(door(x0 + 54, G - 36, 16, 34, '#16211D', glass='dark'))
    add(window(x1 - 42, G - 38, 26, 24, lit='honey', detail='blind'))
    add(rect(x0 + 50, G - 42, 24, 3, ROOF))
    add(rect(x0 + 50, G - 4, 24, 4, '#8A4E3A'))
    add(side_window(x1, depth / 2 - 12, G - 38, 24, 24))
    return dict(x1=x1, depth=depth)

# ================================================================ PEOPLE (drawn as in gen/queue.py)
MAT = {
    'ink':    ('#1C2924', '#33443D'),
    'ink2':   ('#26352F', '#3E4F47'),
    'denim':  ('#2E4378', '#445C98'),
    'paper':  ('#C9CEC8', '#E4E8E2'),
    't2':     ('#A9732F', '#C68E48'),
}
NECK = {'t2': '#8C5B22'}
TONE = {'t2': MAT['t2'][0]}

def _lit(el, base, light, dx, dy):
    cid = uid('hmp')
    return (f'<clipPath id="{cid}">{el}/></clipPath><g clip-path="url(#{cid})">'
            f'{el} fill="{light}"/>{el} fill="{base}" transform="translate({f(dx)} {f(dy)})"/></g>')

def P(d, fill, extra='', lit=(3, 1)):
    if fill.startswith('@'):
        base, light = MAT[fill[1:]]
        return _lit(f'<path d="{d}"', base, light, *lit)
    return f'<path d="{d}" fill="{fill}"{extra}/>'

def S(d, stroke, w):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"/>'

def E(cx, cy, rx, ry, fill, lit=(2.6, .8)):
    base, light = MAT[fill[1:]]
    return _lit(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}"', base, light, *lit)

def R(x, y, w, h, fill, rx=0):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}"/>'

def leg(hx, hy, ax, ay, wt, wb, fill):
    return P(f'M{f(hx-wt/2)} {f(hy+wt/2)} A{f(wt/2)} {f(wt/2)} 0 0 1 {f(hx+wt/2)} {f(hy+wt/2)} L{f(ax+wb/2)} {f(ay)} L{f(ax-wb/2)} {f(ay)} Z', fill, lit=(2.6, 0))

def shoe(x0, l, h, fill, sole=None):
    d = f'M{f(x0)} 0 V{f(-h+2.5)} Q{f(x0)} {f(-h)} {f(x0+2.5)} {f(-h)} H{f(x0+l-h*1.1)} C{f(x0+l-h*.3)} {f(-h)} {f(x0+l)} {f(-h*.55)} {f(x0+l)} 0 Z'
    s = P(d, fill)
    if sole: s += R(x0, -2.4, l, 2.4, sole, 1.2)
    return s

def torso(x1, x2, top, hem, flare=0, r=10):
    cx = (x1 + x2) / 2
    return (f'M{f(x1)} {f(top+r)} C{f(x1)} {f(top+2)} {f(cx-(x2-x1)*.28)} {f(top)} {f(cx)} {f(top)} '
            f'C{f(cx+(x2-x1)*.3)} {f(top)} {f(x2)} {f(top+3)} {f(x2)} {f(top+r)} '
            f'L{f(x2+flare)} {f(hem-4)} Q{f(x2+flare)} {f(hem)} {f(x2+flare-4)} {f(hem)} '
            f'L{f(x1-flare+4)} {f(hem)} Q{f(x1-flare)} {f(hem)} {f(x1-flare)} {f(hem-4)} Z')

def mover():
    """The member, home with the last moving box: overalls, cap turned back, facing the door."""
    t = 't2'; g = []
    g += [leg(25, -88, 22, -6, 15, 11, '@denim'), leg(35, -88, 40, -6, 15, 11, '@denim')]
    g += [shoe(12, 20, 10, '#4A2E0C', '#2A1A06'), shoe(33, 20, 10, '#4A2E0C', '#2A1A06')]
    g += [P(torso(12, 48, -158, -84, 0, 14), '@paper', lit=(-5, 1.2))]
    g += [P('M16 -130 L44 -130 L46 -84 L14 -84 Z', '@denim'), S('M19 -131 L22 -156 M41 -131 L39 -156', '#16211D', 3.5)]
    g += [P('M34 -138 L66 -138 L74 -143 L42 -143 Z', '#D9BE88'), P('M66 -138 L74 -143 L74 -110 L66 -105 Z', '#A57C3E'),
          P('M34 -138 H66 V-105 H34 Z', '#C39752'), R(47, -138, 6, 33, '#D3AD6C')]
    g += [S('M37 -150 L38.5 -113 Q38.5 -103 48 -103 L57 -103', '#A7ADA8', 11), S('M37 -150 L38.5 -113 Q38.5 -103 48 -103 L57 -103', '#D3D8D2', 8.6),
          f'<circle cx="62" cy="-104.5" r="4.6" fill="{TONE[t]}"/>']
    g += [R(31 - 4, -168, 8, 12, NECK[t], 4), E(33, -172, 10.5, 12, '@' + t, lit=(3, .6))]
    g += [P('M22 -174 C21 -185 28 -188 34 -188 C41 -188 44 -182 44 -175 Z', '@ink2'),
          P('M23 -177 L11 -174 C10 -172 12 -171 14 -171 L23 -172 Z', '#16211D')]
    return g, 31

def place(parts, cx, feet):
    return '<g transform="translate(%s %s) scale(%s)">%s</g>' % (f(cx), f(feet), ('%.4f' % FS).rstrip('0'), ''.join(parts))

def bike(x, yb):
    """a bike parked on its stand on the walk, facing right; x = rear hub"""
    r = 5.6
    fx, hx = x, x + 17.5                   # rear and front hubs
    bb = (x + 7.4, yb - r + .6)            # bottom bracket
    st = (x + 5.6, yb - r - 9)             # seat cluster
    ht = (x + 15.4, yb - r - 9.6)          # head tube top
    s = []
    for cx in (fx, hx):
        s.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="#141A2E" stroke-width="1.5"/>' % (f(cx), f(yb - r), f(r)))
        s.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="#7A86B4" stroke-width=".5"/>' % (f(cx), f(yb - r), f(r - 1.3)))
        s.append(circ(cx, yb - r, .8, '#B9BFC9'))
    fr = '#E3B667'
    for a, b in ((( fx, yb - r), bb), ((fx, yb - r), st), (bb, st), (st, ht), (bb, ht)):
        s.append(line(a[0], a[1], b[0], b[1], fr, 1.1, ' stroke-linecap="round"'))
    s.append(line(ht[0], ht[1], hx, yb - r, '#C99A4E', 1.1, ' stroke-linecap="round"'))
    s.append(line(st[0], st[1], st[0] - .6, st[1] - 2.4, '#141A2E', .9))
    s.append(rect(st[0] - 2.8, st[1] - 3.2, 5, 1.2, '#141A2E'))                  # saddle
    s.append(line(ht[0], ht[1], ht[0] - .4, ht[1] - 2.6, '#141A2E', .9))
    s.append(line(ht[0] - .4, ht[1] - 2.6, ht[0] - 3, ht[1] - 2.6, '#141A2E', 1.1, ' stroke-linecap="round"'))
    s.append(line(bb[0], bb[1], bb[0] - 2.4, yb, '#141A2E', .8))                 # the stand
    s.append(circ(bb[0], bb[1], 1.4, '#141A2E'))
    s.append(rect(fx - 4, yb - r - 4.6, 7, 1.2, '#141A2E'))                       # rear rack
    return ''.join(s)

# ================================================================ ASSEMBLE
def scene():
    add('<g class="hm-world">')
    sky()
    ridges()
    # ---- back row (drawn back to front, left to right, so each side wall tucks behind its neighbour)
    tree(8, G - 6, 66, 26)
    palm(-4, G, 150, 5, .95)
    cy_ = courtyard(30)
    cast(cy_['x1'], cy_['depth'], 18)
    palm(344, G - 2, 176, 6, 1.05)
    tree(552, G - 14, 74, 27)                  # a backyard tree between the bungalow and the duplex
    adu(702)
    home = member_home(HOME_C - 66)
    cast(home['x1'], home['depth'], 16)
    dp = duplex(568)
    cast(dp['x1'], dp['depth'], 16)
    palm(806, G, 150, -4, .95)
    ct = cottage(820)
    cypress(816, G, 46, 9)
    # ---- front yards: a lawn band between the houses and the walk
    add(rect(XL, G, XR - XL, WB - G, LAWN))
    add(rect(XL, G, XR - XL, 1, LAWN_LIT))
    # the bungalow's front path, from the steps back to the walk
    dx0, dw = home['door']
    tl, tr = dx0 - 2, dx0 + dw + 2
    d = (WB - G) / -DY
    bl_, br_ = tl - DX * d, tr - DX * d
    add(poly([(bl_, WB), (br_, WB), (tr, G), (tl, G)], PATH))
    add(poly([(br_, WB), (br_ + 1.2, WB), (tr + 1.2, G), (tr, G)], PATH_SIDE))
    # light from the open porch falls on the path (step 1)
    add(lit_group(poly([(bl_ + 3, WB), (br_ - 3, WB), (tr - 1, G), (tl + 1, G)], '#A69C88'), 1))
    # the courtyard's path to its gate
    gx = 30 + 92 + 52
    add(poly([(gx - 11 - DX * d, WB), (gx + 11 - DX * d, WB), (gx + 11, G), (gx - 11, G)], '#8E6A58'))
    # duplex: two short paths
    for cx in dp['cols'][1:3]:
        add(poly([(cx - 7 - DX * d, WB), (cx + 7 - DX * d, WB), (cx + 7, G), (cx - 7, G)], PATH))
    add(poly([(ct['x1'] - 58 - DX * d, WB), (ct['x1'] - 44 - DX * d, WB), (ct['x1'] - 44, G), (ct['x1'] - 58, G)], PATH))
    # plantings
    hedge(30, 120, WB - 3, 7)
    hedge(228, 318, WB - 3, 7)
    shrub(HOME_C - 58, WB - 5, 4.6)
    shrub(HOME_C - 40, WB - 4, 4)
    agave(HOME_C + 40, WB - 2, .8)
    shrub(HOME_C + 58, WB - 5, 5)
    agave(600, WB - 2, .7)
    agave(694, WB - 2, .8)
    shrub(846, WB - 4, 4.4)
    # the mailbox at the head of the bungalow's path
    mx = HOME_C - 74                       # left of the porch, clear of the piers
    add(rect(mx - .7, WB - 14, 1.4, 14, '#1A2238'))
    add('<path d="M%s %sV%sA3 3 0 0 1 %s %sV%sZ" fill="#1A2238"/>' % (f(mx - 4.5), f(WB - 13), f(WB - 17), f(mx + 1.5), f(WB - 17), f(WB - 13)))
    add(rect(mx + 1.5, WB - 20, .8, 4.6, '#9E3A2E'))
    # ---- the member, at the door with the last box
    g, bcx = mover()
    add('<g class="hm-mover">' + place(g, dx0 - 12 - bcx * FS, G - 4) + '</g>')
    # ---- the walk, the kerb, the street (the street is the band itself)
    add(rect(XL, WB, XR - XL, WF - WB, WALK))
    add(rect(XL, WB, XR - XL, 1.1, WALK_EDGE))
    jd = (WF - WB) / -DY
    for x in range(XL, XR, 30):
        add(line(x, WF, x + DX * jd, WB, WALK_J, .9))
    lamp(352, WF - 3, 62)
    lamp(752, WF - 3, 62)
    add(bike(546, WB + 7))
    add(rect(XL, WF, XR - XL, 1.6, KERB_LIP))
    add(rect(XL, WF + 1.6, XR - XL, 3.4, KERB))
    # ---- the leader up to the "Yours" tag
    tx, ty0, ty1 = HOME_C, home['yp'] - 5, TAG_Y
    add('<g class="hm-mark"><path class="hm-line" d="M%s %sV%s" stroke="%s" stroke-width="1.2"/>'
        '<circle class="hm-dot" cx="%s" cy="%s" r="2.2" fill="%s"/></g>' % (f(tx), f(ty0), f(ty1), GREEN_L, f(tx), f(ty1), GREEN_L))
    add('</g>')

TAG_Y = 96        # where the tag sits (its bottom-centre), in scene units
scene()
svg = ''.join(out)

KEY = ('<svg viewBox="0 0 20 20" aria-hidden="true" focusable="false"><circle cx="6.5" cy="10" r="3.6"/>'
       '<path d="M10.1 10H17.5M14.8 10v2.8M17.5 10v2.2"/></svg>')
label = ('Evening on a co-op street in the Inland Empire, under the San Bernardino mountains: a Spanish courtyard building, '
         'a duplex with a backyard cottage, a stucco cottage and, in the middle, a green Craftsman bungalow. '
         'Its owner stands at the front door with a moving box, the lights come on, and a tag on the roof reads Yours.')
html = ('<figure class="hm-art" role="img" aria-label="%s">\n'
        '  <div class="hm-stage">\n'
        '    <svg class="hm-svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">%s</svg>\n'
        '    <span class="hm-yours" style="--x:%s;--y:%s" aria-hidden="true"><span class="hm-yours-in">%s<span>Yours</span></span></span>\n'
        '  </div>\n'
        '</figure>') % (label, W, H, svg, f(HOME_C), f(TAG_Y), KEY)

START, END = '<!-- @gen:home (written by gen/home.py) -->', '<!-- @gen:home:end -->'
sec = os.path.join(ROOT, 'sections', 'rw-home.html')
s = open(sec).read()
if START in s:
    a = s.index(START)
    b = s.index(END) + len(END)
    s = s[:a] + START + '\n' + html + '\n    ' + END + s[b:]
else:
    a = s.index('<div class="cp-slot" data-slot="home-art"')
    b = s.index('</div>', a) + len('</div>')
    s = s[:a] + START + '\n' + html + '\n    ' + END + s[b:]
open(sec, 'w').write(s)
print('wrote', len(html), 'bytes into', sec)
