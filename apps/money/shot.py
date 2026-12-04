#!/usr/bin/env python3
"""Screenshot a built page.
   python3 shot.py <page.html> <name> [--sel CSS] [--widths 1440,390] [--motion] [--full]
   Writes shots/<name>-<width>.png. Default: reduced motion (everything visible, no
   floats), viewport-height shot from the top of --sel (or the page). --full = whole
   element/page. --motion = real motion, scrolled through so reveals fire."""
import sys, os, asyncio
from playwright.async_api import async_playwright
import threading, functools, http.server, socketserver
args = sys.argv[1:]
page_path, name = os.path.abspath(args[0]), args[1]
sel = args[args.index('--sel') + 1] if '--sel' in args else None
widths = [int(w) for w in (args[args.index('--widths') + 1] if '--widths' in args else '1440,390').split(',')]
motion, full = '--motion' in args, '--full' in args
nohead = '--nohead' in args
dpr = float(args[args.index('--dpr') + 1]) if '--dpr' in args else None
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots'); os.makedirs(OUT, exist_ok=True)
SITE = os.path.dirname(page_path)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/%s' % (srv.server_address[1], os.path.basename(page_path))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w in widths:
            h = 900 if w > 800 else 844
            ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr or (1 if w > 800 else 2),
                                      reduced_motion='no-preference' if motion else 'reduce')
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            await pg.goto(URL)
            await pg.evaluate('document.fonts.ready')
            if nohead: await pg.add_style_tag(content='.site-head{position:static !important}')
            if motion:
                total = await pg.evaluate('document.body.scrollHeight')
                y = 0
                while y < total:
                    await pg.mouse.wheel(0, 600); y += 600; await pg.wait_for_timeout(120)
                await pg.evaluate('window.scrollTo(0,0)')
            await pg.wait_for_timeout(1400 if motion else 300)
            out = os.path.join(OUT, f'{name}-{w}.png')
            if sel:
                el = pg.locator(sel).first
                await el.scroll_into_view_if_needed()
                await pg.wait_for_timeout(900 if motion else 150)
                if full:
                    await el.screenshot(path=out)
                else:
                    box = await el.bounding_box()
                    await pg.screenshot(path=out, clip={'x': 0, 'y': box['y'] + await pg.evaluate('scrollY'), 'width': w, 'height': min(box['height'], h * 1.6)}, full_page=True)
            else:
                await pg.screenshot(path=out, full_page=full)
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            print(out, ('OVERFLOW-X scrollWidth=%d' % sw) if sw > w else 'ok', ('ERRORS: ' + ' | '.join(errs)) if errs else '')
            await ctx.close()
        await b.close()
asyncio.run(main())
