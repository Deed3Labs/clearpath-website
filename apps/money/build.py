#!/usr/bin/env python3
"""Assemble the pages.
   python3 build.py                -> every page in PAGES (site/index.html, site/card.html, ...)
   python3 build.py hero marquee   -> site/preview-hero-marquee.html with just those sections
Each section is three optional files: sections/<id>.html, css/<id>.css, js/<id>.js.
A page's title and description replace the shell's; the nav link for the page gets aria-current."""
import sys, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site')
PAGES = {
  'index.html': dict(order=['hero', 'marquee', 'story', 'save', 'owned', 'join', 'footer'], nav=None,
                     title='Clear Money — Every dollar, closer to home',
                     desc='Spend, save and earn points toward a home of your own. Invite-only. Join the waitlist.'),
  'card.html':  dict(order=['cp-base', 'cp-hero', 'cp-order', 'cp-cycle', 'cp-cushion', 'cp-earn', 'cp-app', 'cp-partners', 'cp-faq', 'join', 'footer'], nav='card.html',
                     title='The Clear Visa — Clear Money',
                     desc='The card that clears itself. Pays from your cash, then your savings, then your cushion. Every swipe earns points toward a home.'),
  'rewards.html': dict(order=['cp-base', 'rw-hero', 'rw-rates', 'rw-path', 'rw-ladder', 'rw-home', 'rw-faq', 'join', 'footer'], nav='rewards.html',
                     title='Rewards — Clear Money',
                     desc='Save, spend and pay rent like you already do. It all earns points toward a home of your own. At 15,000 points, you can apply for a home.'),
  'earn.html': dict(order=['cp-base', 'er-hero', 'er-how', 'er-vs', 'er-yours', 'er-risk', 'er-members', 'er-faq', 'join', 'footer'], nav='earn.html',
                     title='Earn — Clear Money',
                     desc='Lend to the co-op from inside Clear. Your money covers other members\' purchases, and you earn as they clear. Members only.'),
  'safety.html': dict(order=['cp-base', 'sf-hero', 'sf-where', 'sf-yours', 'sf-traps', 'sf-backed', 'sf-security', 'sf-faq', 'join', 'footer'], nav='safety.html',
                     title='How it works — Clear Money',
                     desc='Where your money sits in Clear, what backs it, and who can touch it. Your savings stay in your own account.'),
  'help.html': dict(order=['cp-base', 'hp-hero', 'hp-topics', 'hp-answers', 'hp-never', 'hp-talk', 'join', 'footer'], nav='help.html',
                     title='FAQ — Clear Money',
                     desc='Answers about the waitlist, the Clear Visa, savings, points, Earn and clearing. If it isn\'t here, a real person is.'),
}
read = lambda p: open(os.path.join(ROOT, p)).read()
exists = lambda p: os.path.exists(os.path.join(ROOT, p))

def build(order, out, title=None, desc=None, nav=None):
    ids = [i for i in order if exists(f'sections/{i}.html')]
    css = ''.join(f'<link rel="stylesheet" href="css/{i}.css">\n' for i in ids if exists(f'css/{i}.css'))
    js = ''.join(f'<script src="js/{i}.js" defer></script>\n' for i in ids if exists(f'js/{i}.js'))
    body = '\n'.join(read(f'sections/{i}.html') for i in ids if i != 'footer')
    footer = read('sections/footer.html') if 'footer' in ids else ''
    page = read('shell.html').replace('{{CSS}}', css).replace('{{JS}}', js).replace('{{MAIN}}', body).replace('{{FOOTER}}', footer)
    if title: page = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', page, count=1)
    if desc: page = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', page, count=1)
    if nav: page = page.replace(f'href="{nav}"', f'href="{nav}" aria-current="page"')
    open(os.path.join(ROOT, out), 'w').write(page)
    print(os.path.join(ROOT, out), 'sections:', ids)

if sys.argv[1:]:
    allids = [i for p in PAGES.values() for i in p['order']]
    build([i for i in dict.fromkeys(allids) if i in sys.argv[1:]], 'preview-' + '-'.join(sys.argv[1:]) + '.html')
else:
    for out, p in PAGES.items(): build(p['order'], out, p['title'], p['desc'], p['nav'])
