#!/usr/bin/env python3
"""Rewards hero art: a house drawn as an architect's front elevation. The blueprint is the whole house;
the built part rises from the ground to the member's share of 15,000 points. Two layers, one SVG:
  .bp   the blueprint — thin ink lines over the whole house, dashed where it is detail
  .bt   the built house — flat planes in the site's illustration palette, clipped to the build height
Ground is y=GROUND, the roof apex y=APEX; a level v sits at GROUND - v/15000 * (GROUND - APEX).
Writes into site/sections/rw-hero.html between the @gen:bp markers."""
import os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
VW, VH, GROUND, APEX = 560, 520, 496, 64
TOP = 42                                  # the viewBox starts here: just above the centre line's top
f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
H = GROUND - APEX
lvl = lambda v: GROUND - v / 15000 * H

# --- geometry (front elevation) ---
BX0, BX1, EAVE = 110, 450, 238          # body, eave line
RX0, RX1 = 88, 472                       # roof overhang
CX = (BX0 + BX1) / 2
CH = (372, 402, 104)                     # chimney x0, x1, top
PORCH = (140, 316, 392)                  # porch roof x0, x1, underside y
DOOR = (192, 240, 404)                   # door x0, x1, top
W_UP = [(146, 214, 276, 338), (346, 414, 276, 338)]          # upstairs windows x0, x1, y0, y1
W_DN = [(344, 422, 412, 470)]                                 # downstairs window
ATTIC = (CX, 178, 20)                                         # round attic window
STEPS = [(184, 248, 482, 489), (176, 256, 489, 496)]

def rect(x0, y0, x1, y1, cls, rx=0):
    r = f' rx="{f(rx)}"' if rx else ''
    return f'<rect class="{cls}" x="{f(x0)}" y="{f(y0)}" width="{f(x1-x0)}" height="{f(y1-y0)}"{r}/>'
def path(d, cls): return f'<path class="{cls}" d="{d}"/>'

roof = f'M{f(RX0)} {f(EAVE)}L{f(CX)} {f(APEX)}L{f(RX1)} {f(EAVE)}Z'
gable_in = f'M{f(BX0)} {f(EAVE)}L{f(CX)} {f(APEX + 22)}L{f(BX1)} {f(EAVE)}'

# ---------- built layer ----------
bt = []
bt.append(rect(BX0, EAVE, BX1, GROUND, 'b-wall'))
bt.append(path(gable_in + 'Z', 'b-wall'))
for y in range(int(EAVE) + 10, GROUND, 11):                     # lap siding
    bt.append(path(f'M{BX0} {y}H{BX1}', 'b-lap'))
for i in range(1, 9):                                             # gable shingles: staggered rows
    y = APEX + 22 + i * 17
    bt.append(path(f'M{f(CX - (y - APEX - 22) * 1.42)} {f(y)}H{f(CX + (y - APEX - 22) * 1.42)}', 'b-lap'))
bt.append(rect(BX0 - 4, GROUND - 16, BX1 + 4, GROUND, 'b-found'))
bt.append(rect(BX1 - 10, EAVE, BX1, GROUND - 16, 'b-shade'))     # corner board shade
bt.append(path(roof, 'b-roof'))
bt.append(path(f'M{f(RX0)} {f(EAVE)}L{f(CX)} {f(APEX)}L{f(RX1)} {f(EAVE)}L{f(RX1 - 8)} {f(EAVE + 8)}L{f(CX)} {f(APEX + 16)}L{f(RX0 + 8)} {f(EAVE + 8)}Z', 'b-fascia'))
bt.append(rect(CH[0], CH[2], CH[1], 150, 'b-brick'))
bt.append(rect(CH[0] - 3, CH[2] - 7, CH[1] + 3, CH[2], 'b-cap'))
for wx0, wx1, wy0, wy1 in W_UP + W_DN:
    bt.append(rect(wx0 - 5, wy0 - 5, wx1 + 5, wy1 + 7, 'b-trim'))
    bt.append(rect(wx0, wy0, wx1, wy1, 'b-glass'))
    bt.append(path(f'M{f((wx0+wx1)/2)} {wy0}V{wy1}', 'b-mull'))
    bt.append(rect(wx0 - 8, wy1 + 4, wx1 + 8, wy1 + 9, 'b-sill'))
ax, ay, ar = ATTIC
bt.append(f'<circle class="b-trim" cx="{f(ax)}" cy="{f(ay)}" r="{ar + 5}"/><circle class="b-glass" cx="{f(ax)}" cy="{f(ay)}" r="{ar}"/>'
          f'<path class="b-mull" d="M{f(ax - ar)} {f(ay)}H{f(ax + ar)}M{f(ax)} {f(ay - ar)}V{f(ay + ar)}"/>')
# porch: roof band, posts, the door
px0, px1, py = PORCH
bt.append(rect(px0 - 10, py - 14, px1 + 10, py, 'b-porch'))
bt.append(rect(px0 - 10, py - 14, px1 + 10, py - 10, 'b-fascia'))
for x in (px0, px1 - 12):
    bt.append(rect(x, py, x + 12, GROUND - 16, 'b-post'))
    bt.append(rect(x - 3, GROUND - 30, x + 15, GROUND - 16, 'b-pier'))
dx0, dx1, dy = DOOR
bt.append(rect(dx0 - 5, dy - 5, dx1 + 5, GROUND - 14, 'b-trim'))
bt.append(rect(dx0, dy, dx1, GROUND - 14, 'b-door'))
for k in range(3):
    bt.append(rect(dx0 + 8 + k * 12, dy + 9, dx0 + 15 + k * 12, dy + 28, 'b-dglass'))
bt.append(f'<circle class="b-knob" cx="{f(dx1 - 8)}" cy="{f(dy + 50)}" r="2.4"/>')
for x0, x1, y0, y1 in STEPS: bt.append(rect(x0, y0, x1, y1, 'b-step'))
bt.append(rect(150, GROUND - 26, 178, GROUND - 16, 'b-box'))      # a planter by the steps
for i in range(4): bt.append(f'<circle class="b-leaf" cx="{153 + i * 7}" cy="{GROUND - 28}" r="4.2"/>')

# ---------- blueprint layer ----------
bp = []
bp.append(path(roof, 'p-line'))
bp.append(path(gable_in, 'p-line'))
bp.append(rect(BX0, EAVE, BX1, GROUND, 'p-line'))
bp.append(path(f'M{CH[0]} 150V{CH[2]}H{CH[1]}V150', 'p-line'))
for wx0, wx1, wy0, wy1 in W_UP + W_DN:
    bp.append(rect(wx0 - 5, wy0 - 5, wx1 + 5, wy1 + 7, 'p-line'))
    bp.append(path(f'M{f((wx0+wx1)/2)} {wy0}V{wy1}', 'p-dash'))
bp.append(f'<circle class="p-line" cx="{f(ax)}" cy="{f(ay)}" r="{ar + 5}"/>')
bp.append(rect(px0 - 10, py - 14, px1 + 10, py, 'p-line'))
for x in (px0, px1 - 12): bp.append(rect(x, py, x + 12, GROUND - 16, 'p-line'))
bp.append(rect(dx0 - 5, dy - 5, dx1 + 5, GROUND - 14, 'p-line'))
bp.append(path(f'M{BX0} {EAVE}H{BX1}', 'p-dash'))
for y in (EAVE + 10, 330, 392):                                    # floor lines, dashed
    bp.append(path(f'M{BX0} {y}H{BX1}', 'p-dash'))
bp.append(path(f'M{f(CX)} {APEX - 18}V{GROUND + 14}', 'p-axis'))  # centre line

built_y = lvl(4812)
svg = (f'<svg class="rwb-art" viewBox="0 {TOP} {VW} {VH - TOP}" aria-hidden="true" focusable="false">'
       f'<defs><clipPath id="rwb-clip"><rect id="rwb-cliprect" x="0" y="{f(built_y)}" width="{VW}" height="{f(VH - built_y)}"/></clipPath></defs>'
       f'<path class="p-ground" d="M10 {GROUND}H{VW - 10}"/>'
       f'<g class="bp">{"".join(bp)}</g>'
       f'<g class="bt" clip-path="url(#rwb-clip)">{"".join(bt)}</g>'
       f'</svg>')
p = os.path.join(R, 'sections', 'rw-hero.html'); s = open(p).read()
s = re.sub(r'<!-- @gen:bp -->.*?<!-- @gen:bp:end -->', lambda m: '<!-- @gen:bp -->' + svg + '<!-- @gen:bp:end -->', s, flags=re.S)
open(p, 'w').write(s)
print('ok; build line at', f(built_y), 'levels', {v: f(lvl(v)) for v in (0, 1500, 4000, 8000, 15000)})
