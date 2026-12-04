#!/usr/bin/env python3
"""Safety hero art: "the block" — one member's money, as one street.

   python3 gen/places.py

One continuous sidewalk slab in the house camera (gen/loop.py, gen/home.py: one oblique camera, depth d
is drawn as (+0.5d, -0.28d); flat planes, a lighter plane down the lit left edge, solid shade planes and
flat cast shadows to the right; no gradients, filters, blur or glow). The section is ink, so the block is
its own light ground. Four neighbours share it, each where that part of D. Rivera's money sits:

  the bank        Spendable $1,240.00, held at partner banks: a small classical branch, set back on its plaza.
  her home        Savings $3,000.00, yours (USDC 1:1): her bungalow, the front wall cut away so you see her
                  inside, her hand on her own safe. The focal point: the largest place, the green sign.
  the co-op       Earn $500.00, lent to members: the Clear Co-op's walk-up window; her stack (green) in the
                  pool on the counter, a member taking the coin lent to them.
  the lot         Points 4,812 of 15,000: her future house, framed to a third of its height, the rest drawn
                  as a blueprint.

Each place carries its sign on a post: a plate (mono kicker, the amount, what backs it), planted behind the
building. A green line set in the sidewalk runs from her front door to each of the other three.

Two compositions of the same block: .sfp-wide (one street, desktop) and .sfp-tall (two rows, phone and tablet).
Text on the plates is sized per composition so it never draws below 12px.

Writes the markup between the @gen:places markers in site/sections/sf-hero.html."""
import os, re, math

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
def pline(p, stroke, w, extra=''):
    return '<path d="M%s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (pts(p), stroke, f(w), extra)
def text(x, y, s, size, fill, cls='sfp-t-mono', anchor='middle', extra=''):
    return f'<text class="sfp-t {cls}" x="{f(x)}" y="{f(y)}" text-anchor="{anchor}" font-size="{f(size)}" fill="{fill}"{extra}>{s}</text>'
def G(inner, x=0, y=0, k=1, cls='', extra=''):
    c = f' class="{cls}"' if cls else ''
    t = '' if (x, y, k) == (0, 0, 1) else f' transform="translate({f(x)} {f(y)})' + (f' scale({f(k)})"' if k != 1 else '"')
    return f'<g{c}{t}{extra}>{inner}</g>'

_n = [0]
PFX = ['w']
def uid(): _n[0] += 1; return 'sfp%s%d' % (PFX[0], _n[0])
def lit(shape, base, light, dx=3, dy=1):
    c = uid()
    return (f'<clipPath id="{c}">{shape}/></clipPath><g clip-path="url(#{c})">{shape} fill="{light}"/>'
            f'{shape} fill="{base}" transform="translate({f(dx)} {f(dy)})"/></g>')
def Lrect(x, y, w, h, base, light, rx=0, dx=3, dy=1):
    r = ' rx="%s"' % f(rx) if rx else ''
    return lit(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"{r}', base, light, dx, dy)
def Lpath(d, base, light, dx=3, dy=1): return lit(f'<path d="{d}"', base, light, dx, dy)
def Lpoly(p, base, light, dx=3, dy=1): return Lpath('M%sZ' % pts(p), base, light, dx, dy)
def Lcirc(x, y, r, base, light, dx=2.4, dy=.8): return lit(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"', base, light, dx, dy)
def Lell(x, y, rx, ry, base, light, dx=2.4, dy=.6): return lit(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}"', base, light, dx, dy)

# ---------------------------------------------------------------- palette (the house palette, on ink)
INK, INK2, INK3, INK_L, SIDE_INK = '#16211D', '#1E2C27', '#2A3934', '#33443D', '#0F1714'
PAPER, PAPER2, PAPER3 = '#DFE3DE', '#E9ECE7', '#F2F4F1'
P_SIDE, P_TOP, P_LINE = '#BFC6BF', '#F7F8F6', '#C5CAC5'
GREEN, GREEN_L, GREEN_LIT, GREEN_SIDE = '#0E6B4E', '#6FCB9F', '#1A8061', '#0A5440'
GLASS, GLASS_R = '#2F3D44', '#43555E'
SHADE = '#16211D'
WALK, WALK_J, WALK_F, WALK_S = '#E6EAE5', '#D3D9D2', '#C4CCC4', '#AEB8AF'
STONE, STONE_L, STONE_S, STONE_T = '#D6DBD5', '#E6EAE5', '#AEB6AF', '#C9CFC9'     # the bank's wall, in the portico's shade
COL, COL_L, COL_S = '#ECEFEA', '#F7F8F6', '#C9CFC9'                                # its columns
WOOD, WOOD_J, WOOD_F, WOOD_S = '#D9CDB6', '#C8BB9F', '#B9AA8B', '#A3957A'           # the floor at home: pale oak
WALL, WALL_L, WALL_IN = '#E9ECE7', '#F2F4F1', '#C9CFC9'
LAWN, LAWN_J, LAWN_F, LAWN_S = '#8CCDA7', '#7DBF98', '#5FA27B', '#4E8B68'
SAGE, SAGE_S, SAGE_LAP, SAGE_LAP_S, SAGE_IN = '#5E8072', '#3F5B55', '#557869', '#38524C', '#2B403B'
BP = GREEN_L                                                                         # blueprint line

def cast(p, op=.13): return poly(p, SHADE, ' opacity="%s"' % op)
def blk(x0, x1, ytop, ybase, d0, d1, front, front_l, side, top, dx=3, front_svg=True):
    """a box: its front face at depth d0, back at d1; side (right), top, then the lit front"""
    a, b = back((x1, ytop), d0), back((x1, ybase), d0)
    s = [poly([a, back((x1, ytop), d1), back((x1, ybase), d1), b], side),
         poly([back((x0, ytop), d0), a, back((x1, ytop), d1), back((x0, ytop), d1)], top)]
    if front_svg:
        o = back((x0, ytop), d0)
        s.append(Lrect(o[0], o[1], x1 - x0, ybase - ytop, front, front_l, dx=dx))
    return ''.join(s)

# ---------------------------------------------------------------- people (the house figures, gen/loop.py)
MAT = {'ink': ('#1C2924', '#33443D'), 'ink2': ('#26352F', '#3E4F47'), 'grey': ('#5A635E', '#7B847F'),
       'light': ('#A4ACA7', '#C8CEC8'), 'paper': ('#D9DED7', '#F3F5F1'), 'green': ('#0E6A4D', '#1A8962'),
       'amberl': ('#D3A14F', '#EAC784'), 'cobalt': ('#22409F', '#3A5CC9'), 'cobaltl': ('#6676B5', '#8C9AD0'),
       'denim': ('#2E4378', '#445C98'),
       't1': ('#D3A257', '#E8C07A'), 't2': ('#A9732F', '#C68E48'), 't3': ('#83531A', '#A16A2A'), 't4': ('#5C3A10', '#7D5221')}
SLEEVE = {'ink': '#131E1A', 'ink2': '#1C2A24', 'grey': '#4B544F', 'light': '#939B96', 'paper': '#C6CCC5',
          'green': '#0A5A42', 'cobalt': '#1B3587', 'cobaltl': '#5565A6', 'amberl': '#B98A3E', 'denim': '#26386A'}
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
def shoe_d(x0, l, h, y):
    return (f'M{f(x0)} {f(y)} V{f(y-h+2.5)} Q{f(x0)} {f(y-h)} {f(x0+2.5)} {f(y-h)} H{f(x0+l-h*1.1)} '
            f'C{f(x0+l-h*.3)} {f(y-h)} {f(x0+l)} {f(y-h*.55)} {f(x0+l)} {f(y)} Z')
def leg_q(hx, hy, ax, ay, wt, wb, fill):
    return P(f'M{f(hx-wt/2)} {f(hy+wt/2)} A{f(wt/2)} {f(wt/2)} 0 0 1 {f(hx+wt/2)} {f(hy+wt/2)} L{f(ax+wb/2)} {f(ay)} L{f(ax-wb/2)} {f(ay)} Z', fill, (2.6, 0))

HAIR = {
    'rivera': 'M20 -170 C19 -181 26 -184 33 -183 C39 -182 42 -178 42 -173 C36 -175 30 -174 26 -168 C24 -165 22 -165 20 -167 Z',
    'short': 'M20 -172 C19 -184 27 -188 33 -188 C40 -188 43 -182 43 -176 C37 -179 31 -178 28 -172 L26 -163 C22 -163 20 -167 20 -172 Z',
    'bun': 'M19.5 -173 C18 -185 26 -189 33 -188 C40 -187 43 -182 43 -177 C36 -179 30 -177 27 -171 C25 -166 21 -166 19.5 -173 Z',
}
COIN_R = 7.5
def coin(x, y, r=COIN_R):
    """a Clear coin, face on: paper face, ink rim, the mark"""
    return (circ(x + 1.2, y + .8, r, INK) + circ(x, y, r - .6, PAPER3, f' stroke="{INK}" stroke-width="1.4"') +
            f'<use href="#mark" x="{f(x - r * .5)}" y="{f(y - r * .5)}" width="{f(r)}" height="{f(r)}" color="{INK}"/>')

def person(shirt, pants, tone, hair, arm='down', reach=None, shoes=('#F2F4F1', '#7C8CC5'), hold=False):
    """a standing figure facing right. Figure units: 180 tall, feet centred at x = 30.
    arm: 'down' | 'phone' | 'reach' (near hand to `reach`) | 'hold' (a coin held in front of the chest)"""
    g = []
    g += [leg_q(25, -88, 23, -6, 13.5, 10, '@' + pants), leg_q(35, -88, 37, -6, 13.5, 10, '@' + pants)]
    for x0 in (15, 29):
        g += [f'<path d="{shoe_d(x0, 18, 7.5, 0)}" fill="{shoes[0]}"/>', rect(x0, -2.4, 18, 2.4, shoes[1], rx=1.2)]
    if arm in ('reach', 'hold'):
        g.append(S('M24 -146 Q19 -120 22 -98', '@' + shirt, 10))           # the far arm, hanging behind
    g += [P(torso(12, 48, -156, -82, 0, 14), '@' + shirt, (-5, 1.2)), rect(12, -88, 36, 6, SLEEVE.get(pants, MAT[pants][0]), rx=3)]
    hand = MAT[tone][0]
    if arm == 'phone':
        g += [rect(42, -142, 10, 17, INK, rx=2.4), rect(43.6, -140.4, 6.8, 13, GREEN_L, rx=1.2)]
        g += [S('M35 -146 L37.5 -121 L44 -127', '@' + shirt, 10.5), circ(46.5, -127.5, 4.6, hand)]
    elif arm == 'reach':
        hx, hy = reach
        ex, ey = 39 + (hx - 39) * .22, -121 + (hy + 121) * .2
        g += [S(f'M35 -146 L{f(ex)} {f(ey)} L{f(hx)} {f(hy)}', '@' + shirt, 10.5), circ(hx + 1.5, hy, 4.8, hand)]
    elif arm == 'hold':
        g += [S('M35 -146 L38 -117 L53 -111', '@' + shirt, 10.5)]
        if hold: g.append(G(coin(0, 0, 19), 61, -121))
        g.append(circ(55, -110, 4.8, hand))
    else:
        g += [S('M35 -146 Q39 -120 37 -98', '@' + shirt, 10.5), circ(37.5, -95, 4.6, hand)]
    g += [rect(26.25, -165, 7.5, 11, NECK[tone], rx=3.75), E(31, -170, 10.5, 12, '@' + tone, (3, .6))]
    if hair == 'bun': g.append(circ(18, -180, 6.4, INK))
    g.append(P(HAIR[hair], INK if hair != 'short' else '#5C3A10'))
    return ''.join(g)

FS = 72 / 180
def place_fig(svg, x, y, flip=False):
    """feet centre at (x, y) on the stage"""
    if flip:
        return f'<g transform="translate({f(x + 30 * FS)} {f(y)}) scale({f(-FS)} {f(FS)})">{svg}</g>'
    return f'<g transform="translate({f(x - 30 * FS)} {f(y)}) scale({f(FS)})">{svg}</g>'
# ================================================================ the bank (drawn at person 72; placed at k = .76)
def bank():
    D = 50
    TOP, ENT, PED = -120, 22, 24             # top of the wall, entablature height, pediment rise
    EB = TOP - ENT                           # top of the entablature
    g = []
    # cast shadow off the right side
    g.append(cast([(94, 0), back((94, 0), D + 3), back((116, 0), D + 3), (116, 0)]))
    # podium
    g.append(blk(-94, 94, -10, 0, -3, D + 3, STONE_T, STONE_L, STONE_S, '#D3D9D2'))
    g.append(rect(-94 - 1.5, -10 + .84, 188, 1.4, STONE_L))
    # the body (the wall behind the columns)
    g.append(blk(-86, 86, TOP, -10, 0, D, STONE, STONE_L, STONE_S, STONE_T, front_svg=False))
    # entablature side, roof planes
    g.append(poly([back((92, EB), -3), back((92, EB), D + 3), back((92, TOP), D + 3), back((92, TOP), -3)], STONE_S))
    Lp, Pp, Rp = back((-97, EB), -3), back((0, EB - PED), -3), back((97, EB), -3)
    L2, P2, R2 = back(Lp, D + 6), back(Pp, D + 6), back(Rp, D + 6)
    g.append(poly([Lp, Pp, P2, L2], '#D3D9D2'))                         # the lit slope
    g.append(poly([Pp, Rp, R2, P2], '#A9B1AA'))                         # the far slope
    for i in range(1, 7):                                               # standing seams on the far slope
        q = (Pp[0] + (Rp[0] - Pp[0]) * i / 7, Pp[1] + (Rp[1] - Pp[1]) * i / 7)
        b2 = back(q, D + 6)
        g.append(line(q[0], q[1], b2[0], b2[1], '#9AA39C', .8))
    g.append(line(Pp[0], Pp[1], P2[0], P2[1], '#E6EAE5', 1.3))          # ridge
    # the front wall
    g.append(Lrect(-86, TOP, 172, -10 - TOP, STONE, STONE_L, dx=3))
    # door: double doors under a transom, in the centre bay (86 tall with its transom: a door at true scale)
    dx0, dx1, dtop = -14, 14, -86
    g.append(rect(dx0 - 3, dtop - 14, dx1 - dx0 + 6, -10 - dtop + 14, '#A9B1AA'))
    g.append(rect(dx0, dtop - 11, dx1 - dx0, 8.5, GLASS))
    g.append(poly([(dx0 + 4, dtop - 11), (dx0 + 9, dtop - 11), (dx0 + 4, dtop - 2.5), (dx0, dtop - 2.5), (dx0, dtop - 5)], GLASS_R))
    for xx in (-5, 5): g.append(rect(xx - .5, dtop - 11, 1, 8.5, '#A9B1AA'))
    g.append(Lrect(dx0, dtop, dx1 - dx0, -10 - dtop, INK2, INK_L, dx=2.4))
    g.append(rect(-.6, dtop, 1.2, -10 - dtop, INK))
    for xx in (dx0 + 3, 3):
        g.append(rect(xx, dtop + 5, 8, 28, GLASS) + poly([(xx + 2, dtop + 5), (xx + 5, dtop + 5), (xx, dtop + 15), (xx, dtop + 10)], GLASS_R))
        g.append(rect(xx, dtop + 40, 8, 30, '#26352F'))
    g.append(rect(-4, dtop + 37, 2.6, 7, '#C9A35E', rx=1) + rect(1.4, dtop + 37, 2.6, 7, '#C9A35E', rx=1))
    # tall windows in the outer bays
    for wx in (-46, 46):
        x0, y0, ww, hh = wx - 10, -86, 20, 54
        g.append(rect(x0 - 2.4, y0 - 2.4, ww + 4.8, hh + 4.8, '#A9B1AA'))
        g.append(rect(x0, y0, ww, hh, GLASS))
        g.append(poly([(x0 + 4, y0), (x0 + 10, y0), (x0, y0 + 26), (x0, y0 + 13)], GLASS_R))
        g.append(rect(wx - .6, y0, 1.2, hh, '#A9B1AA') + rect(x0, y0 + 19, ww, 1.2, '#A9B1AA'))
        g.append(rect(x0 - 5, y0 + hh + 2.4, ww + 10, 3, COL) + rect(x0 - 5, y0 + hh + 5.4, ww + 10, 1, SHADE, ' opacity=".18"'))
        g.append(rect(x0 - 4, y0 - 9, ww + 8, 4, COL) + rect(x0 - 4, y0 - 5, ww + 8, 1, SHADE, ' opacity=".18"'))
    # four engaged columns with bases and capitals; each throws a thin shade on the wall to its right
    for cx in (-68, -24, 24, 68):
        x0, x1 = cx - 6.5, cx + 6.5
        sh = TOP + 8
        g.append(rect(x1, sh, 3.2, -14 - sh, SHADE, ' opacity=".14"'))
        g.append(Lrect(x0, sh, 13, -14 - sh, COL, COL_L, dx=3.4))
        g.append(rect(x1 - 3, sh, 3, -14 - sh, COL_S))
        for fx in (x0 + 5.5, x0 + 8.5): g.append(rect(fx, sh + 4, .8, -14 - sh - 8, '#D9DED7'))
        g.append(Lrect(x0 - 2.5, -15, 18, 5, COL, COL_L, dx=2) + rect(x0 - 2.5, -15, 18, 1, COL_S))
        g.append(Lrect(x0 - 2, TOP + 4, 17, 4, COL, COL_L, dx=2) + Lrect(x0 - 3.5, TOP, 20, 4, COL, COL_L, dx=2))
    # entablature: architrave, frieze with BANK, cornice
    o = back((-92, EB), -3)
    g.append(Lrect(o[0], o[1], 184, ENT, COL, COL_L, dx=4))
    g.append(rect(o[0], o[1] + ENT - 8, 184, 1.2, COL_S) + rect(o[0], o[1] + ENT - 1.4, 184, 1.4, COL_S))
    g.append(text(o[0] + 92, o[1] + 11.4, 'BANK', 9.2, INK3, extra=' letter-spacing="4"'))
    c0 = back((-96, EB - 3), -5)
    g.append(rect(c0[0], c0[1], 192, 3.2, COL_L) + rect(c0[0], c0[1] + 3.2, 192, 1, COL_S))
    # pediment: the gable front, its tympanum (a plain round window), the raking cornice
    g.append(poly([Lp, Pp, Rp], COL))
    ti = [(Lp[0] + 16, Lp[1] - 3), (Pp[0], Pp[1] + 7), (Rp[0] - 16, Rp[1] - 3)]
    g.append(poly(ti, STONE))
    g.append(pline([(Lp[0] - 1, Lp[1] + .3), Pp, (Rp[0] + 1, Rp[1] + .3)], COL_L, 2.4, ' stroke-linejoin="round"'))
    g.append(circ(Pp[0], Pp[1] + 13.5, 5, '#A9B1AA') + circ(Pp[0], Pp[1] + 13.5, 3.6, GLASS))
    # steps up to the door
    for i, (hw, d0) in enumerate(((40, -18), (34, -12), (28, -6))):
        g.append(blk(-hw, hw, -3.4 * (i + 1), -3.4 * i, d0, -3, STONE_T, STONE_L, STONE_S, '#DDE2DC'))
    return ''.join(g)
# ================================================================ her safe (drawn at person 72)
def home_safe(lamp_on=True):
    """a home safe, front-centre at (0,0): 30 wide, 35 tall, 22 deep, on short feet (about 0.8 m)"""
    x0, x1, h, d, feet = -15, 15, 32, 22, 2.6
    yb, yt = -feet, -feet - h
    g = [cast([(x1 - 2, 0), back((x1 - 2, 0), d), back((x1 + 11, 0), d), (x1 + 11, 0)], .16)]
    g.append(rect(x0 + 2.5, yb, 5, feet, INK) + rect(x1 - 7.5, yb, 5, feet, INK))
    g.append(poly([(x1, yt), back((x1, yt), d), back((x1, yb), d), (x1, yb)], SIDE_INK))
    g.append(poly([(x0, yt), (x1, yt), back((x1, yt), d), back((x0, yt), d)], '#3A4B44'))
    g.append(Lrect(x0, yt, x1 - x0, h, INK2, INK_L, dx=2.2))
    g.append(rect(x0, yt, x1 - x0, 1.1, '#45574F'))
    dx0, dx1, dy0, dy1 = x0 + 3, x1 - 3, yt + 3, yb - 3
    g.append(rect(dx0 - .8, dy0 - .8, dx1 - dx0 + 1.6, dy1 - dy0 + 1.6, INK, rx=1.8))
    g.append(Lrect(dx0, dy0, dx1 - dx0, dy1 - dy0, '#24342E', '#30423A', rx=1.4, dx=1.8))
    g.append(rect(x0 + 1, dy0 + 3, 1.8, 5, PAPER, rx=.7) + rect(x0 + 1, dy1 - 8, 1.8, 5, PAPER, rx=.7))
    # the plate and its lamp
    g.append(rect(dx0 + 2.5, dy0 + 2.5, 13, 4.2, GREEN_L, rx=.7) + rect(dx0 + 4.2, dy0 + 4.1, 7, 1, GREEN, rx=.5))
    g.append(circ(dx1 - 3.4, dy0 + 4.6, 1.9, INK) +
             circ(dx1 - 3.4, dy0 + 4.6, 1.2, GREEN_L if lamp_on else GREEN, ' class="sfp-led"'))
    # dial and handle
    cx, cy = dx0 + 8, dy0 + 16.5
    g.append(circ(cx + .7, cy + .7, 6.2, INK))
    g.append(Lcirc(cx, cy, 5.9, '#C9CFC9', PAPER3, 1.2, .4))
    t = [circ(cx, cy, 5.6, 'none')]
    for i in range(12):
        an = i / 12 * math.tau
        r1 = 4.3 if i % 3 else 3.6
        t.append(line(cx + math.cos(an) * r1, cy + math.sin(an) * r1, cx + math.cos(an) * 5.3, cy + math.sin(an) * 5.3, INK, .6))
    t.append(circ(cx, cy, 2.6, INK2) + rect(cx - .45, cy - 2.6, .9, 2, GREEN_L))
    g.append(f'<g class="sfp-dial">{"".join(t)}</g>')
    hx, hy = dx1 - 5.4, cy
    for an in (0, 60, 120):
        r = math.radians(an)
        g.append(line(hx - math.cos(r) * 3.8, hy - math.sin(r) * 3.8, hx + math.cos(r) * 3.8, hy + math.sin(r) * 3.8, PAPER, 1.2, ' stroke-linecap="round"'))
    g.append(circ(hx, hy, 1.5, PAPER) + circ(hx, hy, .7, INK2))
    return ''.join(g), yt
# ================================================================ coin stacks
def stack(x, yb, n, body, light, sidec, top, ring, ridge, r=COIN_R, step=2.6):
    hs = n * step; ry = r * .36
    s = [ell(x, yb, r, ry, sidec), Lrect(x - r, yb - hs, 2 * r, hs, body, light, dx=2.6, dy=0),
         rect(x + r * .45, yb - hs, r * .55, hs, sidec, ' opacity=".55"')]
    for i in range(1, n): s.append(rect(x - r, yb - i * step - .3, 2 * r, .6, ridge))
    s.append(ell(x, yb - hs, r, ry, top) + ell(x, yb - hs, r * .66, ry * .62, ring))
    return ''.join(s)
YOU = dict(body=GREEN, light=GREEN_LIT, sidec=GREEN_SIDE, top=GREEN_L, ring='#5CB88C', ridge='#0A5440')
THEM = dict(body=PAPER2, light=PAPER3, sidec=P_SIDE, top=P_TOP, ring='#E2E6E0', ridge='#C9CEC8')

# ================================================================ scale and street
PH = 50                      # a person, in world units (a door is ~62, a storey ~84)
FSW = PH / 180
def fig(svg, x, y, flip=False, k=FSW):
    """a house figure (180 tall, feet centred at x = 30) with its feet at (x, y)"""
    if flip:
        return f'<g transform="translate({f(x + 30 * k)} {f(y)}) scale({f(-k)} {f(k)})">{svg}</g>'
    return f'<g transform="translate({f(x - 30 * k)} {f(y)}) scale({f(k)})">{svg}</g>'
def foot_cast(x, y, w=16, d=7, op=.13):
    return cast([(x - w * .35, y), back((x - w * .35, y), d), back((x + w * .65, y), d), (x + w * .65, y)], op)

SW = 46                      # sidewalk: from the kerb (depth -SW) to the lots (depth 0)
LD = 150                     # the lots run back to depth LD
SLAB_T = 13                  # the slab's front face
LANE = -21                   # her line runs along the walk at this depth

TILE, TILE_SH, TILE_LINE, TILE_LIT = '#A35F45', '#7E4533', '#8C4F3A', '#B8735A'
STUCCO, STUCCO_S, STUCCO_CUT = '#E8E1D3', '#C4BBA8', '#3B4A43'
CUT = '#2A3934'              # the section colour where a wall has been cut away
DIRT, DIRT_J = '#CDBE9E', '#BCAC89'
PLAZA, PLAZA_J = '#EEF0EC', '#D7DCD5'
STUD, STUD_L, STUD_S = '#C9A06A', '#E3C08C', '#A98250'
POST, POST_L = '#A9B1AA', '#D3D9D2'

# ================================================================ a row: one slab, its places, drawn in world units
class Row:
    """world units; depth 0 at the back of the sidewalk. Placed on the stage at (X0, Y0) scaled by k."""
    def __init__(self, x0, x1, X0, Y0, k):
        self.x0, self.x1, self.X0, self.Y0, self.k = x0, x1, X0, Y0, k
        self.L = {'ground': [], 'b': [], 'front': []}
        self.posts = []          # (world base point, plate key)
        self.anch = {}
    def put(self, layer, svg, ox=0, oy=0):
        if not svg: return
        self.L[layer].append(svg if (ox, oy) == (0, 0) else f'<g transform="translate({f(ox)} {f(oy)})">{svg}</g>')
    def st(self, p): return (self.X0 + p[0] * self.k, self.Y0 + p[1] * self.k)
    def svg(self):
        inner = ''.join(''.join(self.L[k]) for k in ('ground', 'b', 'front'))
        return f'<g transform="translate({f(self.X0)} {f(self.Y0)}) scale({f(self.k)})">{inner}</g>'

def slab(row, lots, cut_left=False, cut_right=False):
    """the block: the sidewalk across the front, the lots behind it (each its own ground), one kerb face"""
    x0, x1 = row.x0, row.x1
    a, b = back((x0, 0), -SW), back((x1, 0), -SW)
    c, d_ = back((x1, 0), LD), back((x0, 0), LD)
    s = [poly([a, b, c, d_], WALK)]
    # the lots' grounds: parallelograms from depth 6 to LD
    for (la, lb, kind) in lots:
        q = [back((la, 0), 0), back((lb, 0), 0), back((lb, 0), LD), back((la, 0), LD)]
        if kind == 'plaza':
            s.append(poly(q, PLAZA))
            for dd in range(14, LD, 22):
                p1, p2 = back((la, 0), dd), back((lb, 0), dd)
                s.append(line(p1[0], p1[1], p2[0], p2[1], PLAZA_J, .9))
            xx = la + 26
            while xx < lb:
                p1, p2 = back((xx, 0), 0), back((xx, 0), LD)
                s.append(line(p1[0], p1[1], p2[0], p2[1], PLAZA_J, .9)); xx += 26
        elif kind == 'lawn':
            s.append(poly(q, LAWN))
            for i, dd in enumerate(range(9, LD, 9)):
                p1, p2 = back((la + 2, 0), dd), back((lb - 2, 0), dd)
                s.append(line(p1[0], p1[1], p2[0], p2[1], LAWN_J, .8, ' opacity=".7"'))
        elif kind == 'dirt':
            s.append(poly(q, DIRT))
            for i, dd in enumerate((12, 31, 47, 66, 88, 104, 121, 139)):
                o = (i * 37) % 60
                p1, p2 = back((la + 10 + o, 0), dd), back((la + 10 + o + 22 + (i % 3) * 9, 0), dd)
                s.append(line(p1[0], p1[1], p2[0], p2[1], DIRT_J, 1.1, ' stroke-linecap="round"'))
        elif kind == 'paving':
            s.append(poly(q, WALK))
            xx = la + 22
            while xx < lb:
                p1, p2 = back((xx, 0), 0), back((xx, 0), LD)
                s.append(line(p1[0], p1[1], p2[0], p2[1], WALK_J, .9)); xx += 22
        # a kerb line between lots
        p1, p2 = back((la, 0), 0), back((la, 0), LD)
        if la != x0: s.append(line(p1[0], p1[1], p2[0], p2[1], WALK_F, 1.6))
    # the back of the lots: a low edge
    s.append(line(d_[0], d_[1] + .4, c[0], c[1] + .4, P_LINE, 1.2))
    # sidewalk: the lot line, the joints, a kerb lip
    p1, p2 = back((x0, 0), 0), back((x1, 0), 0)
    s.append(line(p1[0], p1[1], p2[0], p2[1], WALK_F, 1.4))
    xx = x0 + 44
    while xx < x1 - 8:
        p1, p2 = back((xx, 0), -SW), back((xx, 0), 0)
        s.append(line(p1[0], p1[1], p2[0], p2[1], WALK_J, 1.1)); xx += 44
    k1, k2 = back((x0, 0), -SW + 8), back((x1, 0), -SW + 8)
    s.append(line(k1[0], k1[1], k2[0], k2[1], WALK_J, 1.1))
    # the slab's front face and right end
    s.append(rect(a[0], a[1], b[0] - a[0], SLAB_T, WALK_F))
    s.append(rect(a[0], a[1] + SLAB_T - 2, b[0] - a[0], 2, WALK_S))
    s.append(poly([b, c, (c[0], c[1] + SLAB_T), (b[0], b[1] + SLAB_T)], WALK_S))
    s.append(line(a[0], a[1] + .6, b[0], b[1] + .6, PAPER3, 1.4))
    row.put('ground', ''.join(s))

def her_line(row, pts_list, cls):
    """a green line set into the walk: an inlay with a lit lower lip"""
    d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts_list)
    return (f'<path d="{d}" fill="none" stroke="{GREEN_SIDE}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" transform="translate(0 .9)" class="{cls} sfp-lineb"/>'
            f'<path d="{d}" fill="none" stroke="{GREEN_L}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" class="{cls}"/>')
def line_end(p, r=3.4):
    return '<g class="sfp-end">' + ell(p[0], p[1] + .8, r + 1.2, (r + 1.2) * .5, GREEN_SIDE) + ell(p[0], p[1], r + 1, (r + 1) * .5, GREEN_L) + ell(p[0], p[1], r * .5, r * .25, GREEN) + '</g>'

# ================================================================ 01 the bank
BANK_K = .76
def bank_place(row, xc, sb=24):
    o = back((xc, 0), sb)
    g = G(bank(), o[0], o[1], BANK_K)
    # a planter either side of the steps
    pl = []
    for px in (-58, 46):
        p = back((xc + px * BANK_K, 0), sb - 16)
        pl.append(cast([(p[0] + 10, p[1]), back((p[0] + 10, p[1]), 8), back((p[0] + 20, p[1]), 8), (p[0] + 20, p[1])], .12))
        pl.append(blk(p[0], p[0] + 12, p[1] - 8, p[1], 0, 9, STONE_T, STONE_L, STONE_S, '#DDE2DC'))
        for (ox, oy, r) in ((3, -10, 4.2), (8.5, -11.5, 4.6)):
            pl.append(Lcirc(p[0] + ox + 2.2, p[1] + oy + .6, r, '#2F6A4E', '#3F8763', 1.6, .4))
    row.put('b', g + ''.join(pl))
    top = o[1] - 166 * BANK_K
    row.posts.append((back((xc - 16, 0), sb + 64), 'spend', top))
    row.anch['bank_door'] = back((xc, 0), sb - 18 * BANK_K)
    return o

# ================================================================ 02 her home
HX0, HX1, HD = -116, 114, 90            # the house: front wall at depth 0 (local), 230 wide, 90 deep
FND, WH, T, RH, OV = 8, 92, 6, 46, 7
XC = -36                                # the front wall stands from HX0 to XC; to the right it is cut away
DOOR = (-104, -78)                      # door x range on the front wall
FWIN = (-68, -46)                       # front window x range

def home_place(row, xc, sb=34):
    o = back((xc, 0), sb)
    ox, oy = o
    g = []
    ey = -FND - WH                      # eave line
    def B(p, d): return back(p, d)
    # cast shadow to the right
    g.append(cast([(HX1, 0), B((HX1, 0), HD), B((HX1 + 30, 0), HD), (HX1 + 30, 0)], .14))
    # ---------------- inside: the back wall, the floor, the room
    bw0, bw1 = HX0 + T, HX1 - T
    bd = HD - T
    p0 = B((bw0, -FND), bd)
    g.append(rect(p0[0], p0[1] - WH, bw1 - bw0, WH, WALL))
    g.append(rect(p0[0], p0[1] - 7, bw1 - bw0, 7, '#D3D9D2') + rect(p0[0], p0[1] - 7, bw1 - bw0, 1, P_LINE))
    def wall_at(x, y):                  # a point on the back wall's face: true x, height above the floor
        return B((x, -FND - y), bd)
    # the back window: night outside, a crescent moon, a sill (true x -46..-6, 28..62 above the floor)
    wq = wall_at(-46, 62)
    wx0, wy0, ww, wh = wq[0], wq[1], 40, 34
    g.append(rect(wx0 - 3, wy0 - 3, ww + 6, wh + 6, PAPER3))
    g.append(rect(wx0, wy0, ww, wh, '#22302B'))
    g.append(poly([(wx0 + 7, wy0), (wx0 + 15, wy0), (wx0, wy0 + 19), (wx0, wy0 + 9)], '#2C3B35'))
    g.append(circ(wx0 + ww - 10, wy0 + 9.5, 3.6, PAPER2) + circ(wx0 + ww - 8.4, wy0 + 8.4, 3.2, '#22302B'))
    g.append(rect(wx0 + ww / 2 - 1, wy0, 2, wh, PAPER3) + rect(wx0, wy0 + wh / 2 - 1, ww, 2, PAPER3))
    g.append(rect(wx0 - 5, wy0 + wh + 3, ww + 10, 2.8, PAPER3) + rect(wx0 - 5, wy0 + wh + 5.8, ww + 10, 1, SHADE, ' opacity=".14"'))
    # a framed print: a small house
    pq = wall_at(24, 58)
    px0, py0, pw, ph_ = pq[0], pq[1], 24, 19
    g.append(rect(px0 + 1.4, py0 + 1.4, pw, ph_, SHADE, ' opacity=".14"'))
    g.append(rect(px0, py0, pw, ph_, INK2) + rect(px0 + 2.4, py0 + 2.4, pw - 4.8, ph_ - 4.8, PAPER3))
    g.append(poly([(px0 + 7, py0 + 12.6), (px0 + 12, py0 + 7.8), (px0 + 17, py0 + 12.6), (px0 + 17, py0 + 15), (px0 + 7, py0 + 15)], GREEN))
    # the floor: pale oak boards running back
    fl = [B((bw0, -FND), T), B((bw1, -FND), T), B((bw1, -FND), bd), B((bw0, -FND), bd)]
    g.append(poly(fl, WOOD))
    xx = bw0 + 12
    while xx < bw1:
        a_, b_ = B((xx, -FND), T), B((xx, -FND), bd)
        g.append(line(a_[0], a_[1], b_[0], b_[1], WOOD_J, .8)); xx += 12
    for i, dd in enumerate((22, 48, 71, 36, 60, 80, 28, 54, 74, 41, 66, 19, 45, 70, 33, 58, 25, 50, 76)):
        x_ = bw0 + 12 * i
        if x_ + 12 > bw1: break
        a_, b_ = B((x_, -FND), dd), B((x_ + 12, -FND), dd)
        g.append(line(a_[0], a_[1], b_[0], b_[1], WOOD_J, .8))
    # a low sofa under the window
    SOFA, SOFA_L, SOFA_S, SOFA_T = '#56688A', '#687B9E', '#3F4F6E', '#7084A6'
    s0, s1, sd0, sd1 = -58, -2, bd - 20, bd - 1
    q0 = B((s0, -FND), sd0)
    so_ = []
    so_.append(blk(s0, s1, -FND - 30, -FND - 14, sd1 - 6, sd1, SOFA, SOFA_L, SOFA_S, SOFA_T, front_svg=True))
    seat = [B((s0, -FND - 14), sd0), B((s1, -FND - 14), sd0), B((s1, -FND - 14), sd1 - 6), B((s0, -FND - 14), sd1 - 6)]
    so_.append(poly([B((s1, -FND - 14), sd0), B((s1, -FND - 14), sd1 - 6), B((s1, -FND - 3), sd1 - 6), B((s1, -FND - 3), sd0)], SOFA_S))
    so_.append(poly(seat, SOFA_T))
    so_.append(Lrect(q0[0], q0[1] - 14, s1 - s0, 11, SOFA, SOFA_L, dx=2.4))
    so_.append(line(q0[0] + (s1 - s0) / 2, q0[1] - 14, q0[0] + (s1 - s0) / 2, q0[1] - 3, SOFA_S, .9))
    for ax in (s0, s1 - 6):
        a0 = B((ax, -FND), sd0)
        so_.append(blk(a0[0], a0[0] + 6, a0[1] - 21, a0[1] - 3, 0, sd1 - sd0, SOFA, SOFA_L, SOFA_S, SOFA_T))
    so_.append(rect(q0[0] + 2, q0[1] - 3, 2.4, 3, INK2) + rect(q0[0] + s1 - s0 - 4.4, q0[1] - 3, 2.4, 3, INK2))
    # a cushion
    cu = B((s0 + 9, -FND - 14), sd1 - 9)
    so_.append(Lpath(f'M{f(cu[0])} {f(cu[1])}l2 -11 l12 -1 l-1 12Z', '#D3A14F', '#EAC784', 1.6, 0))
    g.append(''.join(so_))
    # the floor lamp beside it (its shade lights)
    lb = B((13, -FND), bd - 10)
    g.append(ell(lb[0], lb[1], 5.4, 1.6, INK2) + rect(lb[0] - .8, lb[1] - 52, 1.6, 52, INK2))
    shade = [(lb[0] - 8.5, lb[1] - 48), (lb[0] + 8.5, lb[1] - 48), (lb[0] + 5.8, lb[1] - 62), (lb[0] - 5.8, lb[1] - 62)]
    sh2 = [(lb[0] + 2.4, lb[1] - 48), shade[1], shade[2], (lb[0] + 1.2, lb[1] - 62)]
    g.append(poly(shade, '#A4ACA7') + poly(sh2, '#8E9791'))
    g.append(f'<g class="sfp-on sfp-lamp">{poly(shade, "#F0D49A")}{poly(sh2, "#D9B266")}'
             f'{poly([(lb[0] - 8.5, lb[1] - 48), (lb[0] + 8.5, lb[1] - 48), (lb[0] + 5, lb[1] - 46.4), (lb[0] - 5, lb[1] - 46.4)], "#F7E7C2")}</g>')
    # a plant in a pot, back right
    pb = B((56, -FND), bd - 14)
    for (a, l, c) in ((-1.95, 26, '#1A6B4F'), (-1.4, 31, '#0E6B4E'), (-1.0, 23, '#1A8061'), (-2.35, 20, '#0E6B4E'), (-.72, 17, '#0A5440')):
        tip = (pb[0] + math.cos(a) * l, pb[1] - 12 + math.sin(a) * l)
        mid = (pb[0] + math.cos(a) * l * .5, pb[1] - 12 + math.sin(a) * l * .5)
        n = (-math.sin(a) * 3.6, math.cos(a) * 3.6)
        g.append(f'<path d="M{f(pb[0])} {f(pb[1] - 12)} Q{f(mid[0] + n[0])} {f(mid[1] + n[1])} {f(tip[0])} {f(tip[1])} Q{f(mid[0] - n[0])} {f(mid[1] - n[1])} {f(pb[0])} {f(pb[1] - 12)}Z" fill="{c}"/>')
    g.append(Lpath(f'M{f(pb[0] - 6.5)} {f(pb[1] - 13)}H{f(pb[0] + 6.5)}L{f(pb[0] + 5)} {f(pb[1])}H{f(pb[0] - 5)}Z', '#B98A3E', '#D3A14F', 2, 0))
    # the rug
    r0, r1, rd0, rd1 = -14, 86, 12, 52
    g.append(poly([B((r0, -FND), rd0), B((r1, -FND), rd0), B((r1, -FND), rd1), B((r0, -FND), rd1)], GREEN))
    g.append(pline([B((r0 + 5, -FND), rd0 + 3.5), B((r1 - 5, -FND), rd0 + 3.5), B((r1 - 5, -FND), rd1 - 3.5), B((r0 + 5, -FND), rd1 - 3.5), B((r0 + 5, -FND), rd0 + 3.5)], GREEN_L, .9))
    # her safe, on the rug; D. Rivera beside it, her hand on its top
    SK = PH / 72
    so = B((50, -FND), 30)
    sf, yt = home_safe()
    g.append(G(sf, so[0], so[1], SK, cls='sfp-safe'))
    fo = B((22, -FND), 32)
    g.append(foot_cast(fo[0], fo[1], 14, 6, .12))
    top = (so[0] - 9 * SK, so[1] + yt * SK - 1)
    hx = (top[0] - (fo[0] - 30 * FSW)) / FSW
    hy = (top[1] - fo[1]) / FSW
    g.append(fig(person('cobalt', 'ink2', 't2', 'rivera', arm='reach', reach=(hx - 1.5, hy)), fo[0], fo[1]))
    roof = []
    # ---------------- the roof: a full side-gabled roof. Both slopes run out past the walls by OV at the front,
    # the back and both ends; the far slope shows past the gable, with its own rake board.
    sl = RH / (HD / 2)                                   # rise per unit of depth
    ye = ey + OV * sl                                    # the eave line, OV out from the wall
    def P3(x, y, d): return B((x, y), d)
    xl, xr = HX0 - OV, HX1 + OV
    EL, ER = P3(xl, ye, -OV), P3(xr, ye, -OV)            # front eave
    RL, RR = P3(xl, ey - RH, HD / 2), P3(xr, ey - RH, HD / 2)   # ridge
    BL, BR = P3(xl, ye, HD + OV), P3(xr, ye, HD + OV)    # back eave
    roof.append(poly([RL, RR, BR, BL], TILE_SH))
    for i in range(1, 5):
        t = i / 5
        a_ = (RR[0] + (BR[0] - RR[0]) * t, RR[1] + (BR[1] - RR[1]) * t)
        roof.append(line(a_[0] - 40, a_[1], a_[0], a_[1], '#6E3B2C', 1))
    roof.append(poly([RR, BR, (BR[0] + 3, BR[1] + 1.6), (RR[0] + 3, RR[1] + 1.6)], '#5C3124'))
    g.append(''.join(roof))
    # ---------------- the right side: its wall, its gable, a side window, the clapboard
    sideq = [(HX1, ey), B((HX1, ey), HD), B((HX1, 0), HD), (HX1, 0)]
    g.append(poly(sideq, SAGE_S))
    y = -FND - 5
    while y > ey + 3:
        g.append(poly([(HX1, y), B((HX1, y), HD), B((HX1, y + .8), HD), (HX1, y + .8)], SAGE_LAP_S)); y -= 5
    gab = [(HX1, ey), B((HX1, ey - RH), HD / 2), B((HX1, ey), HD)]
    g.append(poly(gab, SAGE_S))
    g.append(poly([B((HX1, ey - 2), HD / 2 - 6), B((HX1, ey - 2), HD / 2 + 6), B((HX1, ey - 16), HD / 2 + 6), B((HX1, ey - 16), HD / 2 - 6)], '#2F4741'))
    g.append(poly([(HX1, -FND), B((HX1, -FND), HD), B((HX1, 0), HD), (HX1, 0)], '#8F8A80'))
    q = [B((HX1, -66), 30), B((HX1, -66), 56), B((HX1, -36), 56), B((HX1, -36), 30)]
    g.append(poly(q, '#9AA2A6') + poly([B((HX1, -64.6), 31.4), B((HX1, -64.6), 54.6), B((HX1, -37.4), 54.6), B((HX1, -37.4), 31.4)], '#26352F'))
    g.append(f'<g class="sfp-on">{poly([B((HX1, -64.6), 31.4), B((HX1, -64.6), 54.6), B((HX1, -37.4), 54.6), B((HX1, -37.4), 31.4)], "#B98F4C")}</g>')
    g.append(poly([B((HX1, -36), 28), B((HX1, -36), 58), B((HX1, -34), 58), B((HX1, -34), 28)], '#9AA2A6'))
    # ---------------- the cut: right wall's section, the floor's edge
    g.append(rect(HX1 - T, ey, T, WH, CUT))
    g.append(rect(XC, ey, HX1 - XC, 6, CUT))
    g.append(rect(XC, -FND - 1.4, HX1 - XC, 2.8, CUT))
    # the foundation across the whole front
    g.append(rect(HX0, -FND, HX1 - HX0, FND, '#A7A296') + rect(HX0, -FND, HX1 - HX0, 1, '#BDB8AC'))
    # ---------------- the front wall that still stands: clapboard, door, window, porch light
    g.append(Lrect(HX0, ey, XC - HX0, WH, SAGE, '#6C8F80', dx=3))
    y = -FND - 5
    while y > ey + 3:
        g.append(rect(HX0, y, XC - HX0, .8, SAGE_LAP)); y -= 5
    g.append(poly([(XC, ey), B((XC, ey), T), B((XC, -FND), T), (XC, -FND)], CUT))
    d0, d1 = DOOR
    g.append(rect(d0 - 2.4, -FND - 64, d1 - d0 + 4.8, 64, PAPER3))
    g.append(Lrect(d0, -FND - 62, d1 - d0, 62, GREEN, GREEN_LIT, dx=2.6))
    g.append(rect(d0 + 4, -FND - 56, d1 - d0 - 8, 14, '#26352F'))
    g.append(f'<g class="sfp-on">{rect(d0 + 4, -FND - 56, d1 - d0 - 8, 14, "#E9C98A")}{rect(d0 + 4, -FND - 46, d1 - d0 - 8, 4, "#D9B266")}</g>')
    for xx in (d0 + 4 + (d1 - d0 - 8) / 3, d0 + 4 + 2 * (d1 - d0 - 8) / 3):
        g.append(rect(xx - .5, -FND - 56, 1, 14, GREEN))
    g.append(rect(d0 + 4, -FND - 34, d1 - d0 - 8, 10, SHADE, ' opacity=".18"') + rect(d0 + 4, -FND - 20, d1 - d0 - 8, 10, SHADE, ' opacity=".18"'))
    g.append(circ(d1 - 4.5, -FND - 30, 1.5, '#C9A35E'))
    # house number, beside the door
    g.append(rect(d1 + 4, -FND - 50, 10, 6, PAPER3) + rect(d1 + 6, -FND - 48.2, 6, 1.1, INK2) + rect(d1 + 6, -FND - 46.4, 4, 1.1, INK2))
    # porch light
    g.append(rect(d0 - 9, -FND - 54, 4, 6, '#59607A') + f'<g class="sfp-on">{rect(d0 - 8.4, -FND - 53, 2.8, 4.4, "#F0DDB0")}</g>' + rect(d0 - 9.6, -FND - 55.4, 5.2, 1.6, INK2))
    w0, w1 = FWIN
    wy0, wy1 = -FND - 60, -FND - 26
    g.append(rect(w0 - 2.4, wy0 - 2.4, w1 - w0 + 4.8, wy1 - wy0 + 4.8, PAPER3) + rect(w0, wy0, w1 - w0, wy1 - wy0, GLASS))
    g.append(f'<g class="sfp-on">{rect(w0, wy0, w1 - w0, wy1 - wy0, "#E9C98A")}{rect(w0, wy1 - 7, w1 - w0, 7, "#DDB872")}'
             f'{rect(w0, wy0, 5, wy1 - wy0, "#C9A35E")}{rect(w1 - 5, wy0, 5, wy1 - wy0, "#C9A35E")}</g>')
    g.append(rect((w0 + w1) / 2 - .8, wy0, 1.6, wy1 - wy0, PAPER3) + rect(w0 - 4, wy1 + 2.4, w1 - w0 + 8, 2.8, PAPER3) + rect(w0 - 4, wy1 + 5.2, w1 - w0 + 8, 1, SHADE, ' opacity=".2"'))
    # the eave's shadow on the standing wall
    g.append(rect(HX0, ey, XC - HX0, 5, SHADE, ' opacity=".2"'))
    # the near slope, over everything
    g.append(poly([EL, ER, RR, RL], TILE))
    n = 7
    for i in range(1, n):
        t = i / n
        a_ = (EL[0] + (RL[0] - EL[0]) * t, EL[1] + (RL[1] - EL[1]) * t)
        b_ = (ER[0] + (RR[0] - ER[0]) * t, ER[1] + (RR[1] - ER[1]) * t)
        g.append(line(a_[0], a_[1], b_[0], b_[1], TILE_LINE, 1.1))
    g.append(poly([EL, (EL[0] + 5, EL[1]), (RL[0] + 5, RL[1]), RL], TILE_LIT))       # lit along the left rake
    g.append(rect(EL[0], EL[1], ER[0] - EL[0], 3.6, '#6E3B2C'))                       # fascia
    g.append(rect(EL[0], EL[1] + 3.6, ER[0] - EL[0], 1.2, SHADE, ' opacity=".25"'))
    g.append(poly([ER, RR, (RR[0] + 3, RR[1] + 1.6), (ER[0] + 3, ER[1] + 3.6)], '#6E3B2C'))   # rake board, near slope
    g.append(line(RL[0], RL[1], RR[0] + 1.5, RR[1], '#C98466', 2.4))                   # ridge cap
    # a chimney standing on the near slope: its faces meet the tiles along the slope
    cx0, cw, dc, cd, ctop = 52, 13, 12, 12, ey - RH - 12
    ys = lambda d: ye - sl * (d + OV)                     # the slope's height at depth d
    F0, F1 = P3(cx0, ctop, dc), P3(cx0 + cw, ctop, dc)
    g.append(poly([P3(cx0 + cw, ctop, dc), P3(cx0 + cw, ctop, dc + cd), P3(cx0 + cw, ys(dc + cd), dc + cd), P3(cx0 + cw, ys(dc), dc)], '#8A8578'))
    g.append(Lpoly([F0, F1, P3(cx0 + cw, ys(dc), dc), P3(cx0, ys(dc), dc)], '#C4BBA8', '#D9D1C0', 2.4, 0))
    g.append(poly([P3(cx0 - 1.4, ctop - 3, dc - 1.4), P3(cx0 + cw + 1.4, ctop - 3, dc - 1.4), P3(cx0 + cw + 1.4, ctop - 3, dc + cd + 1.4), P3(cx0 - 1.4, ctop - 3, dc + cd + 1.4)], '#E6EAE5'))
    c0 = P3(cx0 - 1.4, ctop - 3, dc - 1.4)
    g.append(rect(c0[0], c0[1], cw + 2.8, 3, '#A7A296') + poly([P3(cx0 + cw + 1.4, ctop - 3, dc - 1.4), P3(cx0 + cw + 1.4, ctop - 3, dc + cd + 1.4), P3(cx0 + cw + 1.4, ctop, dc + cd + 1.4), P3(cx0 + cw + 1.4, ctop, dc - 1.4)], '#8A8578'))
    g.append(rect(F0[0], ys(dc) + DY * dc - 2, cw, 2, SHADE, ' opacity=".18"'))
    # ---------------- steps to the door, a small hedge
    cxs = (d0 + d1) / 2
    g.append(blk(cxs - 21, cxs + 21, -4, 0, -13, 0, '#C9C4B8', '#DAD5CA', '#A7A296', '#D8D3C7'))
    g.append(blk(cxs - 18, cxs + 18, -8, -4, -6.5, 0, '#C9C4B8', '#DAD5CA', '#A7A296', '#D8D3C7'))
    hedge = []
    for (x_, r) in ((-52, 6.5), (-41, 7.5), (-29, 6)):
        p = (x_, 0)
        p = back(p, -7)
        hedge.append(Lcirc(p[0], p[1] - r * .8, r, '#2F6A4E', '#3F8763', 2, .5))
    g.append(cast([back((-58, 0), -7), back((-58, 0), -1), back((-18, 0), -1), back((-18, 0), -7)], .1) + ''.join(hedge))
    row.put('b', G(''.join(g), ox, oy, cls='sfp-home'))
    # the front path, from the steps to the walk
    pa, pb2 = back(((d0 + d1) / 2 - 12, 0), -12), back(((d0 + d1) / 2 + 12, 0), -12)
    pa, pb2 = (pa[0] + ox, pa[1] + oy), (pb2[0] + ox, pb2[1] + oy)
    a0, b0 = back(((d0 + d1) / 2 - 12 + xc, 0), 0), back(((d0 + d1) / 2 + 12 + xc, 0), 0)
    row.put('ground', poly([a0, b0, pb2, pa], PLAZA) + line(b0[0], b0[1], pb2[0], pb2[1], PLAZA_J, 1))
    # anchors
    row.anch['home_door'] = (ox + (d0 + d1) / 2 + DX * -14, oy + DY * -14)
    row.anch['home_door_x'] = xc + (d0 + d1) / 2
    ridge = B((0, ey - RH), HD / 2)
    row.posts.append((back((xc - 28, 0), sb + HD + 8), 'save', oy + ridge[1] - 2))
    return o

# ================================================================ 03 the co-op
CX0, CX1, CHT, CSH, CD = -112, 112, 92, 24, 74
CDOOR = (-100, -70)
CWIN = (-8, 100)                      # the walk-up window
SILL = -34                            # counter height (about 1.1 m)
WTOP = -80
def coop_place(row, xc, sb=6):
    o = back((xc, 0), sb)
    ox, oy = o
    g = []
    yb = 0
    g.append(cast([(CX1, 0), back((CX1, 0), CD), back((CX1 + 26, 0), CD), (CX1 + 26, 0)], .14))
    # inside the walk-up window: the back room, its counter, the pool tray with members' stacks
    w0, w1 = CWIN
    g.append(rect(w0, WTOP, w1 - w0, SILL - WTOP, '#2A3934'))
    bwp = back((w0 - 30, SILL), 34)
    g.append(rect(w0, WTOP, w1 - w0, 12, '#22302B'))
    # shelves on the back wall
    for sy in (WTOP + 20, WTOP + 34):
        a_ = back((w0 - 20, sy), 34)
        g.append(rect(max(a_[0], w0), sy - 9.5, w1 - max(a_[0], w0), 1.6, '#45574F'))
    # the counter top, inside
    g.append(poly([(w0, SILL), (w1, SILL), back((w1, SILL), 18), back((w0, SILL), 18)], '#3A4B44'))
    # the pool tray on the counter: a low ink tray, stacks in two rows; hers green
    tx0, tx1 = w0 + 12, w1 - 14
    td0, td1 = 3, 15
    tt = SILL - 5
    g.append(poly([(tx1, tt), back((tx1, tt), td1), back((tx1, SILL), td1), (tx1, SILL)], SIDE_INK))
    g.append(poly([(tx0, tt), (tx1, tt), back((tx1, tt), td1), back((tx0, tt), td1)], '#1A2722'))
    rows_ = [[(.1, 11, 5), (.28, 11, 7), (.46, 11, 6), (.64, 11, 8), (.82, 11, 5)],
             [(.19, 5, 4), (.37, 5, 7, 'you'), (.56, 5, 5), (.74, 5, 6), (.91, 5, 4)]]
    you_top = None
    for r_ in rows_:
        for it in r_:
            fx, dep, nn = it[:3]
            bx, by = back((tx0 + (tx1 - tx0) * fx, tt + 2), dep)
            if len(it) > 3:
                g.append('<g class="sfp-you">' + stack(bx, by, nn, r=5.2, step=1.9, **YOU) + '</g>')
                you_top = (bx, by - nn * 1.9)
            else:
                g.append(stack(bx, by, nn, r=5.2, step=1.9, **THEM))
    g.append(Lrect(tx0, tt, tx1 - tx0, 5, INK2, INK_L, dx=2.4) + rect(tx0, tt, tx1 - tx0, .9, '#45574F'))
    # a clerk inside, behind the counter (only the upper body shows)
    ck = back(((w0 + w1) / 2 + 30, 0), 26)
    clerk = person('green', 'ink', 't1', 'bun', arm='down')
    cid = uid()
    g.append(f'<clipPath id="{cid}"><rect x="{f(w0)}" y="{f(WTOP)}" width="{f(w1 - w0)}" height="{f(SILL - WTOP - .5)}"/></clipPath>'
             f'<g clip-path="url(#{cid})">{fig(clerk, ck[0], ck[1], flip=True)}</g>')
    # the right side, the roof
    g.append(poly([(CX1, -CHT - CSH), back((CX1, -CHT - CSH), CD), back((CX1, 0), CD), (CX1, 0)], P_SIDE))
    g.append(poly([(CX0, -CHT - CSH), (CX1, -CHT - CSH), back((CX1, -CHT - CSH), CD), back((CX0, -CHT - CSH), CD)], '#A9B1AA'))
    g.append(poly([(CX0 + 2, -CHT - CSH), (CX1 - 2, -CHT - CSH), back((CX1 - 2, -CHT - CSH), 6), back((CX0 + 2, -CHT - CSH), 6)], '#BFC6BF'))
    # rooftop unit
    ru = back((CX1 - 54, -CHT - CSH), 40)
    g.append(blk(ru[0], ru[0] + 30, ru[1] - 13, ru[1], 0, 20, '#C9CFC9', '#DDE2DC', '#A9B1AA', '#D3D9D2'))
    g.append(rect(ru[0] + 4, ru[1] - 9, 22, 1, '#A9B1AA') + rect(ru[0] + 4, ru[1] - 6, 22, 1, '#A9B1AA'))
    # the front wall, with holes for the window and door
    from_ = (f'M{f(CX0)} {f(-CHT)}h{f(CX1 - CX0)}v{f(CHT)}h{f(-(CX1 - CX0))}Z'
             f'M{f(w0)} {f(WTOP)}h{f(w1 - w0)}v{f(SILL - WTOP)}h{f(-(w1 - w0))}Z')
    cidf = uid()
    g.append(f'<clipPath id="{cidf}"><path d="{from_}" fill-rule="evenodd" clip-rule="evenodd"/></clipPath>'
             f'<g clip-path="url(#{cidf})"><path d="{from_}" fill-rule="evenodd" fill="{PAPER3}"/>'
             f'<path d="{from_}" fill-rule="evenodd" fill="{PAPER2}" transform="translate(4 1)"/></g>')
    g.append(rect(CX0, -5, CX1 - CX0, 5, P_LINE))
    # the sign band
    g.append(Lrect(CX0, -CHT - CSH, CX1 - CX0, CSH, GREEN, GREEN_LIT, dx=4))
    g.append(rect(CX0, -CHT - 2.4, CX1 - CX0, 2.4, GREEN_SIDE))
    mx = (CX0 + CX1) / 2
    g.append(circ(mx - 44, -CHT - CSH / 2 - 1.2, 7, PAPER3) +
             f'<use href="#mark" x="{f(mx - 48.6)}" y="{f(-CHT - CSH / 2 - 5.8)}" width="9.2" height="9.2" color="{GREEN}"/>')
    g.append(text(mx + 8, -CHT - 6.4, 'Clear Co-op', 15.5, PAPER3, 'sfp-t-disp'))
    # the walk-up window: a frame, the counter ledge outside, a little menu card
    g.append(f'<path d="M{f(w0 - 3)} {f(WTOP - 3)}h{f(w1 - w0 + 6)}v{f(SILL - WTOP + 3)}h{f(-(w1 - w0 + 6))}Z'
             f'M{f(w0)} {f(WTOP)}h{f(w1 - w0)}v{f(SILL - WTOP)}h{f(-(w1 - w0))}Z" fill="{INK2}" fill-rule="evenodd"/>')
    g.append(poly([(w0 - 6, SILL), (w1 + 6, SILL), back((w1 + 6, SILL), -9), back((w0 - 6, SILL), -9)], '#C9CFC9'))
    g.append(rect(back((w0 - 6, SILL), -9)[0], back((w0 - 6, SILL), -9)[1], w1 - w0 + 12, 3, '#A9B1AA'))
    # the awning over the window: green and paper stripes, its top slope and its valance
    a_top, a_bot, a_d = WTOP - 14, WTOP - 1, 20
    aw = [(w0 - 8, a_top), (w1 + 8, a_top)]
    A0, A1 = back((w0 - 8, a_bot), -a_d), back((w1 + 8, a_bot), -a_d)
    nstr = 9
    for i in range(nstr):
        xa = w0 - 8 + (w1 - w0 + 16) * i / nstr
        xb = w0 - 8 + (w1 - w0 + 16) * (i + 1) / nstr
        q = [(xa, a_top), (xb, a_top), back((xb, a_bot), -a_d), back((xa, a_bot), -a_d)]
        g.append(poly(q, GREEN if i % 2 == 0 else PAPER2))
    for i in range(nstr):
        xa = A0[0] + (A1[0] - A0[0]) * i / nstr
        xb = A0[0] + (A1[0] - A0[0]) * (i + 1) / nstr
        g.append(f'<path d="M{f(xa)} {f(A0[1])}H{f(xb)}V{f(A0[1] + 6)}Q{f((xa + xb) / 2)} {f(A0[1] + 9.5)} {f(xa)} {f(A0[1] + 6)}Z" fill="{GREEN_SIDE if i % 2 == 0 else "#C9CFC9"}"/>')
    g.append(poly([(w1 + 8, a_top), back((w1 + 8, a_bot), -a_d), (back((w1 + 8, a_bot), -a_d)[0], back((w1 + 8, a_bot), -a_d)[1] + 6), (w1 + 8, a_top + 4)], GREEN_SIDE))
    # the door: glass, a push bar, the decal
    d0, d1 = CDOOR
    g.append(rect(d0 - 2.6, -66, d1 - d0 + 5.2, 66, INK2))
    g.append(rect(d0 + 2.4, -62, d1 - d0 - 4.8, 58, GLASS))
    g.append(poly([(d0 + 7, -62), (d0 + 13, -62), (d0 + 2.4, -44), (d0 + 2.4, -52)], GLASS_R))
    g.append(rect(d0 + 4, -33, d1 - d0 - 8, 2.6, PAPER3, rx=1.3))
    g.append(circ((d0 + d1) / 2, -48, 5.6, GREEN_L) + f'<use href="#mark" x="{f((d0 + d1) / 2 - 3.6)}" y="{f(-51.6)}" width="7.2" height="7.2" color="{INK}"/>')
    # a window between the door and the walk-up (a bulletin board inside: member notices)
    bx0, bx1 = d1 + 10, w0 - 12
    g.append(rect(bx0 - 2, -76, bx1 - bx0 + 4, 52, INK2) + rect(bx0, -74, bx1 - bx0, 48, GLASS))
    g.append(poly([(bx0 + 6, -74), (bx0 + 12, -74), (bx0, -60), (bx0, -66)], GLASS_R))
    for (nx, ny, nw, nh, c) in ((bx0 + 6, -66, 13, 15, PAPER2), (bx0 + 22, -62, 12, 10, GREEN_L), (bx0 + 10, -46, 15, 12, '#EAC784')):
        g.append(rect(nx, ny, nw, nh, c) + rect(nx + 2.5, ny + 3, nw - 5, 1, INK3) + rect(nx + 2.5, ny + 6, nw - 7, 1, INK3))
    g.append(rect(bx0 - 4, -24, bx1 - bx0 + 8, 2.6, P_LINE))
    # the member at the window: she takes the coin lent to her
    mf = back((w0 + 26, 0), -14)
    RX_, RY_ = 70, -128
    hand = (mf[0] + (RX_ - 30) * FSW, mf[1] + RY_ * FSW)
    g.append(foot_cast(mf[0], mf[1], 15, 7, .13))
    g.append(fig(person('amberl', 'ink', 't3', 'short', arm='reach', reach=(RX_, RY_), shoes=('#16211D', '#E9ECE7')), mf[0], mf[1]))
    cr = 3.6
    hc = (hand[0] + 1.4, hand[1] - cr + 1.8)
    g.append(G(coin(hc[0], hc[1], cr), cls='sfp-cout', extra=f' data-from="{f(you_top[0])} {f(you_top[1] - cr)}" data-to="{f(hc[0])} {f(hc[1])}"'))
    # the next member in line, on her phone
    nf = back((w0 - 22, 0), -24)
    g.append(foot_cast(nf[0], nf[1], 15, 7, .13))
    g.append(fig(person('cobaltl', 'denim', 't4', 'bun', arm='phone', shoes=('#4A2E0C', '#2A1A06')), nf[0], nf[1]))
    row.put('b', G(''.join(g), ox, oy, cls='sfp-coop'))
    row.anch['coop_door'] = (ox + (d0 + d1) / 2 + DX * -8, oy + DY * -8)
    row.anch['coop_door_x'] = xc + (d0 + d1) / 2
    row.posts.append((back((xc - 30, 0), sb + CD + 12), 'earn', oy - CHT - CSH + DY * CD))
    return o

# ================================================================ 04 the lot: her house, framed to 4,812 of 15,000
BUILT = 4812 / 15000
LX0, LX1, LDP = -84, 84, 92
LW, LR, LF = 80, 44, 7                 # wall height, roof rise, foundation
def lot_place(row, xc, sb=30):
    o = back((xc, 0), sb)
    ox, oy = o
    g = []
    total = LF + LW + LR
    level = -total * BUILT               # the build line (about 42 above the ground)
    yw = -LF - LW
    xm = 0
    # ---- the blueprint: the whole house, in green lines, behind what is built
    bp = []
    P_ = (xm, yw - LR)
    bp.append(pline([B_ for B_ in [back((LX1, yw), LDP), back((LX1, 0), LDP)]], BP, 1.1))
    bp.append(pline([(LX1, yw), back((LX1, yw), LDP)], BP, 1.1))
    bp.append(pline([P_, back(P_, LDP), back((LX1 + 5, yw + 3), LDP), (LX1 + 5, yw + 3)], BP, 1.1))
    bp.append(pline([(LX0 - 5, yw + 3), P_, (LX1 + 5, yw + 3)], BP, 1.4))
    bp.append(pline([(LX0, -LF), (LX0, yw), (LX1, yw), (LX1, -LF)], BP, 1.4))
    bp.append(f'<circle cx="{f(xm)}" cy="{f(yw - 18)}" r="7" fill="none" stroke="{BP}" stroke-width="1.1"/>')
    for wx0, ww in ((-4, 28), (40, 28)):
        bp.append(f'<rect x="{f(wx0)}" y="{f(-LF - 66)}" width="{f(ww)}" height="34" fill="none" stroke="{BP}" stroke-width="1.1"/>')
        bp.append(line(wx0 + ww / 2, -LF - 66, wx0 + ww / 2, -LF - 32, BP, .8, ' stroke-dasharray="2.5 2.5"'))
    bp.append(f'<rect x="-56" y="{f(-LF - 62)}" width="30" height="62" fill="none" stroke="{BP}" stroke-width="1.1"/>')
    bp.append(line(xm, yw - LR - 12, xm, 6, BP, .8, ' stroke-dasharray="6 3 1.5 3" opacity=".75"'))
    for u in (22, 52):
        q = [back((LX1, -LF - 64), u), back((LX1, -LF - 64), u + 18), back((LX1, -LF - 34), u + 18), back((LX1, -LF - 34), u)]
        bp.append(pline(q + [q[0]], BP, 1))
    # the build line: where 4,812 of 15,000 reaches, dashed across the front and down the side
    bp.append(pline([(LX0 - 14, level), (LX1, level), back((LX1, level), LDP)], GREEN_L, 1.2, ' stroke-dasharray="4 3"'))
    g.append(cast([(LX1, 0), back((LX1, 0), LDP), back((LX1 + 18, 0), LDP), (LX1 + 18, 0)], .12))
    g.append(G(''.join(bp), cls='sfp-bp'))
    # ---- the foundation slab and deck
    g.append(blk(LX0 - 3, LX1 + 3, -LF, 0, -3, LDP + 3, '#C9CFC9', '#DDE2DC', '#A9B1AA', '#D8C7A4'))
    g.append(rect(LX0 - 3 + DX * -3, -LF + DY * -3, LX1 - LX0 + 6, 1.2, '#E9DDC3'))
    # the frame: back wall, right wall, front wall, built up to the build line (a top plate caps it there)
    OSB, OSB_L, OSB_S, OSB_J = '#CDAE7C', '#DEC195', '#B0915F', '#B89A69'
    fr = []
    yl = level                                # top of the frame
    hgt = -LF - yl
    def stud(p, h):
        return Lrect(p[0] - 1.7, p[1] - h, 3.4, h, STUD, STUD_L, dx=1.3, dy=0)
    def plate_run(a, b, th=2.6, c=STUD_S):
        return poly([a, b, (b[0], b[1] - th), (a[0], a[1] - th)], c)
    # back wall: plates and studs, seen through the open front
    bk = [plate_run(back((LX0, -LF), LDP - 3), back((LX1, -LF), LDP - 3))]
    for x_ in range(int(LX0 + 2), int(LX1) + 1, 16):
        bk.append(stud(back((x_, -LF - 2.6), LDP - 3), hgt - 5.2))
    bk.append(plate_run(back((LX0, yl + 2.6), LDP - 3), back((LX1, yl + 2.6), LDP - 3), 2.6, STUD))
    fr.append(''.join(bk))
    # right wall: sheathed in OSB to the line, two panels with a seam
    sq = [(LX1, yl), back((LX1, yl), LDP), back((LX1, -LF), LDP), (LX1, -LF)]
    fr.append(poly(sq, OSB_S))
    for u in (LDP * .5,):
        a_, b_ = back((LX1, yl), u), back((LX1, -LF), u)
        fr.append(line(a_[0], a_[1], b_[0], b_[1], '#9C7E50', .9))
    for i in range(7):
        u = 6 + i * 13
        a_ = back((LX1, yl + 6 + (i * 7) % 20), u)
        fr.append(line(a_[0], a_[1], a_[0] + 2.4, a_[1] - .5, '#A38557', .9, ' stroke-linecap="round"'))
    fr.append(poly([(LX1, yl), back((LX1, yl), LDP), back((LX1, yl - 2.6), LDP), (LX1, yl - 2.6)], STUD))
    fr.append(poly([(LX1 - 3.4, yl - 2.6), (LX1, yl - 2.6), back((LX1, yl - 2.6), LDP), back((LX1 - 3.4, yl - 2.6), LDP)], STUD_L))
    # front wall: a sheathed run left of the door; open studs to the right of it, the window's rough sill
    fw = [plate_run((LX0, -LF), (-58, -LF)), plate_run((-24, -LF), (LX1, -LF))]
    for x_ in list(range(int(LX0 + 2), -58, 16)) + [-57, -25] + list(range(-8, int(LX1) + 1, 16)) + [int(LX1) - 2]:
        fw.append(stud((x_, -LF - 2.6), hgt - 2.6))
    for (sx0, sx1) in ((-4, 24), (40, 68)):
        fw.append(rect(sx0, -LF - 30, sx1 - sx0, 2.8, STUD) + rect(sx0, -LF - 30, sx1 - sx0, 1, STUD_L))
    fw.append(Lrect(LX0, yl, -58 - LX0, -LF - yl, OSB, OSB_L, dx=3))
    fw.append(line(LX0 + 13, yl, LX0 + 13, -LF, OSB_J, .9))
    for (nx, ny) in ((LX0 + 5, yl + 8), (LX0 + 19, yl + 15), (LX0 + 9, yl + 26), (LX0 + 22, yl + 31)):
        fw.append(line(nx, ny, nx + 3, ny - .4, '#B89A69', 1, ' stroke-linecap="round"'))
    # the top plate, along the line
    fw.append(Lrect(LX0, yl - 2.8, 80 - 58 + LX1 - LX0 - 80 + 58, 2.8, STUD, STUD_L, dx=2, dy=0))
    fw.append(f'<path d="M{f(-4)} {f(-LF - 2.6)}L{f(20)} {f(yl + 1)}" stroke="{STUD_S}" stroke-width="2.6"/>')
    fr.append(''.join(fw))
    cid = uid()
    clip = f'<clipPath id="{cid}"><rect class="sfp-cliprect" x="-200" y="{f(yl - 3)}" width="400" height="{f(-yl + 20)}"/></clipPath>'
    g.append(f'<g class="sfp-built" data-level="{f(-yl)}">{clip}<g clip-path="url(#{cid})">{"".join(fr)}</g></g>')
    # lumber stacked on the lot, and a sawhorse
    ls = back((LX0 + 6, 0), -16)
    lum = []
    for i in range(4):
        y_ = ls[1] - i * 3.2
        lum.append(blk(ls[0] + i * .6, ls[0] + 54 + i * .6, y_ - 3.2, y_, 0, 12, STUD, STUD_L, STUD_S, '#E9CDA0'))
    g.append(cast([(ls[0] + 54, ls[1]), back((ls[0] + 54, ls[1]), 12), back((ls[0] + 62, ls[1]), 12), (ls[0] + 62, ls[1])], .12) + ''.join(lum))
    sh_ = back((LX1 - 22, 0), -18)
    g.append(f'<path d="M{f(sh_[0] - 12)} {f(sh_[1])}L{f(sh_[0] - 7)} {f(sh_[1] - 16)}M{f(sh_[0] - 2)} {f(sh_[1])}L{f(sh_[0] - 7)} {f(sh_[1] - 16)}'
             f'M{f(sh_[0] + 16)} {f(sh_[1])}L{f(sh_[0] + 21)} {f(sh_[1] - 16)}M{f(sh_[0] + 26)} {f(sh_[1])}L{f(sh_[0] + 21)} {f(sh_[1] - 16)}" stroke="{STUD_S}" stroke-width="2.2" stroke-linecap="round"/>')
    g.append(blk(sh_[0] - 10, sh_[0] + 30, sh_[1] - 19, sh_[1] - 15.5, 0, 6, STUD, STUD_L, STUD_S, '#E9CDA0'))
    row.put('b', G(''.join(g), ox, oy, cls='sfp-lot'))
    row.anch['lot_gate'] = (ox + DX * -10, oy + DY * -10)
    row.anch['lot_x'] = xc
    row.posts.append((back((xc + 25, 0), sb - 12), 'points', oy + P_[1] + DY * (LDP / 2), 'front'))
    return o

# ================================================================ street furniture, passers-by
def street_lamp(row, x, d=-SW + 6, h=132):
    p = back((x, 0), d)
    s = [ell(p[0] + 4, p[1] + .4, 7, 1.8, SHADE, ' opacity=".14"')]
    s.append(Lrect(p[0] - 2, p[1] - h, 4, h, '#5A635E', '#7B847F', dx=1.4, dy=0))
    s.append(rect(p[0] - 4, p[1] - 6, 8, 6, '#5A635E'))
    s.append(f'<path d="M{f(p[0])} {f(p[1] - h + 2)}Q{f(p[0])} {f(p[1] - h - 8)} {f(p[0] - 12)} {f(p[1] - h - 8)}" fill="none" stroke="#5A635E" stroke-width="3"/>')
    s.append(poly([(p[0] - 22, p[1] - h - 6), (p[0] - 6, p[1] - h - 6), (p[0] - 9, p[1] - h - 11), (p[0] - 19, p[1] - h - 11)], '#7B847F'))
    s.append(f'<g class="sfp-on">{rect(p[0] - 20, p[1] - h - 6, 12, 2.2, "#F0DDB0")}</g>')
    row.put('front', ''.join(s))

def tree(row, x, d, h=70, r=26):
    """a street tree: a forked trunk, a canopy of overlapping crowns, dark beneath, lit on the left"""
    p = back((x, 0), d)
    s = [cast([(p[0] - 4, p[1]), back((p[0] - 4, p[1]), 14), back((p[0] + 34, p[1]), 14), (p[0] + 34, p[1])], .12)]
    s.append(ell(p[0], p[1] - .6, 8.5, 2.4, '#C4CCC4') + ell(p[0], p[1] - 1, 6.5, 1.7, '#8A775E'))
    s.append(Lrect(p[0] - 2.4, p[1] - h * .62, 4.8, h * .62, '#6B5A45', '#8A775E', dx=1.6, dy=0))
    s.append(f'<path d="M{f(p[0] - 1)} {f(p[1] - h * .6)}L{f(p[0] - 9)} {f(p[1] - h * .9)}M{f(p[0] + 1)} {f(p[1] - h * .6)}L{f(p[0] + 8)} {f(p[1] - h * .86)}" '
             f'stroke="#6B5A45" stroke-width="2.6" stroke-linecap="round"/>')
    cy = p[1] - h - r * .3
    dark = ((-r * .62, r * .42, r * .6), (r * .58, r * .44, r * .58), (0, r * .52, r * .62))
    for (ox, oy, rr) in dark:
        s.append(circ(p[0] + ox + 1.5, cy + oy, rr, '#1F4A37'))
    crowns = ((-r * .66, r * .12, r * .62, '#2A5E46', '#367556'), (r * .64, r * .16, r * .6, '#24543F', '#2F684D'),
              (-r * .2, -r * .36, r * .7, '#2F6A4E', '#3F8763'), (r * .32, -r * .2, r * .62, '#2A5E46', '#367556'),
              (-r * .05, r * .2, r * .64, '#2F6A4E', '#3F8763'))
    for (ox, oy, rr, c, l) in crowns:
        s.append(Lcirc(p[0] + ox, cy + oy, rr, c, l, 3, .8))
    row.put('front', ''.join(s))

def walker_by(row, x, d, look, arm='phone', flip=False):
    p = back((x, 0), d)
    row.put('front', foot_cast(p[0], p[1], 15, 7) + fig(person(*look, arm=arm), p[0], p[1], flip=flip))

# ================================================================ the plates
EM = {   # measured advance widths (em) in the site fonts: mono kicker (.14em tracking), display amount (-.035em), text
    'SPENDABLE': 6.6596, 'SAVINGS': 5.1797, 'EARN': 2.9599, 'POINTS': 4.4398,
    '$1,240.00': 4.4407, '$3,000.00': 4.7307, '$500.00': 3.9347, '4,812': 2.3028, 'of 15,000': 4.1066,
    'Held at partner banks': 9.8162, 'Yours, backed 1:1 by USDC': 11.8598, 'Yours, backed 1:1': 7.5333, 'by USDC': 4.1267, 'Clear can&#8217;t move it': 8.4084, 'Only you can move it': 9.4760,
    'Lent to members': 7.8255, 'Toward your home': 8.4933}
OF_K, OF_GAP = .63, .26          # the "of 15,000" tail: its size and the gap before it, in amount ems

def sign(key, cfg):
    """a sign's content; a layout may set its own line breaks for the footer (cfg['backs'])"""
    kick, amt, backs, focal, of = PLATES[key]
    return kick, amt, cfg.get('backs', {}).get(key, backs), focal, of

def plate_need(key, cfg):
    """the width a sign's content needs, before its padding"""
    kick, amt, backs, focal, of = sign(key, cfg)
    AS = cfg['AS'] * (cfg.get('focal', 1) if focal else 1)
    aw = EM[amt] * AS + ((OF_GAP + EM[of] * OF_K) * AS if of else 0)
    return max(EM[kick] * cfg['KS'], aw, *(EM[b] * cfg['BS'] for b in backs))

def plate_svg(cx, by, key, cfg, PW):
    """one sign: a header (mono kicker, then the amount), an edge-to-edge rule, a footer (what backs it).
    Equal padding P on every side, measured from cap height at the top and the baseline at the bottom."""
    kick, amt, backs, focal, of = sign(key, cfg)
    KS, BS, P = cfg['KS'], cfg['BS'], cfg['pad']
    AS = cfg['AS'] * (cfg.get('focal', 1) if focal else 1)
    yk = P + .70 * KS                       # kicker baseline (cap top sits at P)
    ya = yk + .78 * KS + .72 * AS           # amount baseline
    yr = ya + P                             # the rule
    yb = [yr + P + .70 * BS + i * 1.42 * BS for i in range(len(backs))]
    hh = yb[-1] + P
    x0, y0 = cx - PW / 2, by - hh
    if focal: face, sidec, topc, kc, rule, tc = GREEN_L, '#4FA57E', '#9BDDBC', '#0A4A37', '#4E9C78', '#0A4A37'
    else:     face, sidec, topc, kc, rule, tc = PAPER3, P_SIDE, '#FFFFFF', '#525B57', P_LINE, '#5A635F'
    s, tk = [], 5
    s.append(poly([(x0 + PW, y0), back((x0 + PW, y0), tk), back((x0 + PW, by), tk), (x0 + PW, by)], sidec))
    s.append(poly([(x0, y0), (x0 + PW, y0), back((x0 + PW, y0), tk), back((x0, y0), tk)], topc))
    s.append(rect(x0, y0, PW, hh, face))
    tx = x0 + P
    s.append(f'<text class="sfp-t sfp-t-mono" x="{f(tx)}" y="{f(y0 + yk)}" font-size="{f(KS)}" fill="{kc}">{kick}</text>')
    s.append(f'<text class="sfp-t sfp-t-disp" x="{f(tx - AS * .03)}" y="{f(y0 + ya)}" font-size="{f(AS)}" fill="{INK}">{amt}</text>')
    if of:
        ox = tx - AS * .03 + (EM[amt] + OF_GAP) * AS
        s.append(f'<text class="sfp-t sfp-t-disp" x="{f(ox)}" y="{f(y0 + ya)}" font-size="{f(AS * OF_K)}" fill="{tc}">{of}</text>')
    s.append(rect(x0, y0 + yr - .6, PW, 1.2, rule))
    for b, y in zip(backs, yb):
        s.append(f'<text class="sfp-t sfp-t-text" x="{f(tx)}" y="{f(y0 + y)}" font-size="{f(BS)}" fill="{INK}">{b}</text>')
    return f'<g class="sfp-plate sfp-p-{key}">{"".join(s)}</g>', (x0, y0, PW, hh)

PLATES = {
    'spend':  ('SPENDABLE', '$1,240.00', ['Held at partner banks'], False, None),
    'save':   ('SAVINGS', '$3,000.00', ['Only you can move it'], True, None),
    'earn':   ('EARN', '$500.00', ['Lent to members'], False, None),
    'points': ('POINTS', '4,812', ['Toward your home'], False, 'of 15,000'),
}

def post_svg(base, top_y, k):
    w = 3.6 * k
    return (ell(base[0] + 2 * k, base[1] + .3, 5 * k, 1.4 * k, SHADE, ' opacity=".16"') +
            Lrect(base[0] - w / 2, top_y, w, base[1] - top_y, POST, POST_L, dx=1.3 * k, dy=0) +
            rect(base[0] - w, base[1] - 2.4 * k, w * 2, 2.4 * k, '#7B847F'))

# ================================================================ compositions
def compose(name, W, rows, cfg, gap, row_gap=26):
    """rows: list of Row, top to bottom. Every sign is the same width (the widest content plus padding). In each
    row the plain signs hang on one line, their bottoms `gap` over the tallest place under them; the savings sign
    shares that bottom line and stands taller. Signs are kept inside the box and apart; each post is planted
    (along its own depth) right under its sign's centre. Each row's Y0 is set so its signs clear the row above."""
    PFX[0] = name[0]
    m = cfg.get('margin', 6)
    PW = math.ceil(max(plate_need(k_, cfg) for k_ in PLATES) + 2 * cfg['pad'])
    posts, plates, fposts = [], [], []
    prev_bottom, ymin = None, None
    for row in rows:
        k = row.k
        rel_by = min(p_[2] * k for p_ in row.posts) - gap
        items = []
        for (base_w, key, top_w, *fr) in row.posts:
            _, box = plate_svg(0, 0, key, cfg, PW)
            bx = row.X0 + base_w[0] * k
            items.append(dict(key=key, base_w=base_w, h=box[3], cx=bx + cfg.get('nudge', {}).get(key, 0), front=bool(fr)))
        if prev_bottom is not None:
            row.Y0 = prev_bottom + row_gap - (rel_by - max(it['h'] for it in items))
        items.sort(key=lambda it: it['cx'])
        for _ in range(40):
            for it in items:
                it['cx'] = min(max(it['cx'], m + PW / 2), W - m - 6 - PW / 2)
            for a_, b_ in zip(items, items[1:]):
                ov = (a_['cx'] + PW + cfg.get('sep', 16)) - b_['cx']
                if ov > 0: a_['cx'] -= ov / 2; b_['cx'] += ov / 2
        L_ = min(it['cx'] for it in items) - PW / 2
        R_ = max(it['cx'] for it in items) + PW / 2 + 5
        if L_ < 2 * m or W - R_ < 2 * m:                     # a row that fills the box: centre it
            shift = ((W - R_) - L_) / 2
            for it in items: it['cx'] += shift
        by = row.Y0 + rel_by
        for it in items:
            ps, box = plate_svg(it['cx'], by, it['key'], cfg, PW)
            ymin = box[1] if ymin is None else min(ymin, box[1])
            bw = ((it['cx'] - row.X0) / k, it['base_w'][1])        # the post, slid along its depth to the sign's centre
            (fposts if it['front'] else posts).append(post_svg(row.st(bw), by - 8, k))
            plates.append(ps)
        prev_bottom = row.Y0 + (SW * DY * -1 + SLAB_T + 2) * k
    body = ''.join(posts) + ''.join(r.svg() for r in rows) + ''.join(fposts) + ''.join(plates)
    y0 = math.floor(ymin - 10)
    H = math.ceil(prev_bottom + 4)
    return (f'<svg class="sfp-svg sfp-{name}" viewBox="0 {y0} {f(W)} {f(H - y0)}" aria-hidden="true" focusable="false">{body}</svg>')

def her_lines(row, segs, ends):
    s = ''.join(her_line(row, p, 'sfp-path') for p in segs) + ''.join(line_end(p) for p in ends)
    row.put('ground', f'<g class="sfp-lines">{s}</g>')

def lanept(x): return back((x, 0), LANE)

# ---------------------------------------------------------------- WIDE: one street
def build_wide():
    _n[0] = 0
    row = Row(0, 1088, 26, 404, 1)
    BX, HXc, CXc, LXc = 112, 384, 676, 940
    slab(row, [(0, 236, 'plaza'), (236, 548, 'lawn'), (548, 812, 'paving'), (812, 1088, 'dirt')])
    bank_place(row, BX)
    home_place(row, HXc)
    coop_place(row, CXc)
    lot_place(row, LXc)
    hd = row.anch['home_door_x']
    door_in = back((hd, 0), 0)
    segs = [[door_in, lanept(hd), lanept(BX), back((BX, 0), 4)],
            [lanept(hd), lanept(row.anch['coop_door_x']), back((row.anch['coop_door_x'], 0), 4)],
            [lanept(row.anch['coop_door_x']), lanept(row.anch['lot_x']), back((row.anch['lot_x'], 0), 18)]]
    her_lines(row, segs, [door_in, back((BX, 0), 4), back((row.anch['coop_door_x'], 0), 4), back((row.anch['lot_x'], 0), 18)])
    tree(row, 246, -SW + 10, 64, 22)
    street_lamp(row, 828, h=120)
    walker_by(row, 168, -30, ('light', 'ink', 't1', 'short'), arm='phone')
    cfg = dict(KS=13.2, AS=26, BS=14, pad=13, focal=1.1, sep=24)
    return compose('wide', 1200, [row], cfg, 22)

# ---------------------------------------------------------------- TWO ROWS: the same street in two halves
def build_rows(name, k, W, X0, cfg, gap, row_gap):
    _n[0] = 0
    r1 = Row(0, 392, X0, 0, k)
    slab(r1, [(0, 168, 'plaza'), (168, 392, 'lawn')])
    BX, HXc = 70, 276
    bank_place(r1, BX)
    home_place(r1, HXc)
    hd = r1.anch['home_door_x']
    door_in = back((hd, 0), 0)
    her_lines(r1, [[door_in, lanept(hd), lanept(BX), back((BX, 0), 4)], [lanept(hd), lanept(392)]], [door_in, back((BX, 0), 4)])
    r2 = Row(-6, 392, X0, 0, k)
    slab(r2, [(-6, 212, 'paving'), (212, 392, 'dirt')])
    CXc, LXc = 106, 306
    coop_place(r2, CXc)
    lot_place(r2, LXc)
    her_lines(r2, [[lanept(-6), lanept(r2.anch['coop_door_x']), back((r2.anch['coop_door_x'], 0), 4)],
                   [lanept(r2.anch['coop_door_x']), lanept(r2.anch['lot_x']), back((r2.anch['lot_x'], 0), 18)]],
              [back((r2.anch['coop_door_x'], 0), 4), back((r2.anch['lot_x'], 0), 18)])
    # row 1's Y0: its plates start at the top of the box
    return compose(name, W, [r1, r2], cfg, gap, row_gap)

wide = build_wide()
mid = build_rows('mid', 1, 500, 30, dict(KS=9.8, AS=19, BS=10.4, pad=10, focal=1.08, sep=18), 16, 22)
tall = build_rows('tall', .8, 400, 24, dict(KS=13, AS=20, BS=14, pad=11, focal=1.06, sep=10, margin=6), 14, 20)

LABEL = ('One street, and where one member&#8217;s money sits along it, each place with its sign. '
         'In the middle, the sample member D. Rivera&#8217;s home, its front wall cut away: she stands in her living room with her hand on her own safe. '
         'Its sign: Savings, $3,000.00. Only you can move it. '
         'Next door on the left, a bank. Its sign: Spendable, $1,240.00. Held at partner banks. '
         'Down the street, the Clear Co-op&#8217;s walk-up window, where a member takes a coin from D. Rivera&#8217;s stack in the pool. Its sign: Earn, $500.00. Lent to members. '
         'At the end, the lot where her future house is going up, framed about a third of the way. Its sign: Points, 4,812 of 15,000. Toward your home. '
         'A green line in the sidewalk runs from her front door to each of the other three.')
markup = (f'<figure class="sfp sf-hero-art" role="img" aria-label="{LABEL}" data-places>{wide}{mid}{tall}</figure>')

p = os.path.join(ROOT, 'sections', 'sf-hero.html')
html = open(p).read()
block = '<!-- @gen:places (gen/places.py) -->' + markup + '<!-- /@gen:places -->'
html = re.sub(r'<!-- @gen:places.*?<!-- /@gen:places -->', lambda m: block, html, flags=re.S)
open(p, 'w').write(html)
print('ok', len(markup))
