# Generates site/sections/story.html — one pinned phone, four screens, four steps.
# ---- Screens: authored at 390 x 844. Shared parts (.ax-*) live in css/base.css; story-only (.sx-*) in css/story.css.
# Sample member D. Rivera. Figures must match the hero Home screen (sections/hero.html).
status = '''<div class="a-status"><span>9:41</span><span class="hx-sys"><svg width="18" height="12"><use href="#i-sig"/></svg><span>5G</span><svg width="27" height="13"><use href="#i-bat"/></svg></span></div>'''
P = lambda d, w='1.7': f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
MASK = '<span class="ax-mask">····</span>'
ico = {
 'in':    f'<svg viewBox="0 0 20 20">{P("M10 3.5v9M6 8.5l4 4 4-4M4 16.5h12")}</svg>',
 'home':  '<svg viewBox="0 0 20 20"><use href="#i-home"/></svg>',
 'card':  f'<svg viewBox="0 0 20 20"><rect x="2.5" y="5" width="15" height="10.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/>{P("M2.5 8.5h15M5.5 12.5h3","1.6")}</svg>',
 'save':  f'<svg viewBox="0 0 20 20">{P("M4 6.5c0-1.4 2.7-2.5 6-2.5s6 1.1 6 2.5-2.7 2.5-6 2.5-6-1.1-6-2.5zM4 6.5v7c0 1.4 2.7 2.5 6 2.5s6-1.1 6-2.5v-7M4 10c0 1.4 2.7 2.5 6 2.5s6-1.1 6-2.5","1.6")}</svg>',
 'mark':  '<svg viewBox="0 0 20 20"><use href="#mark" x="2" y="2" width="16" height="16"/></svg>',
 'plus':  f'<svg viewBox="0 0 20 20">{P("M10 4v12M4 10h12","1.9")}</svg>',
 'send':  f'<svg viewBox="0 0 20 20">{P("M5.5 14.5l9-9M7.5 5.5h7v7","1.8")}</svg>',
 'move':  f'<svg viewBox="0 0 20 20">{P("M4 7.5h11.5M12.5 4.5l3 3-3 3M16 12.5H4.5M7.5 9.5l-3 3 3 3","1.7")}</svg>',
 'chev':  f'<svg class="ax-chev" viewBox="0 0 12 12">{P("M4.5 2.5L8 6l-3.5 3.5","1.5")}</svg>',
 'back':  f'<svg viewBox="0 0 20 20">{P("M12.5 4.5L7 10l5.5 5.5","2")}</svg>',
 'dd':    f'<svg viewBox="0 0 16 16">{P("M8 2.5v7.5M4.5 6.5L8 10l3.5-3.5M3 13.5h10","1.6")}</svg>',
 'bank':  f'<svg viewBox="0 0 20 20">{P("M3 8l7-4 7 4M4.5 8v6.5M8.5 8v6.5M11.5 8v6.5M15.5 8v6.5M3 16.5h14","1.6")}</svg>',
}
def bar(title, back=False, right=''):
    b = f'<span class="sx-back">{ico["back"]}</span>' if back else ''
    return f'<div class="a-bar sx-bar"><span class="sx-title">{b}{title}</span><span class="ax-bar-r">{right}<span class="a-ava">DR</span></span></div>'
NAV = ['Home', 'Savings', 'Earn', 'Card']
def nav(on, tier=''):
    tabs = ''.join(('<span class="on">' if t == on else '<span>') + t + '</span>' for t in NAV)
    return f'<div class="hx-fade"></div><div class="a-nav"><div class="a-navpill{(" " + tier) if tier else ""}">{tabs}</div><span class="a-fab">{ico["plus"]}</span></div>'
def ic(k, cls=''):            # glyph icon tile
    return f'<span class="ax-ico {cls}">{ico[k]}</span>'
def mono(t, cls=''):          # merchant monogram tile
    return f'<span class="ax-ico mono {cls}">{t}</span>'
def li(icon, title, sub, amt, when, amt_cls=''):
    return f'<div class="ax-li">{icon}<span class="ax-t"><b>{title}</b><span>{sub}</span></span><span class="ax-a"><b class="{amt_cls}">{amt}</b><span>{when}</span></span></div>'
def sec(label, link='See all'):
    return f'<div class="ax-sec"><span class="a-label">{label}</span><span class="ax-link">{link}</span></div>'
sq = lambda c='': f'<i class="ax-sq {c}"></i>'
def money(d, c):
    return f'{d}<small>.{c}</small>'
def seg(n_on, half=True):  # points toward 15,000: 1,000 a segment; 4,812 fills 4 and 81% of the 5th
    return ''.join('<i class="on"></i>' for _ in range(n_on)) + ('<i class="half"></i>' if half else '') + ''.join('<i></i>' for _ in range(15 - n_on - (1 if half else 0)))
def cycle(big=False):
    return f'''<div class="ax-card ax-cyc is-clear{" sx-cyc" if big else ""}"><div class="ax-m"><span class="a-label">To clear this cycle</span><span class="a-label">Days left</span><span class="ax-num ax-cyc-amt">{money("$0","00")}</span><span class="ax-cyc-n">12</span></div><div class="ax-f"><span class="ax-st">{sq("g")}All clear</span><span>Nothing carried</span></div></div>'''

screens = {}

# 01 SAVE — the balance, what it is made of, the home date, points arriving from savings.
screens['save'] = f'''{status}{bar('Savings', right=f'<span class="a-pillbtn sx-add">{ico["plus"]}Add</span>')}<div class="a-body">
<div class="ax-card sx-sav"><div class="ax-h"><span class="a-label">In savings</span><span class="ax-on"><i class="live"></i>Auto-save on</span></div>
<div class="ax-m"><div class="ax-num sx-hero">{money("$3,000","00")}</div>
<div class="sx-comp"><i class="c1" style="flex:3000"></i><i class="c2" style="flex:4812"></i><i class="c3" style="flex:500"></i></div>
<div class="sx-leg"><div><span class="sx-k"><i class="c1"></i>Cash</span><b>$3,000.00</b></div><div><span class="sx-k"><i class="c2"></i><i class="c3"></i>Vested · Vesting</span><b>$4,812 · $500</b></div></div></div>
<div class="ax-f"><span class="ax-st">{sq("g")}On track for <b class="sx-g">Jul 2029</b></span><span class="ax-go">Auto-save $500.00{ico["chev"]}</span></div></div>
{sec('Points from savings')}
<div class="ax-list">
{li(ic('mark','pend'),'Savings match',f'{sq("a")}Vesting · lands Dec 31','+500','Pending','m')}
{li(ic('mark','g'),'Savings match','Nov 1 deposit · held 30 days','+500','Dec 1','g')}
</div>
<div class="ax-card sx-next"><div class="ax-h"><span class="a-label">Toward your home</span><span class="ax-link">See all</span></div>
<div class="sx-spine"><div class="sx-sp is-done"><i></i><span>Income assurance</span><b>4,000</b></div><div class="sx-sp is-you"><i></i><span>You, today</span><b>4,812</b></div><div class="sx-sp"><i></i><span>Deposit assurance</span><b>8,000</b></div><div class="sx-sp"><i></i><span>Apply for your home</span><b>15,000</b></div></div></div>
</div>{nav('Savings')}'''

# 02 SPEND — the Clear Visa and the order it pays in; cash is empty before payday, so savings covers (free) and the cushion waits.
screens['spend'] = f'''{status}{bar('Card', right='<span class="ax-pill sx-on"><i class="live"></i>Card on</span>')}<div class="a-body">
<div class="sx-card"><div class="ccard"><svg class="ccard-mark" viewBox="0 0 336 336"><use href="#mark" width="336" height="336"/></svg><div class="ccard-in"><div class="ccard-top"><span class="ccard-brand"><svg><use href="#mark"/></svg>Clear</span><svg class="ccard-nfc"><use href="#i-nfc"/></svg></div><svg class="ccard-chip" viewBox="0 0 40 30"><use href="#i-chip"/></svg><div class="ccard-bottom"><div><div class="ccard-name">D. Rivera</div><div class="ccard-num">•••• 4471</div></div><div class="ccard-type">Clear<br>Money</div></div></div></div></div>
<div class="ax-card sx-order"><div class="ax-h"><span class="a-label">Pays in this order</span><span class="ax-st">{sq("g")}Savings covering</span></div>
<div class="sx-ords">
<div class="sx-ord is-done"><span class="sx-n">1</span><span class="sx-ot"><b>Your cash</b><span>Empty before payday</span></span><span class="sx-ov">$0.00</span></div>
<div class="sx-ord is-on is-g"><span class="sx-n">2</span><span class="sx-ot"><b>Your savings</b><span>Covering now, free</span></span><span class="sx-ov">$122.20<small>used</small></span></div>
<div class="sx-ord"><span class="sx-n">3</span><span class="sx-ot"><b>Your cushion</b><span>If savings run short</span></span><span class="sx-ov">$400.00<small>ready</small></span></div>
</div>
<div class="ax-f"><span>Clears from</span><span class="ax-go"><b>Chase {MASK}4471</b>{ico["chev"]}</span></div></div>
{sec('Recent')}
<div class="ax-list">
{li(mono('W'),'Walgreens',f'{sq("g")}From your savings, free','$84.20','Nov 27')}
{li(mono('S'),'Shell',f'{sq("g")}From your savings, free','$38.00','Nov 26')}
</div>
</div>{nav('Card', 'tier-g')}'''

# 03 CLEAR — the cycle, fully clear (green, no button); the paycheck cleared it on its own.
screens['clear'] = f'''{status}{bar('Cycle 11', back=True)}<div class="a-body">
{cycle(big=True)}
<div class="ax-slab sx-facts"><div class="ax-kv"><span class="a-label">Late fees</span><span class="ax-num">{money("$0","00")}</span></div><div class="ax-kv"><span class="a-label">Grace cycles</span><span class="ax-num">2<small class="sx-unit">left</small></span></div></div>
{sec('This cycle')}
<div class="ax-list">
{li(ic('in','g'),'Paycheck',f'{sq("g")}Cleared $122.20 on its own','+$1,940.00','Nov 28','g')}
{li(mono('W'),'Walgreens','Cleared · back in savings','$84.20','Nov 27')}
{li(mono('S'),'Shell','Cleared · back in savings','$38.00','Nov 26')}
</div>
<div class="ax-card sx-auto"><div class="ax-m sx-auto-m"><span class="ax-t"><b>Automatic clearing</b><span>Money that lands clears what you used</span></span><span class="ax-tog"></span></div>
<div class="ax-f"><span>Clears from</span><span class="ax-go"><b>Balance, then Chase {MASK}4471</b>{ico["chev"]}</span></div></div>
</div>{nav('Home')}'''

# 04 EARN — points from every source, progress to 15,000, protections unlocking.
prot = [('Cycle', 'Day 1', 'on'), ('Repair', '1,500', 'on'), ('Income', '4,000', 'on'), ('Deposit', '8,000', ''), ('Rent', '15,000', '')]
screens['earn'] = f'''{status}{bar('Earn')}<div class="a-body">
<div class="ax-card sx-cred"><div class="ax-h"><span class="a-label">Your points</span><span class="ax-st">{sq("g")}On track for <b class="sx-g">Jul 2029</b></span></div>
<div class="ax-m"><div class="sx-credrow"><span class="ax-num sx-hero">4,812</span><span class="sx-of">of 15,000</span></div><div class="a-seg">{seg(4)}</div></div>
<div class="ax-f"><span>Each point goes in at $1</span><span class="ax-go">10,188 to go{ico["chev"]}</span></div></div>
{sec('Recent points')}
<div class="ax-list">
{li(ic('home'),'Rent',f'<span class="ax-rate">2%</span>$1,650.00 on time','+33','Dec 1','g')}
{li(ic('mark','g'),'Savings match',f'<span class="ax-rate">1:1</span>$500.00 held 30 days','+500','Dec 1','g')}
{li(mono('MT'),"Mike's Tire",f'<span class="ax-rate">3%</span>Clear Partner · $940.00','+28','Nov 14','g')}
{li(ic('card'),'Clear Visa',f'<span class="ax-rate">1%</span>1 point per $100','+6','Nov 14','g')}
</div>
<div class="ax-card sx-prot"><div class="ax-h"><span class="a-label">Assurance</span><span class="ax-st">{sq("g")}3 of 5 on</span></div>
<div class="sx-track"><div class="sx-rail" style="--you:.5508"><div class="sx-line"><i></i></div>{''.join(f'<div class="sx-node{" is-on" if s else ""}" style="--x:{i/4}"><i></i><b>{n}</b><span>{c}</span></div>' for i, (n, c, s) in enumerate(prot))}</div></div>
<div class="ax-f"><span>Next: <b>Deposit assurance</b></span><span class="ax-go">3,188 to go{ico["chev"]}</span></div></div>
</div>{nav('Earn')}'''

steps = [
 ('save','01','Save','Save $1.<br> Get 1 point.','Every dollar that stays saved for 30 days earns a point toward a home.',[('1,500','points a month, max'),('30 days','to earn each point'),('Any time','to move it back')]),
 ('spend','02','Spend','Short on cash?<br> Covered.','The Clear Visa pays from your cash, then your savings, then your cushion.',[('1st','your cash'),('2nd','your savings, free'),('3rd','your cushion')]),
 ('clear','03','Clear','No due dates.<br> Just cycles.','Every 30 days your paycheck clears what you used. On its own.',[('$0','late fees'),('30 days','a cycle'),('2','grace cycles a year')]),
 ('earn','04','Earn','Every swipe<br> counts.','Spend like you already do. Every purchase earns points toward a home.',[('1%','everywhere'),('2%','rent and bills'),('3%','at Clear Partners')]),
]
keys=[t[0] for t in steps]
scr = lambda k, on=False: f'<div class="phone-screen app hx sx-scr{" is-on" if on else ""}" data-screen="{k}">{screens[k]}</div>'
def facts(fs): return '<ul class="st-facts">'+''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a,b in fs)+'</ul>'
def ey(n,e): return f'<p class="eyebrow st-ey"><span class="st-n">{n}</span>{e}</p>'
TONES={'save':'green','spend':'cobalt','clear':'ink','earn':'amber'}
o=['<section id="story" aria-label="How Clear Money works">']
o.append('  <div class="st-track" style="--n:4">')
o.append('    <div class="st-stage" data-on="save" data-head="green">')
o.append('      <div class="wrap st-in">')
o.append('        <div class="st-heads">'+''.join(f'<div class="st-head{" is-on" if i==0 else ""}">{ey(n,e)}<h2 class="display st-h">{h}</h2></div>' for i,(k,n,e,h,l,fs) in enumerate(steps))+'</div>')
o.append('        <div class="st-dev" aria-hidden="true"><div class="phone st-phone">'+''.join(scr(k,i==0) for i,k in enumerate(keys))+'</div></div>')
o.append('        <div class="st-leads">'+''.join(f'<div class="st-body{" is-on" if i==0 else ""}"><p class="st-lead">{l}</p>{facts(fs)}</div>' for i,(k,n,e,h,l,fs) in enumerate(steps))+'</div>')
o.append('      </div>')
o.append('      <div class="wrap st-prog-w"><ol class="st-prog" aria-hidden="true">'+''.join(f'<li data-k="{k}"><i></i><span>{n} {e}</span></li>' for (k,n,e,h,l,fs) in steps)+'</ol></div>')
o.append('    </div>')
o.append('  </div>')
o.append('  <div class="st-blocks">')
for k,n,e,h,l,fs in steps:
    o.append(f'    <article class="st-block" id="how-{k}" data-k="{k}" data-head="{TONES[k]}"><div class="wrap">{ey(n,e)}<h2 class="display st-h">{h}</h2><p class="st-lead">{l}</p>{facts(fs)}<div class="st-shot" aria-hidden="true"><div class="phone">{scr(k,True)}</div></div></div></article>')
o.append('  </div>')
o.append('</section>')
open('/home/claude/cm/site/sections/story.html','w').write('\n'.join(o)+'\n')
print('ok')
