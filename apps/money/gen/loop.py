#!/usr/bin/env python3
"""Earn hero art: "the loop" — the life of one dollar in Earn, as a small working world.

   python3 gen/loop.py

A sidewalk slab in the house camera (gen/coop.py, gen/queue.py: one oblique camera, depth d is drawn
as (+0.5d, -0.28d); flat planes, a lighter plane down the lit left edge, solid shade planes; no
gradients, filters, blur or glow). On it stand the four stations, and the path runs THROUGH them:

  01 Your savings   a floor safe. The coin comes home on the cash line, drops into the slot on top
                    (the dial turns, the lamp on the plate lights), then rolls out of the chute in
                    the front (the flap drops) onto the groove in the sidewalk.
  02 The pool       a tray of members' coin stacks, yours in green. The coin hops over the wall and
                    drops in (your stack grows a coin), then is lifted out again and lent on.
  03 A member's     Mike's Tire, a Clear Partner. The coin rolls in the shop door (the door swings);
     purchase       the bay door rolls up and a member walks out rolling a new tire.
  04 Clears on      a desk calendar and the pay envelope. The member walks behind it; the page flips
     payday         to PAYDAY 15 and the cleared stamp lands; the envelope flap opens and the coin is
                    hoisted out with its carry (a green rim and a small green coin riding on it), up
                    the pole and back along the cash line to your safe.

The coin's whole journey (and the member's walk, and the moments each station reacts) is computed
here and written as a JSON script on each stage (data-script); js/er-hero.js only plays it. Layers,
back to front: ground, station backs, coins inside things, members inside the bay, station fronts
(with real holes for the chute, the door and the bay), members on the walk, the calendar, coins in
the open. Two clip paths finish the job (above the safe's slot, above the envelope's mouth).

Two compositions, one set of objects:
  .erl-wide  1280 x 430   one sidewalk, read left to right; the cash line is the return run overhead
  .erl-tall   360 x 556   two sidewalks (01 02 above, 04 03 below), a chute down the right, the hoist
                          up the left

Writes the markup between the @gen:loop markers in site/sections/er-hero.html."""
import os, re, math, json

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
DX, DY = 0.5, -0.28

def f(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s
def back(p, d): return (p[0] + DX * d, p[1] + DY * d)
def pts(p): return ' L'.join(f(x) + ' ' + f(y) for x, y in p)
def poly(p, fill, extra=''): return '<path d="M%sZ" fill="%s"%s/>' % (pts(p), fill, extra)
def rect(x, y, w, h, fill, extra='', rx=0):
    r = ' rx="%s"' % f(rx) if rx else ''
    return '<rect x="%s" y="%s" width="%s" height="%s"%s fill="%s"%s/>' % (f(x), f(y), f(w), f(h), r, fill, extra)
def circ(x, y, r, fill, extra=''): return '<circle cx="%s" cy="%s" r="%s" fill="%s"%s/>' % (f(x), f(y), f(r), fill, extra)
def ell(x, y, rx, ry, fill, extra=''): return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"%s/>' % (f(x), f(y), f(rx), f(ry), fill, extra)
def line(x1, y1, x2, y2, stroke, w, extra=''):
    return '<path d="M%s %sL%s %s" stroke="%s" stroke-width="%s"%s/>' % (f(x1), f(y1), f(x2), f(y2), stroke, f(w), extra)
def text(x, y, s, size, fill, cls='erl-t-mono', anchor='middle', extra=''):
    return f'<text class="erl-t {cls}" x="{f(x)}" y="{f(y)}" text-anchor="{anchor}" font-size="{f(size)}" fill="{fill}"{extra}>{s}</text>'
def rpath(x, y, w, h): return f'M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z'

_n = [0]; PFX = ['a']
def uid(): _n[0] += 1; return 'erl%s%d' % (PFX[0], _n[0])
def lit(shape, base, light, dx=3, dy=1, eo=False):
    """a flat lit plane down the left edge: the shape in the light colour, the base shifted right, clipped"""
    c = uid(); r = ' fill-rule="evenodd" clip-rule="evenodd"' if eo else ''
    return (f'<clipPath id="{c}">{shape}{r}/></clipPath><g clip-path="url(#{c})">{shape}{r} fill="{light}"/>'
            f'{shape}{r} fill="{base}" transform="translate({f(dx)} {f(dy)})"/></g>')
def Lrect(x, y, w, h, base, light, rx=0, dx=3, dy=1):
    r = ' rx="%s"' % f(rx) if rx else ''
    return lit(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"{r}', base, light, dx, dy)
def Lpath(d, base, light, dx=3, dy=1, eo=False): return lit(f'<path d="{d}"', base, light, dx, dy, eo)
def Lpoly(p, base, light, dx=3, dy=1): return Lpath('M%sZ' % pts(p), base, light, dx, dy)
def Lcirc(x, y, r, base, light, dx=2.4, dy=.8): return lit(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"', base, light, dx, dy)
def Lell(x, y, rx, ry, base, light, dx=2.4, dy=.6): return lit(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}"', base, light, dx, dy)

# ---------------------------------------------------------------- palette (on the green band #6FCB9F)
INK, INK2, INK3 = '#16211D', '#1E2C27', '#2A3934'
INK_L = '#33443D'
SIDE_INK = '#0F1714'
PAPER, PAPER2, PAPER3 = '#DFE3DE', '#E9ECE7', '#F2F4F1'
P_SIDE, P_TOP, P_LINE = '#BFC6BF', '#F7F8F6', '#C5CAC5'
GREEN, GREEN_L, GREEN_LIT, GREEN_SIDE = '#0E6B4E', '#6FCB9F', '#1A8061', '#0A5440'
GLASS, GLASS_R = '#2F3D44', '#43555E'
SHADE = '#16211D'
WALK, WALK_J, WALK_F, WALK_S = '#E6EAE5', '#D3D9D2', '#C4CCC4', '#AEB8AF'   # the sidewalk: top, joints, kerb face, end face
GROOVE, GROOVE_L = '#B9C2B9', '#F4F6F3'

def cast(p, op=.13): return poly(p, SHADE, ' opacity="%s"' % op)
def box(x0, x1, ytop, ybase, d, front, front_l, side, top, dx=3):
    return (poly([(x1, ytop), back((x1, ytop), d), back((x1, ybase), d), (x1, ybase)], side) +
            poly([(x0, ytop), (x1, ytop), back((x1, ytop), d), back((x0, ytop), d)], top) +
            Lrect(x0, ytop, x1 - x0, ybase - ytop, front, front_l, dx=dx))

# ---------------------------------------------------------------- people (the house figures, gen/queue.py)
MAT = {'ink': ('#1C2924', '#33443D'), 'ink2': ('#26352F', '#3E4F47'), 'grey': ('#5A635E', '#7B847F'),
       'light': ('#A4ACA7', '#C8CEC8'), 'paper': ('#D9DED7', '#F3F5F1'), 'green': ('#0E6A4D', '#1A8962'),
       'greenl': ('#5BB388', '#8ED6B1'), 'amberl': ('#D3A14F', '#EAC784'), 'cobalt': ('#22409F', '#3A5CC9'),
       'cobaltl': ('#6676B5', '#8C9AD0'),
       't1': ('#D3A257', '#E8C07A'), 't2': ('#A9732F', '#C68E48'), 't3': ('#83531A', '#A16A2A'), 't4': ('#5C3A10', '#7D5221')}
SLEEVE = {'ink': '#131E1A', 'ink2': '#1C2A24', 'grey': '#4B544F', 'light': '#939B96', 'paper': '#C6CCC5',
          'green': '#0A5A42', 'greenl': '#4CA479', 'cobalt': '#1B3587', 'cobaltl': '#5565A6', 'amberl': '#B98A3E'}
NECK = {'t1': '#B5853D', 't2': '#8C5B22', 't3': '#6A4213', 't4': '#4A2E0B'}
def P(d, fill, lit_=(3, 1)):
    if fill.startswith('@'):
        b, l = MAT[fill[1:]]; return Lpath(d, b, l, *lit_)
    return f'<path d="{d}" fill="{fill}"/>'
def S(d, stroke, w):
    cap = f'fill="none" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"'
    if stroke.startswith('@'):
        k = stroke[1:]
        return (f'<path d="{d}" {cap} stroke="{MAT[k][1]}" transform="translate(-2 -.4)"/>'
                f'<path d="{d}" {cap} stroke="{SLEEVE.get(k, MAT[k][0])}"/>')
    return f'<path d="{d}" {cap} stroke="{stroke}"/>'
def E(cx, cy, rx, ry, fill, lit_=(2.6, .8)):
    if fill.startswith('@'):
        b, l = MAT[fill[1:]]; return Lell(cx, cy, rx, ry, b, l, *lit_)
    return ell(cx, cy, rx, ry, fill)
def torso(x1, x2, top, hem, flare=0, r=10):
    cx = (x1 + x2) / 2
    return (f'M{f(x1)} {f(top+r)} C{f(x1)} {f(top+2)} {f(cx-(x2-x1)*.28)} {f(top)} {f(cx)} {f(top)} '
            f'C{f(cx+(x2-x1)*.3)} {f(top)} {f(x2)} {f(top+3)} {f(x2)} {f(top+r)} '
            f'L{f(x2+flare)} {f(hem-4)} Q{f(x2+flare)} {f(hem)} {f(x2+flare-4)} {f(hem)} '
            f'L{f(x1-flare+4)} {f(hem)} Q{f(x1-flare)} {f(hem)} {f(x1-flare)} {f(hem-4)} Z')
def leg_d(wt, wb, L):
    """a leg hanging from the hip at (0,0) to the ankle at (0,L)"""
    return f'M{f(-wt/2)} {f(wt/2)} A{f(wt/2)} {f(wt/2)} 0 0 1 {f(wt/2)} {f(wt/2)} L{f(wb/2)} {f(L)} L{f(-wb/2)} {f(L)} Z'
def shoe_d(x0, l, h, y):
    return (f'M{f(x0)} {f(y)} V{f(y-h+2.5)} Q{f(x0)} {f(y-h)} {f(x0+2.5)} {f(y-h)} H{f(x0+l-h*1.1)} '
            f'C{f(x0+l-h*.3)} {f(y-h)} {f(x0+l)} {f(y-h*.55)} {f(x0+l)} {f(y)} Z')

LOOKS = [  # shirt, trousers, skin, hair colour, hair style, shoe, sole
    ('amberl', 'ink', 't3', INK, 0, '#16211D', '#E9ECE7'),
    ('greenl', 'greenl', 't1', '#5C3A10', 1, '#F2F4F1', '#A7ADA8'),
    ('cobaltl', 'ink2', 't4', INK, 2, '#4A2E0C', '#2A1A06'),
]
TIRE_R = 33          # figure units (a person is 180)
TIRE_C = (40, -TIRE_R)
def walker(look):
    """a member walking right, rolling a new tire. Figure units: 180 tall, feet at (0,0).
    Returns the parts; the legs and the tire are separate so the script can move them."""
    shirt, pants, tone, hair, style, shoe, sole = look
    hip = -86
    def legg(fill, dark):
        s = P(leg_d(14, 10, 80), fill, (2.6, 0)) if not dark else f'<path d="{leg_d(14, 10, 80)}" fill="{fill}"/>'
        s += f'<path d="{shoe_d(-6, 20, 8.5, 86)}" fill="{shoe}"/>' + rect(-6, 83.6, 20, 2.4, sole, rx=1.2)
        return s
    legB = legg(SLEEVE.get(pants, MAT[pants][0]), True)
    legF = legg('@' + pants, False)
    body = []
    body.append(S('M-4 -146 Q-12 -120 -10 -96', '@' + shirt, 10))                 # far arm, swinging back
    body.append(circ(-10, -93, 4.4, NECK[tone]))
    body.append(P(torso(-17, 17, -154, hip + 6, 0, 13), '@' + shirt, (-5, 1.2)))
    body.append(Lrect(-16, hip, 32, 7, *MAT[pants], rx=3, dx=-3, dy=0))
    body.append(S('M6 -146 Q14 -112 29 -76', '@' + shirt, 10.5))                   # near arm, down to the tire
    body.append(circ(30.5, -73.5, 4.8, MAT[tone][0]))
    body.append(rect(-1.75, -166, 7.5, 14, NECK[tone], rx=3.75))
    body.append(E(4, -172, 10.5, 12, '@' + tone, (3, .6)))
    if style == 0:
        body.append(P('M-7 -172 C-8 -184 0 -188 6 -188 C13 -188 16 -182 16 -176 C10 -179 4 -178 1 -172 L-1 -163 C-5 -163 -7 -167 -7 -172 Z', hair))
    elif style == 1:
        body.append(circ(-9, -181, 6.4, hair))
        body.append(P('M-7.5 -173 C-9 -185 -1 -189 6 -188 C13 -187 16 -182 16 -177 C9 -179 3 -177 0 -171 C-2 -166 -6 -166 -7.5 -173 Z', hair))
    else:
        body.append(P('M-8 -174 C-8 -185 0 -188 6 -188 C12 -188 15 -183 15 -177 Z', '@ink2'))
        body.append(P('M-8 -177 L-20 -174 C-21 -172 -19 -171 -17 -171 L-8 -172 Z', INK))
    tx, ty = TIRE_C
    t = [circ(0, 0, TIRE_R, '#1C2924')]
    for i in range(18):
        a = i / 18 * math.tau
        t.append(line(math.cos(a) * 28.5, math.sin(a) * 28.5, math.cos(a) * 33, math.sin(a) * 33, '#33443D', 2.6))
    t.append(circ(0, 0, 25, '#26352F'))
    t.append(Lcirc(0, 0, 17, '#A4ACA7', '#C8CEC8', 2.6, .8))
    t.append(circ(0, 0, 11.5, '#8E9791'))
    for i in range(5):
        a = i / 5 * math.tau - math.pi / 2
        t.append(circ(math.cos(a) * 7.5, math.sin(a) * 7.5, 1.8, '#5A635E'))
    t.append(circ(0, 0, 3.4, '#5A635E'))
    return dict(legB=legB, legF=legF, body=''.join(body), tire=''.join(t), hip=hip, tire_c=TIRE_C)

def leg_q(hx, hy, ax, ay, wt, wb, fill):
    return P(f'M{f(hx-wt/2)} {f(hy+wt/2)} A{f(wt/2)} {f(wt/2)} 0 0 1 {f(hx+wt/2)} {f(hy+wt/2)} L{f(ax+wb/2)} {f(ay)} L{f(ax-wb/2)} {f(ay)} Z', fill, (2.6, 0))

def rivera():
    """D. Rivera, the sample member: the house "you" figure (gen/queue.py), cobalt, reading her phone.
    The phone lights when a coin comes home. Figure units, feet at (30, 0)."""
    t = 't2'; g = []
    g += [leg_q(25, -88, 23, -6, 13.5, 10, '@ink2'), leg_q(35, -88, 37, -6, 13.5, 10, '@ink2')]
    for x0 in (15, 29):
        g += [f'<path d="{shoe_d(x0, 18, 7.5, 0)}" fill="#F2F4F1"/>', rect(x0, -2.4, 18, 2.4, '#7C8CC5', rx=1.2)]
    g += [P(torso(12, 48, -156, -82, 0, 14), '@cobalt', (-5, 1.2)), rect(12, -88, 36, 6, '#1C3281', rx=3)]
    g += [rect(42, -142, 10, 17, INK, rx=2.4), rect(43.6, -140.4, 6.8, 13, GREEN_L, ' class="erl-r erl-phone" data-r="phone"', rx=1.2)]
    g += [S('M35 -146 L37.5 -121 L44 -127', '@cobalt', 10.5), circ(46.5, -127.5, 4.6, MAT[t][0])]
    g += [rect(26.25, -165, 7.5, 11, NECK[t], rx=3.75), E(31, -170, 10.5, 12, '@' + t, (3, .6))]
    g += [P('M20 -170 C19 -181 26 -184 33 -183 C39 -182 42 -178 42 -173 C36 -175 30 -174 26 -168 C24 -165 22 -165 20 -167 Z', INK)]
    return ''.join(g)

# ================================================================ the stage
class Stage:
    LAYERS = ['ground', 'back', 'tb', 'wb', 'front', 'w', 'cal', 'tf']
    def __init__(self, name, W, H, R, Y0=0):
        self.name, self.W, self.H, self.R, self.Y0 = name, W, H, R, Y0
        self.L = {k: [] for k in self.LAYERS}
        self.defs = []
        self.a = {}                     # anchors, in stage units
    def put(self, layer, svg, X=0, Y=0, k=1):
        if not svg: return
        if X == 0 and Y == 0 and k == 1: self.L[layer].append(svg)
        else: self.L[layer].append(f'<g transform="translate({f(X)} {f(Y)}) scale({f(k)})">{svg}</g>')

class Place:
    """a station placed on the stage: the front-centre of its footprint at (X, Y), scaled by k"""
    def __init__(self, st, X, Y, k): self.st, self.X, self.Y, self.k = st, X, Y, k
    def put(self, layer, svg): self.st.put(layer, svg, self.X, self.Y, self.k)
    def w(self, p): return (self.X + p[0] * self.k, self.Y + p[1] * self.k)

# ================================================================ STATIONS (local units: front-centre at 0,0; up is -y)
SAFE = dict(x0=-76, x1=60, h=128, d=52, feet=8, slot=(-8, 46, 26), chute=(10, 48, -46, -10))
def safe(pl):
    x0, x1, h, d, feet = SAFE['x0'], SAFE['x1'], SAFE['h'], SAFE['d'], SAFE['feet']
    yb, yt = -feet, -feet - h
    sx, sl, sd = SAFE['slot']
    cx0, cx1, cy0, cy1 = SAFE['chute']
    pl.put('ground', cast([(x1 - 6, 0), back((x1 - 6, 0), d), back((x1 + 26, 0), d), (x1 + 26, 0)]))
    # inside the chute: dark, with its floor running back
    b = [rect(cx0, cy0, cx1 - cx0, cy1 - cy0, SIDE_INK),
         poly([(cx0, cy1), (cx1, cy1), back((cx1, cy1), 16), back((cx0, cy1), 16)], '#22302B')]
    pl.put('back', ''.join(b))
    g = []
    g.append(rect(x0 + 8, yb, 16, feet, INK) + rect(x1 - 24, yb, 16, feet, INK))
    g.append(poly([back((x1 - 12, yb), d - 4), back((x1 - 3, yb), d - 4), back((x1 - 3, 0), d - 4), back((x1 - 12, 0), d - 4)], SIDE_INK))
    g.append(poly([(x1, yt), back((x1, yt), d), back((x1, yb), d), (x1, yb)], SIDE_INK))
    g.append(poly([(x0, yt), (x1, yt), back((x1, yt), d), back((x0, yt), d)], '#3A4B44'))
    # the slot on the top face, along x, so a coin standing on its edge drops straight in
    a0, a1 = back((sx - sl / 2, yt), sd - 3), back((sx + sl / 2, yt), sd - 3)
    g.append(poly([a0, a1, back((sx + sl / 2, yt), sd + 3), back((sx - sl / 2, yt), sd + 3)], INK))
    g.append(poly([a0, a1, (a1[0] + .9, a1[1] + 1.1), (a0[0] + .9, a0[1] + 1.1)], '#55675E'))
    # the front, with a real hole where the chute is
    front = rpath(x0, yt, x1 - x0, yb - yt) + rpath(cx0, cy0, cx1 - cx0, cy1 - cy0)
    g.append(Lpath(front, INK2, INK_L, 4, 1, eo=True))
    g.append(rect(x0, yt, x1 - x0, 2, '#45574F'))
    # the door: a reveal, then the door plane
    dx0, dx1, dy0, dy1 = x0 + 9, x1 - 9, yt + 9, -56
    g.append(rect(dx0 - 1.6, dy0 - 1.6, dx1 - dx0 + 3.2, dy1 - dy0 + 3.2, INK, rx=5))
    g.append(Lrect(dx0, dy0, dx1 - dx0, dy1 - dy0, '#24342E', '#30423A', rx=4, dx=3))
    g.append(rect(x0 + 4.5, dy0 + 9, 5, 13, PAPER, rx=1.5) + rect(x0 + 4.5, dy1 - 22, 5, 13, PAPER, rx=1.5))
    # the plate, with a lamp that lights when a coin comes home
    px0, pw = dx0 + 10, 70
    g.append(rect(px0, dy0 + 8, pw, 15, GREEN_L, rx=1.5))
    g.append(text(px0 + 31, dy0 + 18.6, 'SAVINGS', 8.4, INK))
    g.append(circ(px0 + pw - 8, dy0 + 15.5, 3.6, INK) + circ(px0 + pw - 8, dy0 + 15.5, 2.4, GREEN, ' class="erl-r erl-led" data-r="led"'))
    # dial (turns) and handle wheel
    cx, cy = dx0 + 30, dy0 + 49
    g.append(circ(cx + 1.5, cy + 1.5, 19, INK))
    g.append(Lcirc(cx, cy, 18, '#C9CFC9', PAPER3))
    ticks = []
    for i in range(24):
        an = i / 24 * math.tau
        r1 = 14.8 if i % 6 else 12.6
        ticks.append(line(cx + math.cos(an) * r1, cy + math.sin(an) * r1, cx + math.cos(an) * 16.6, cy + math.sin(an) * 16.6, INK, 1 if i % 6 else 1.5))
    ticks.append(circ(cx, cy, 8.4, INK2) + rect(cx - 1, cy - 8, 2, 6, GREEN_L))
    g.append(f'<g class="erl-r erl-dial" data-r="dial">{circ(cx, cy, 17.2, "none")}{"".join(ticks)}</g>')
    hx, hy = dx1 - 24, cy
    for an in (0, 60, 120):
        r = math.radians(an)
        g.append(line(hx - math.cos(r) * 13, hy - math.sin(r) * 13, hx + math.cos(r) * 13, hy + math.sin(r) * 13, PAPER, 3.2, ' stroke-linecap="round"'))
    for an in range(0, 360, 60):
        r = math.radians(an)
        g.append(circ(hx + math.cos(r) * 13, hy + math.sin(r) * 13, 2.6, PAPER3))
    g.append(circ(hx, hy, 4.6, PAPER) + circ(hx, hy, 2, INK2))
    # the chute: a frame round the hole, a lip, and the flap that drops when a coin rolls out
    g.append(f'<path d="{rpath(cx0 - 2.4, cy0 - 2.4, cx1 - cx0 + 4.8, cy1 - cy0 + 2.4)}{rpath(cx0, cy0, cx1 - cx0, cy1 - cy0 + 1)}" fill="{INK}" fill-rule="evenodd"/>')
    g.append(poly([(cx0 - 2.4, cy1), (cx1 + 2.4, cy1), back((cx1 + 2.4, cy1), -7), back((cx0 - 2.4, cy1), -7)], '#45574F'))
    g.append(rect(cx0 - 5.9, cy1 + 1.96, cx1 - cx0 + 4.8, 2.2, SIDE_INK))
    fl = [Lrect(cx0, cy0, cx1 - cx0, cy1 - cy0, '#2C3C36', '#3A4B44', dx=3),
          rect(cx0 + 4, cy0 + 4, cx1 - cx0 - 8, 2, '#45574F'),
          rect((cx0 + cx1) / 2 - 7, cy0 + 9, 14, 3.4, PAPER, rx=1.7)]
    g.append(f'<g class="erl-r erl-flap" data-r="flap">{"".join(fl)}</g>')
    # bolts on the plinth band
    for bx in (x0 + 12, x0 + 30, x0 + 48, x0 + 66):
        g.append(circ(bx, -28, 1.8, '#3A4B44'))
    pl.put('front', ''.join(g))
    # anchors (stage units): where a coin's bottom rests
    st = pl.st
    st.a['slot'] = pl.w(back((sx, yt), sd))
    st.a['chute_in'] = pl.w(back(((cx0 + cx1) / 2, cy1), 14))
    st.a['chute_lip'] = pl.w(back(((cx0 + cx1) / 2, cy1), -4))
    st.a['safe_top'] = pl.w((0, yt))
    return pl

def stack(x, yb, n, body, light, sidec, top, ring, ridge, r=13, step=4.4):
    hs = n * step; ry = r * .36
    s = [ell(x, yb, r, ry, sidec), Lrect(x - r, yb - hs, 2 * r, hs, body, light, dx=4.5, dy=0),
         rect(x + r * .45, yb - hs, r * .55, hs, sidec, ' opacity=".55"')]
    for i in range(1, n): s.append(rect(x - r, yb - i * step - .45, 2 * r, .9, ridge))
    s.append(ell(x, yb - hs, r, ry, top) + ell(x, yb - hs, r * .7, ry * .66, ring))
    return ''.join(s)
YOU_STACK = dict(body=GREEN, light=GREEN_LIT, sidec=GREEN_SIDE, top=GREEN_L, ring='#5CB88C', ridge='#0A5440')
POOL = dict(x0=-114, x1=110, h=30, d=84, you=(-22, 30, 14), dep=10)
def pool(pl):
    x0, x1, h, d = POOL['x0'], POOL['x1'], POOL['h'], POOL['d']
    w = x1 - x0
    pl.put('ground', cast([(x1 - 6, 0), back((x1 - 6, 0), d), back((x1 + 22, 0), d), (x1 + 22, 0)]))
    g = []
    g.append(poly([(x1, -h), back((x1, -h), d), back((x1, 0), d), (x1, 0)], SIDE_INK))
    fl = -h + 10
    g.append(poly([(x0, -h), (x1, -h), back((x1, -h), d), back((x0, -h), d)], INK3))
    g.append(poly([back((x0 + 5, -h), d - 5), back((x1 - 5, -h), d - 5), back((x1 - 5, fl), d - 5), back((x0 + 5, fl), d - 5)], '#26362F'))
    g.append(poly([back((x0 + 5, -h), 5), back((x0 + 5, -h), d - 5), back((x0 + 5, fl), d - 5), back((x0 + 5, fl), 5)], INK2))
    g.append(poly([back((x0 + 5, fl), 5), back((x1 - 5, fl), 5), back((x1 - 5, fl), d - 5), back((x0 + 5, fl), d - 5)], '#1A2722'))
    yx, ydep, yn = POOL['you']
    rows = [[(-82, 62, 15), (-46, 62, 20), (-10, 62, 13), (26, 62, 18), (62, 62, 15)],
            [(-94, 32, 10), (-58, 32, 13), (yx, ydep, yn), (14, 32, 9), (50, 32, 12), (84, 32, 8)]]
    for row in rows:
        for x, dep, n in row:
            bx, by = back((x, fl), dep)
            if (x, dep) == (yx, ydep):
                g.append('<g class="erl-you">' + stack(bx, by, n, **YOU_STACK) + '</g>')
                # the coin that lands on your stack, and leaves it again
                ty = by - n * 4.4
                plus = (ell(bx, ty, 13, 13 * .36, GREEN_SIDE) + Lrect(bx - 13, ty - 4.4, 26, 4.4, GREEN, GREEN_LIT, dx=4.5, dy=0) +
                        rect(bx + 13 * .45, ty - 4.4, 13 * .55, 4.4, GREEN_SIDE, ' opacity=".55"') +
                        ell(bx, ty - 4.4, 13, 13 * .36, GREEN_L) + ell(bx, ty - 4.4, 9.1, 13 * .36 * .66, '#5CB88C'))
                g.append(f'<g class="erl-r erl-plus" data-r="plus">{plus}</g>')
                pl.st.a['you_stack'] = pl.w((bx, ty))
            else:
                g.append(stack(bx, by, n, PAPER2, PAPER3, P_SIDE, P_TOP, '#E2E6E0', '#C9CEC8'))
    pl.put('back', ''.join(g))
    f_ = [Lrect(x0, -h, w, h, INK2, INK_L, dx=4), rect(x0, -h, w, 2.2, '#45574F'),
          rect(-42, -21, 84, 14, PAPER, rx=1.5), text(0, -10.6, 'CO-OP POOL', 8.6, INK)]
    pl.put('front', ''.join(f_))
    pl.st.a['pool_rim'] = pl.w((0, -h))
    pl.st.a['pool_x'] = (x0, x1)
    return pl

def tire_side(x, yb, r=15):
    """a tire seen from the side, standing: for the rack inside the bay"""
    return (circ(x, yb - r, r, '#1C2924') + circ(x, yb - r, r * .72, '#26352F') + circ(x, yb - r, r * .45, '#5A635E') + circ(x, yb - r, r * .16, '#2A3934'))

SHOP = dict(x0=-128, x1=102, h=112, sh=30, d=60, door=(-50, -12, -64), bay=(0, 92, -88))
def shop(pl):
    x0, x1, h, sh, d = SHOP['x0'], SHOP['x1'], SHOP['h'], SHOP['sh'], SHOP['d']
    w = x1 - x0
    ddx0, ddx1, ddy0 = SHOP['door']
    bx0, bx1, by0 = SHOP['bay']
    pl.put('ground', cast([(x1 - 6, 0), back((x1 - 6, 0), d), back((x1 + 30, 0), d), (x1 + 30, 0)]))
    # inside: behind the door a dark shop floor; behind the bay the back wall, a tire rack and the lift
    b = [rect(ddx0, ddy0, ddx1 - ddx0, -ddy0, '#1A2622'),
         poly([(ddx0, 0), (ddx1, 0), back((ddx1, 0), 30), back((ddx0, 0), 30)], '#26352F'),
         rect(ddx0, ddy0 + 30, 12, 2, '#33443D'),
         rect(bx0, by0, bx1 - bx0, -by0, '#1A2622'),
         poly([(bx0, 0), (bx1, 0), back((bx1, 0), 40), back((bx0, 0), 40)], '#22302B')]
    # back wall of the bay at depth 40: a rack of new tires
    rk = back((bx0 + 6, 0), 40)
    b.append(rect(rk[0], rk[1] - 62, bx1 - bx0 - 12, 3, '#33443D'))
    b.append(rect(rk[0], rk[1] - 32, bx1 - bx0 - 12, 3, '#33443D'))
    for i in range(4):
        b.append(tire_side(rk[0] + 11 + i * 21, rk[1] - 62, 10))
        b.append(tire_side(rk[0] + 11 + i * 21, rk[1] - 32, 10))
    # a lamp in the bay
    b.append(rect(bx0 + 34, by0, 20, 3, '#45574F') + rect(bx0 + 36, by0 + 3, 16, 2, '#F0DDB0'))
    pl.put('back', ''.join(b))
    g = []
    g.append(poly([(x1, -h), back((x1, -h), d), back((x1, 0), d), (x1, 0)], P_SIDE))
    g.append(poly([(x0, -h), (x1, -h), back((x1, -h), d), back((x0, -h), d)], '#A9B1AA'))
    g.append(poly([(x1, -h - sh), back((x1, -h - sh), 5), back((x1, -h), 5), (x1, -h)], SIDE_INK))
    g.append(poly([(x0, -h - sh), (x1, -h - sh), back((x1, -h - sh), 5), back((x0, -h - sh), 5)], INK3))
    g.append(Lrect(x0, -h - sh, w, sh, INK, INK3, dx=4))
    g.append(text((x0 + x1) / 2, -h - 8.6, 'Mike&#8217;s Tire', 19, PAPER3, 'erl-t-disp'))
    # the front wall, with real holes for the door and the bay
    front = rpath(x0, -h, w, h) + rpath(ddx0, ddy0, ddx1 - ddx0, -ddy0) + rpath(bx0, by0, bx1 - bx0, -by0)
    g.append(Lpath(front, PAPER2, PAPER3, 4, 1, eo=True))
    g.append(rect(x0, -h, w, 4, GREEN))
    g.append(rect(x0, -5, ddx0 - x0, 5, P_LINE) + rect(ddx1, -5, bx0 - ddx1, 5, P_LINE) + rect(bx1, -5, x1 - bx1, 5, P_LINE))
    # shop window with the Clear Partner decal
    wx0, wx1, wy0, wy1 = x0 + 10, ddx0 - 10, -h + 22, -30
    g.append(rect(wx0 - 2, wy0 - 2, wx1 - wx0 + 4, wy1 - wy0 + 4, INK2))
    g.append(rect(wx0, wy0, wx1 - wx0, wy1 - wy0, GLASS))
    g.append(poly([(wx0 + 16, wy0), (wx0 + 30, wy0), (wx0 + 8, wy1), (wx0, wy1), (wx0, wy1 - 14)], GLASS_R))
    g.append(rect(wx0 - 5, wy1 + 2, wx1 - wx0 + 10, 3, P_LINE))
    dcx, dcy = wx1 - 14, wy0 + 14
    g.append(circ(dcx, dcy, 8.6, GREEN_L) + f'<use href="#mark" x="{f(dcx - 5.6)}" y="{f(dcy - 5.6)}" width="11.2" height="11.2" color="{INK}"/>')
    # door frame + the door (swings open on its left hinge)
    g.append(f'<path d="{rpath(ddx0 - 3, ddy0 - 3, ddx1 - ddx0 + 6, -ddy0 + 3)}{rpath(ddx0, ddy0, ddx1 - ddx0, -ddy0)}" fill="{INK2}" fill-rule="evenodd"/>')
    dr = [rect(ddx0, ddy0, ddx1 - ddx0, -ddy0, INK2), rect(ddx0 + 3.5, ddy0 + 3.5, ddx1 - ddx0 - 7, -ddy0 - 10, GLASS),
          poly([(ddx0 + 10, ddy0 + 3.5), (ddx0 + 18, ddy0 + 3.5), (ddx0 + 3.5, ddy0 + 30), (ddx0 + 3.5, ddy0 + 16)], GLASS_R),
          rect(ddx0 + 6, ddy0 + 30, ddx1 - ddx0 - 12, 3, PAPER3, rx=1.5), rect(ddx0 + 9, ddy0 + 14, ddx1 - ddx0 - 18, 6, GREEN_L, rx=1)]
    g.append(f'<g class="erl-r erl-door" data-r="door">{"".join(dr)}</g>')
    g.append(rect(ddx0 - 5, ddy0 - 9, ddx1 - ddx0 + 10, 4, INK2))
    # bay frame + the roll-up door (rolls up into its head)
    g.append(f'<path d="{rpath(bx0 - 3, by0 - 3, bx1 - bx0 + 6, -by0 + 3)}{rpath(bx0, by0, bx1 - bx0, -by0)}" fill="{INK2}" fill-rule="evenodd"/>')
    bay = [rect(bx0, by0, bx1 - bx0, -by0, PAPER)]
    for i in range(1, 11): bay.append(rect(bx0, by0 + i * (-by0) / 11 - .5, bx1 - bx0, 1, P_LINE))
    bay.append(rect(bx0, -3.2, bx1 - bx0, 3.2, '#A9B1AA') + rect((bx0 + bx1) / 2 - 7, -10, 14, 3, '#A9B1AA', rx=1.5))
    g.append(f'<g class="erl-r erl-bay" data-r="bay">{"".join(bay)}</g>')
    g.append(rect(bx0 - 3, by0 - 9, bx1 - bx0 + 6, 6, INK2))
    pl.put('front', ''.join(g))
    st = pl.st
    st.a['door'] = ((ddx0 + ddx1) / 2, ddx0, ddx1)
    st.a['door_w'] = (pl.w(((ddx0 + ddx1) / 2, 0)), pl.w((ddx0, 0))[0], pl.w((ddx1, 0))[0])
    st.a['bay_w'] = (pl.w(((bx0 + bx1) / 2, 0)), pl.w((bx0, 0))[0], pl.w((bx1, 0))[0])
    return pl

CAL = dict(x0=-70, x1=56, bh=13, bd=40, pd=18, ph=132, env=(84, 60, 42, 8))
def payday(pl, env=None):
    """the desk calendar on its stand (the top sheet flips to payday), and the pay envelope"""
    x0, x1, bh, bd, pd, ph = CAL['x0'], CAL['x1'], CAL['bh'], CAL['bd'], CAL['pd'], CAL['ph']
    g = []
    pl.put('ground', cast([(x1 - 6, 0), back((x1 - 6, 0), bd), back((x1 + 22, 0), bd), (x1 + 22, 0)]))
    px0, px1 = x0 + 10, x1 - 10
    pb = back((0, -bh), pd)[1]
    ox = DX * pd
    pt = pb - ph
    pw = px1 - px0
    L = px0 + ox
    g.append(rect(L + 6, pt - 6, pw, ph, P_SIDE))
    g.append(rect(L + 3, pt - 3, pw, ph, PAPER))
    # the payday page
    g.append(Lrect(L, pt, pw, ph, PAPER2, PAPER3, dx=4))
    g.append(rect(L, pt, pw, 28, GREEN))
    g.append(text(L + pw / 2, pt + 18.4, 'PAYDAY', 10.5, PAPER3))
    g.append(text(L + pw / 2, pt + 86, '15', 58, INK, 'erl-t-disp'))
    for i in range(7):
        cx = L + 15 + i * (pw - 30) / 6
        g.append(rect(cx - 3.2, pt + 102, 6.4, 6.4, GREEN_L if i < 5 else P_LINE, rx=1))
    g.append(rect(L + 10, pt + 116, 40, 2.4, P_LINE))
    # the stamp lands when the cycle clears
    sx, sy = L + pw - 24, pt + 104
    stp = (circ(sx + 2, sy + 2, 16, INK) + Lcirc(sx, sy, 16, GREEN_L, '#8AD6B1') +
           f'<path d="M{f(sx - 7)} {f(sy + .5)}l5 5 9-10" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>')
    # the top sheet: the day before
    sheet = [Lrect(L, pt, pw, ph, PAPER2, PAPER3, dx=4), rect(L, pt, pw, 28, INK3),
             text(L + pw / 2, pt + 18.4, 'DEC', 10.5, PAPER3), text(L + pw / 2, pt + 86, '14', 58, '#8B948F', 'erl-t-disp')]
    for i in range(7):
        cx = L + 15 + i * (pw - 30) / 6
        sheet.append(rect(cx - 3.2, pt + 102, 6.4, 6.4, GREEN_L if i < 4 else P_LINE, rx=1))
    sheet.append(rect(L + 10, pt + 116, 40, 2.4, P_LINE))
    g.append(f'<g class="erl-r erl-stamp" data-r="stamp">{stp}</g>')
    g.append(f'<g class="erl-r erl-sheet" data-r="sheet">{"".join(sheet)}</g>')
    for rx_ in (L + 22, L + pw - 22):
        g.append(rect(rx_ - 2.8, pt - 8, 5.6, 14, INK, rx=2.8))
    # the stand, in front of the page's foot
    g.append(box(x0, x1, -bh, 0, bd, INK2, INK_L, SIDE_INK, '#3A4B44', dx=4))
    g.append(poly([back((px0 - 2, -bh), pd - 3), back((px1 + 2, -bh), pd - 3), back((px1 + 2, -bh), pd + 3), back((px0 - 2, -bh), pd + 3)], INK))
    # the pay envelope, standing at the stand's right; the coin is hoisted out of its mouth
    ex, ew, eh, ed = env or CAL['env']
    exa, eya = back((ex, 0), ed)
    pl.put('ground', cast([(exa + ew - 4, eya), back((exa + ew - 4, eya), 10), back((exa + ew + 14, eya), 10), (exa + ew + 14, eya)], .12))
    env = [poly([(exa + ew, eya - eh), back((exa + ew, eya - eh), 4), back((exa + ew, eya), 4), (exa + ew, eya)], P_SIDE),
           poly([(exa, eya - eh), (exa + ew, eya - eh), back((exa + ew, eya - eh), 4), back((exa, eya - eh), 4)], '#C9CFC9'),
           Lrect(exa, eya - eh, ew, eh, PAPER2, '#FFFFFF', dx=3),
           # the back of the envelope: the two lower folds meet under the flap, so it reads as an envelope with the flap open
           f'<path d="M{f(exa + 1)} {f(eya - 1)}L{f(exa + ew / 2)} {f(eya - eh * .46)}L{f(exa + ew - 1)} {f(eya - 1)}" fill="none" '
           f'stroke="{P_LINE}" stroke-width="1.3" stroke-linejoin="round"/>',
           f'<path d="M{f(exa + 1)} {f(eya - eh + 1)}L{f(exa + ew * .34)} {f(eya - eh * .62)}M{f(exa + ew - 1)} {f(eya - eh + 1)}L{f(exa + ew * .66)} {f(eya - eh * .62)}" '
           f'fill="none" stroke="{P_LINE}" stroke-width="1.1" opacity=".7"/>']
    flap = (f'<path d="M{f(exa)} {f(eya - eh)}L{f(exa + ew / 2 - 3)} {f(eya - eh + 17)}Q{f(exa + ew / 2)} {f(eya - eh + 19.5)} {f(exa + ew / 2 + 3)} {f(eya - eh + 17)}L{f(exa + ew)} {f(eya - eh)}Z" fill="#E4E8E3" '
            f'stroke="{P_LINE}" stroke-width="1.3" stroke-linejoin="round"/>' + circ(exa + ew / 2, eya - eh + 14, 4.2, GREEN))
    g.append(''.join(env))
    g.append(f'<g class="erl-r erl-eflap" data-r="eflap">{flap}</g>')
    pl.put('cal', ''.join(g))
    st = pl.st
    st.a['env_mouth'] = pl.w((exa + ew / 2, eya - eh))
    st.a['env_x'] = (pl.w((exa, 0))[0], pl.w((exa + ew, 0))[0])
    st.a['page_x'] = (pl.w((L, 0))[0], pl.w((L + pw, 0))[0])
    st.a['cal_ground'] = pl.w((0, 0))
    st.a['page_top'] = pl.w((0, pt))[1]
    return pl

# ================================================================ the ground, the groove, the cash line
def slab(st, x0, x1, y, d0, d1, th=9, k=1):
    """a sidewalk: front-left corner of its top at back((x0, y), d0), running back to depth d1"""
    a, b, c, d_ = back((x0, y), d0), back((x1, y), d0), back((x1, y), d1), back((x0, y), d1)
    s = [poly([a, b, c, d_], WALK)]
    # joints across the walk
    n = int((x1 - x0) // (88 * k))
    for i in range(1, n + 1):
        x = x0 + i * (x1 - x0) / (n + 1)
        p, q = back((x, y), d0), back((x, y), d1)
        s.append(line(p[0], p[1], q[0], q[1], WALK_J, 1.2 * k))
    s.append(rect(a[0], a[1], b[0] - a[0], th * k, WALK_F))
    s.append(poly([b, c, (c[0], c[1] + th * k), (b[0], b[1] + th * k)], WALK_S))
    s.append(line(a[0], a[1] + .5, b[0], b[1] + .5, PAPER3, 1.2 * k))
    st.put('ground', ''.join(s))

def groove(st, xa, xb, y, k=1):
    st.put('ground', line(xa, y + 1.2 * k, xb, y + 1.2 * k, GROOVE_L, 1.4 * k, ' stroke-linecap="round"') +
                     line(xa, y, xb, y, GROOVE, 1.8 * k, ' stroke-linecap="round"'))

def pole(st, x, yb, ytop, k=1, arm=0, cap=True):
    """a slim ink post with a lit left edge; an arm reaching `arm` units to the left at the top"""
    w = 4.4 * k
    s = [Lrect(x - w / 2, ytop, w, yb - ytop, INK2, INK_L, dx=1.6 * k, dy=0)]
    s.append(rect(x - w * 1.3, yb - 3 * k, w * 2.6, 3 * k, INK))
    if arm > 0:
        s.append(rect(x - arm, ytop, arm + w / 2, 3.4 * k, INK2))
    elif arm < 0:
        s.append(rect(x - w / 2, ytop, -arm + w / 2, 3.4 * k, INK2))
    if cap: s.append(rect(x - w * .9, ytop - 3 * k, w * 1.8, 3 * k, INK))
    st.put('ground', ''.join(s))

def pulley(st, x, y, k=1):
    st.put('ground', circ(x, y, 5.4 * k, INK) + circ(x, y, 2 * k, GREEN_L))

def dock(st, x, y, k=1):
    """a trolley parked on the line, with a short hook: the coins arrive at and leave from it"""
    st.put('ground', f'<g transform="translate({f(x)} {f(y)}) scale({f(k)})"><path d="M0 2V12" stroke="{INK}" stroke-width="1.4"/>'
                     f'<rect x="-3.6" y="2.2" width="7.2" height="6.4" rx="1.4" fill="{INK}"/>{circ(0, 0, 3.8, PAPER3, f" stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}1.5{chr(34)}")}</g>')

def wire(st, p, q, k=1):
    st.put('ground', line(p[0], p[1], q[0], q[1], INK, 1.5 * k, ' stroke-linecap="round"'))

# ================================================================ the coin, the member: instances the script moves
def token_svg(R, i):
    r = R
    cr = r * .58                                     # the carry: a small + coin pinned to the front, like a badge
    s = [f'<g class="erl-tw" data-tok="{i}" style="display:none"><g class="erl-tok">',
         f'<g class="erl-hang"><path class="erl-hl" d="M0 {f(-r)}V{f(-r - 18)}" stroke="{INK}" stroke-width="1.4" fill="none"/>'
         f'<g class="erl-trol"><rect x="-3.6" y="2.2" width="7.2" height="6.4" rx="1.4" fill="{INK}"/>{circ(0, 0, 3.8, PAPER3, f" stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}1.5{chr(34)}")}</g></g>',
         circ(1.9, -1.1, r, INK),
         f'<circle class="erl-face" r="{f(r - 1)}" fill="{PAPER3}" stroke="{INK}" stroke-width="2"/>',
         f'<circle class="erl-rim" r="{f(r - 3.2)}" fill="none" stroke="{GREEN}" stroke-width="0"/>',
         f'<g class="erl-spin"><circle r="{f(r * .76)}" fill="none" stroke="{P_LINE}" stroke-width="1.1"/>'
         f'<use href="#mark" x="{f(-r * .5)}" y="{f(-r * .5)}" width="{f(r)}" height="{f(r)}" color="{INK}"/></g>',
         f'<g class="erl-cy">{circ(r * .8 + 1.6, -r * .8 - .9, cr, INK)}{circ(r * .8, -r * .8, cr, GREEN, f" stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}1.6{chr(34)}")}'
         f'<path d="M{f(r * .8 - cr * .48)} {f(-r * .8)}h{f(cr * .96)}M{f(r * .8)} {f(-r * .8 - cr * .48)}v{f(cr * .96)}" stroke="{PAPER3}" stroke-width="1.8" stroke-linecap="round"/></g>',
         '</g></g>']
    return ''.join(s)

def walker_svg(i, FS, flip=False):
    p = walker(LOOKS[i % len(LOOKS)])
    tx, ty = p['tire_c']
    sx = -FS if flip else FS
    return (f'<g class="erl-mw" data-mem="{i}" style="display:none"><g class="erl-mem">'
            f'<g transform="scale({f(sx)} {f(FS)})">'
            f'<g class="erl-legB" transform="translate(0 {p["hip"]})">{p["legB"]}</g>'
            f'<g class="erl-tire" transform="translate({tx} {ty})">{p["tire"]}</g>'
            f'{p["body"]}'
            f'<g class="erl-legF" transform="translate(0 {p["hip"]})">{p["legF"]}</g>'
            '</g></g></g>')

# ================================================================ the script
class TL:
    """one actor's timeline: segments of motion (stage units) with the layer and clip for each"""
    def __init__(self, r=0):
        self.t, self.segs, self.ev, self.p, self.rot, self.r, self.dist = 0.0, [], [], None, 0.0, r, 0.0
    def at(self, p): self.p = p; return self
    def seg(self, k, dur, to, z='tf', c='', carry=0, hang=0, tr=None, e='io', h=0, roll=False, dirx=1):
        p0 = self.p
        r0 = self.rot
        if roll:   # whole turns only, so the mark is upright whenever the coin is not rolling
            turns = (to[0] - p0[0]) / (self.r * math.tau)
            self.rot = r0 + 360 * (round(turns) if abs(turns) >= .5 else (1 if turns > 0 else -1))
        L = math.dist(p0, to)
        s = dict(a=round(self.t, 3), b=round(self.t + dur, 3), k=k, p=[round(v, 2) for v in (*p0, *to)], z=z, e=e)
        if c: s['c'] = c
        if carry: s['y'] = 1
        if hang: s['g'] = hang
        if tr: s['tr'] = [round(v, 2) for v in tr]
        if h: s['h'] = h
        if roll: s['r'] = [round(r0, 1), round(self.rot, 1)]
        else: s['r'] = [round(self.rot, 1)] * 2
        s['d'] = [round(self.dist, 1), round(L, 1)]
        if dirx != 1: s['x'] = dirx
        self.dist += L
        self.segs.append(s); self.t += dur; self.p = to
        return self
    def ev_(self, name, dt=0.0): self.ev.append([round(self.t + dt, 3), name]); return self

def coin_at(p, R): return (p[0], p[1] - R)       # a coin's centre, from the point its edge rests on

def finish(st, tok, mem, T, N, still, FS):
    st.script = dict(T=T, N=N, R=st.R, TR=round(TIRE_R * FS, 2), stride=round(180 * FS * .3, 2),
                     tok=tok.segs, mem=mem.segs, ev=sorted(tok.ev + mem.ev), still=still)
    assert tok.t <= T + 1e-6, (st.name, tok.t)

def render(st, n_tok, FS, flip_mem=False, labels=()):
    tok = ''.join(token_svg(st.R, i) for i in range(n_tok))
    mem = ''.join(walker_svg(i, FS, flip_mem) for i in range(3))
    defs = ''.join(st.defs)
    L = st.L
    svg = (f'<svg class="erl-svg" viewBox="0 {st.Y0} {st.W} {st.H}" aria-hidden="true" focusable="false"><defs>{defs}</defs>'
           f'<g class="erl-l-ground">{"".join(L["ground"])}</g><g class="erl-l-back">{"".join(L["back"])}</g>'
           f'<g class="erl-l-tb"></g><g class="erl-l-wb"></g><g class="erl-l-front">{"".join(L["front"])}</g>'
           f'<g class="erl-l-w">{mem}</g><g class="erl-l-cal">{"".join(L["cal"])}</g><g class="erl-l-tf">{tok}</g></svg>')
    li = []
    for (n, t, sub), (x, y) in zip(LABELS, labels):
        li.append(f'<li class="erl-lab" style="--x:{f(x / st.W * 100)}%;--y:{f((y - st.Y0) / st.H * 100)}%"><span class="erl-lab-t"><b>{n}</b> {t}</span>'
                  f'<span class="erl-lab-s">{sub}</span></li>')
    script = json.dumps(st.script, separators=(',', ':'))
    return (f'<div class="erl-stage erl-{st.name}" style="--ar:{st.W}/{st.H}" data-script=\'{script}\'>' + svg +
            '<ol class="erl-labs">' + ''.join(li) + '</ol></div>')

LABELS = [('01', 'Your money', 'D. Rivera &middot; $3,000.00'),
          ('02', 'The pool', 'Lent to the co-op'),
          ('03', 'A member buys', 'New tires at Mike&#8217;s Tire'),
          ('04', 'Payday', 'Their paycheck clears it')]

def carry_tag(st, xr, y, k=1):
    w, h = 66, 20
    st.put('cal', f'<g class="erl-r erl-carrytag" data-r="carrytag"><g transform="translate({f(xr - w * k)} {f(y)}) scale({f(k)})">' + rect(0, 0, w, h, PAPER3, f' stroke="{INK}" stroke-width="1.4"')
           + f'<use href="#i-plus" x="6" y="5" width="10" height="10" color="{GREEN}"/>'
           + text(w / 2 + 7, 13.8, 'CARRY', 9, INK) + '</g></g>')

def clip_above(st, cid, y, x0=-2000, x1=4000):
    st.defs.append(f'<clipPath id="{cid}"><rect x="{f(x0)}" y="-2000" width="{f(x1 - x0)}" height="{f(2000 + y)}"/></clipPath>')

# ================================================================ WIDE: 1280 x 430
def build_wide():
    _n[0] = 0; PFX[0] = 'w'
    st = Stage('wide', 1280, 404, 15, Y0=26)
    R = st.R
    GY = 318                        # front line of the safe, the pool and the shop
    LANE = 14                       # the groove runs 14 in front of them
    slab(st, 44, 1222, GY, -84, 70)
    FS = 56 / 180
    yp = back((62, GY), 4)
    st.put('ground', ell(yp[0] + 1, yp[1] - .4, 9, 1.6, SHADE, ' opacity=".12"'))
    st.put('front', f'<g transform="translate({f(yp[0] - 30 * FS)} {f(yp[1])}) scale({f(FS)})">{rivera()}</g>')
    sf = safe(Place(st, 176, GY, .82))     # nearer true scale beside the people
    pool(Place(st, 474, GY, 1))
    shop(Place(st, 806, GY, 1))
    cg = back((1094, GY), -60)      # the calendar stands nearer the kerb
    payday(Place(st, cg[0], cg[1], .84))
    lane_y = back((0, GY), -LANE)[1]
    def lane(x): return (x, lane_y)            # a point on the groove (x already on screen)
    a = st.a
    # ---- the cash line: a post behind the safe, a post with an arm at the envelope
    slot = a['slot']
    ex = a['env_mouth'][0]
    top_r = (ex, 54)
    pole(st, ex + 20, a['env_mouth'][1] + 30, top_r[1] - 2, arm=24)
    pulley(st, ex, top_r[1] + 1.6)
    lp_x = slot[0] - 30
    lp_base = back((lp_x, GY), 64)
    # the line ends at the post top, low enough that a hanging coin clears the slot by a little
    HANG = 18
    wy_slot = slot[1] - 2 * R - HANG - 22
    k_ = (wy_slot - top_r[1]) / (slot[0] - top_r[0])
    wy = lambda x: top_r[1] + k_ * (x - top_r[0])
    lp_top = (lp_x, wy(lp_x))
    pole(st, lp_x, lp_base[1], lp_top[1] - 1, cap=True)
    wire(st, top_r, lp_top)
    # a stop block on the line above the slot
    st.put('ground', rect(slot[0] - 16, wy(slot[0] - 12) - 3.5, 6, 7, INK, rx=1))
    groove(st, a['chute_lip'][0] - 18, a['door_w'][0][0] + 18, lane_y)
    dock(st, slot[0], wy(slot[0]))
    dock(st, top_r[0], top_r[1])
    clip_above(st, 'erlw-slot', slot[1])
    clip_above(st, 'erlw-env', a['env_mouth'][1], *a['env_x'])

    N = 3
    tok = TL(R)
    # 0 — hanging above the slot; let go, it drops in
    hang_c = (slot[0], wy(slot[0]) + HANG + R)
    tok.at(hang_c)
    tok.seg('l', .22, hang_c, carry=1, hang=HANG)
    tok.seg('l', .42, (slot[0], slot[1] + R + 3), c='erlw-slot', carry=1, e='in').ev_('safe-in', -.08)
    tok.seg('x', .7, coin_at(a['chute_in'], R), z='tb')
    tok.ev_('safe-out', -.25)
    tok.seg('l', .5, coin_at(a['chute_lip'], R), z='tb', e='out')
    lip = coin_at(a['chute_lip'], R)
    land = coin_at(lane(lip[0] + 18), R)
    tok.seg('a', .34, land, z='tf', e='l', h=10)
    # roll to the pool, hop over the wall, drop in front of your stack
    ys = a['you_stack']
    drop_x = ys[0]                  # the coin falls just in front of your stack
    rim = a['pool_rim'][1]
    hop0 = coin_at(lane(474 + POOL['x0'] - 46), R)
    tok.seg('l', 1.25, hop0, roll=True)
    over = (drop_x, rim - R - 30)
    tok.seg('a', .5, over, e='l', h=26)
    tok.seg('l', .36, (drop_x, rim + R + 4), z='tb', e='in').ev_('pool-in', -.12)
    tok.seg('x', .75, (drop_x, rim + R + 4), z='tb')
    tok.ev_('pool-out', -.06)
    tok.seg('l', .4, (drop_x, rim - R - 20), z='tb', e='out')
    # lent on: over the stacks, down to the groove, into Mike's
    dw, dx0, dx1 = a['door_w']
    door_lane = coin_at(lane(dw[0] - LANE * DX), R)
    tok.seg('a', .62, coin_at(lane(474 + POOL['x1'] + 60), R), e='l', h=34)
    tok.seg('l', 1.25, door_lane, roll=True).ev_('door', -.75)
    inside = (door_lane[0] + 48 * DX, door_lane[1] + 48 * DY)
    tok.seg('l', .55, inside, z='tb', e='in')
    t_in = tok.t
    # the member: out of the bay with a new tire, along the walk, behind the calendar
    mem = TL()
    bw, bx0, bx1 = a['bay_w']
    MD = -8
    m_in = back((bw[0] - 10, bw[1]), 46)
    m_out = back((bw[0] - 10, bw[1]), MD)
    px0, px1 = a['page_x']
    m_meet = (px0 + 26, m_out[1])
    m_hide = (px0 + (px1 - px0) * .6, m_out[1])
    SPEED = 66
    t_bay = t_in + .45
    mem.at(m_in)
    mem.seg('x', t_bay, m_in, z='wb')
    mem.ev_('bay', -.55)
    mem.seg('l', .85, m_out, z='wb', e='l')
    mem.seg('l', (m_meet[0] - m_out[0]) / SPEED, m_meet, z='w', e='l')
    t_pay = mem.t
    mem.seg('l', (m_hide[0] - m_meet[0]) / SPEED, m_hide, z='w', e='l')
    # payday: hoisted out of the envelope with its carry, up to the line, home along it
    em = a['env_mouth']
    in_env = (em[0], em[1] + R + 3)
    t_h = t_pay + .75
    tok.seg('x', t_h - tok.t, inside, z='tb')
    tok.ev_('payday', -.75)
    tok.ev_('eflap', -.22)
    tok.at(in_env)
    hoist_top = (em[0], top_r[1] + HANG + R)
    tok.seg('l', 1.1, hoist_top, c='erlw-env', carry=1, tr=(top_r[0], top_r[1]), e='io').ev_('carrytag', -1.0)
    tok.seg('l', .18, hoist_top, carry=1, hang=HANG)
    T = round(tok.t + 2.7, 2)
    tok.seg('l', T - tok.t, hang_c, carry=1, hang=HANG, e='io')
    mem.seg('x', T - mem.t, m_hide, z='w')
    carry_tag(st, em[0] - R - 10, a['page_top'] - 44)
    still = dict(tok=[1.85, 3.4, 5.3, t_h + .6, t_h + 2.4], mem=[t_bay + .85 + 1.2],
                 ev=[['payday', .5], ['eflap', .5], ['pool-in', .99], ['bay', .5], ['carrytag', .5]])
    finish(st, tok, mem, T, N, still=still, FS=FS)
    print('wide T', T, 't_in', round(t_in, 2), 't_pay', round(t_pay, 2))
    labels = [(170 - 8, 372), (474 - 2, 372), (806 - 13, 372), (cg[0] + 10, 372)]
    return render(st, 5, FS, labels=labels)

wide = build_wide()

# ================================================================ TALL: 360 x 430, two sidewalks
def build_tall():
    _n[0] = 0; PFX[0] = 't'
    st = Stage('tall', 360, 432, 10, Y0=8)
    R, K = st.R, .56
    GY1, GY2 = 166, 340
    LANE = 14 * K
    a = st.a
    slab(st, 58, 340, GY1, -34, 44, 6, K)
    slab(st, 30, 340, GY2, -52, 40, 6, K)
    safe(Place(st, 116, GY1, K * .84))
    pool(Place(st, 256, GY1, K))
    shop(Place(st, 248, GY2, K))
    cg = back((112, GY2), -40)
    ENV = (-156, 60, 42, 8)
    payday(Place(st, cg[0], cg[1], K), env=ENV)
    lane1 = back((0, GY1), -LANE)[1]
    lane2 = back((0, GY2), -LANE)[1]
    slot = a['slot']
    em = a['env_mouth']
    HANG = 11
    # the hoist up the left edge, and a short run of line to the safe
    top = (em[0], 30)
    pole(st, em[0] - R - 7, em[1] + 14, top[1] - 1, K, arm=-(R + 7))
    pulley(st, top[0], top[1] + 1, K)
    wy_slot = slot[1] - 2 * R - HANG - 14
    end = (slot[0] + 16, wy_slot + (wy_slot - top[1]) / (slot[0] - top[0]) * 16)
    k_ = (end[1] - top[1]) / (end[0] - top[0])
    wy = lambda x: top[1] + k_ * (x - top[0])
    pole(st, end[0], back((end[0], GY1), 40)[1], end[1] - 1, K)
    wire(st, top, end, K)
    # the drop rail down the right, from the top walk to the lower one
    RX = 346
    st.put('ground', line(RX + R + 3, lane1 - 2 * R - 4, RX + R + 3, lane2 + 1, INK, 1.2) +
                     rect(RX + R + 1, lane1 - 2 * R - 6, 5, 3, INK) + rect(RX + R + 1, lane2 - 2, 5, 3, INK))
    groove(st, a['chute_lip'][0] - 10, 256 + POOL['x0'] * K - 6, lane1, K)
    groove(st, a['bay_w'][0][0] - 10, RX + 4, lane2, K)
    groove(st, a['door_w'][0][0] - 20, a['page_x'][1] + 30, lane2, K)
    dock(st, slot[0], wy(slot[0]))
    dock(st, top[0], top[1])
    clip_above(st, 'erlt-slot', slot[1])
    clip_above(st, 'erlt-env', em[1], *a['env_x'])

    N = 3
    tok = TL(R)
    hang_c = (slot[0], wy(slot[0]) + HANG + R)
    tok.at(hang_c)
    tok.seg('l', .22, hang_c, carry=1, hang=HANG)
    tok.seg('l', .4, (slot[0], slot[1] + R + 3), c='erlt-slot', carry=1, e='in').ev_('safe-in', -.08)
    tok.seg('x', .7, coin_at(a['chute_in'], R), z='tb')
    tok.ev_('safe-out', -.25)
    tok.seg('l', .5, coin_at(a['chute_lip'], R), z='tb', e='out')
    lip = coin_at(a['chute_lip'], R)
    tok.seg('a', .3, coin_at((lip[0] + 10, lane1), R), z='tf', e='l', h=6)
    ys = a['you_stack']
    rim = a['pool_rim'][1]
    tok.seg('l', .75, coin_at((256 + POOL['x0'] * K - 22, lane1), R), roll=True)
    tok.seg('a', .46, (ys[0], rim - R - 18), e='l', h=16)
    tok.seg('l', .34, (ys[0], rim + R + 3), z='tb', e='in').ev_('pool-in', -.12)
    tok.seg('x', .75, (ys[0], rim + R + 3), z='tb')
    tok.ev_('pool-out', -.06)
    tok.seg('l', .4, (ys[0], rim - R - 12), z='tb', e='out')
    tok.seg('a', .62, coin_at((RX, lane1), R), e='l', h=22)
    tok.seg('l', .55, coin_at((RX, lane2), R), e='in')
    bw = a['bay_w'][0]
    bay_lane = coin_at((bw[0] + 14 - LANE * DX, lane2), R)
    tok.seg('l', .85, bay_lane, roll=True).ev_('bay', -1.1)
    inside = (bay_lane[0] + 40 * DX, bay_lane[1] + 40 * DY)
    tok.seg('l', .5, inside, z='tb', e='in')
    t_in = tok.t
    # the member walks out of the shop door, left along the walk, behind the calendar
    FS = 56 * K / 180
    mem = TL()
    dw = a['door_w'][0]
    m_in = back(dw, 34 * K)
    m_out = back(dw, -5 * K)
    px0, px1 = a['page_x']
    m_meet = (px1 - 14, m_out[1])
    m_hide = (px0 + (px1 - px0) * .45, m_out[1])
    SPEED = 40
    t_door = t_in + .5
    mem.at(m_in)
    mem.seg('x', t_door, m_in, z='wb')
    mem.ev_('door', -.35)
    mem.seg('l', .7, m_out, z='wb', e='l')
    mem.seg('l', abs(m_meet[0] - m_out[0]) / SPEED, m_meet, z='w', e='l')
    t_pay = mem.t
    mem.seg('l', abs(m_hide[0] - m_meet[0]) / SPEED, m_hide, z='w', e='l')
    t_h = t_pay + .7
    tok.seg('x', t_h - tok.t, inside, z='tb')
    tok.ev_('payday', -.7)
    tok.ev_('eflap', -.22)
    tok.at((em[0], em[1] + R + 3))
    hoist_top = (em[0], top[1] + HANG + R)
    tok.seg('l', 1.7, hoist_top, c='erlt-env', carry=1, tr=top, e='io').ev_('carrytag', -1.5)
    tok.seg('l', .16, hoist_top, carry=1, hang=HANG)
    T = round(tok.t + 1.3, 2)
    tok.seg('l', T - tok.t, hang_c, carry=1, hang=HANG, e='io')
    mem.seg('x', T - mem.t, m_hide, z='w')
    still = dict(tok=[1.85, 3.3, 5.6, t_h + 1.25, T - .55], mem=[t_door + .7 + 1.2],
                 ev=[['payday', .5], ['eflap', .5], ['pool-in', .99], ['door', .4], ['bay', .5]])
    finish(st, tok, mem, T, N, still=still, FS=FS)
    print('tall T', T, 't_in', round(t_in, 2), 't_pay', round(t_pay, 2))
    labels = [(112, GY1 + 24), (258, GY1 + 24), (254, GY2 + 34), (cg[0] - 4, GY2 + 34)]
    return render(st, 5, FS, flip_mem=True, labels=labels)

tall = build_tall()

markup = ('<figure class="erl" data-loop aria-label="The loop: your money goes into the pool, cover a member&#8217;s purchase at a Clear Partner, '
          'clear on their payday and come back to you with the carry they paid.">' + wide + tall + '</figure>')

p = os.path.join(ROOT, 'sections', 'er-hero.html')
html = open(p).read()
block = '<!-- @gen:loop (gen/loop.py) -->' + markup + '<!-- /@gen:loop -->'
html = re.sub(r'<!-- @gen:loop.*?<!-- /@gen:loop -->', lambda m: block, html, flags=re.S)
open(p, 'w').write(html)
print('ok', len(markup))
