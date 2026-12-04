# Flags any .box whose text is not centred in it, any text overflowing its box, and elements overlapping a .tag
import asyncio, functools, http.server, socketserver, threading, sys
from playwright.async_api import async_playwright
SITE='/home/claude/cm/site'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE)); threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_address[1],sys.argv[1])
JS='''() => { const out=[];
 document.querySelectorAll('.box').forEach(b=>{ const r=b.getBoundingClientRect(); if(!b.textContent.trim()) return;
   const rg=document.createRange(); rg.selectNodeContents(b); const t=rg.getBoundingClientRect();
   const dx=Math.abs((t.left+t.right)/2-(r.left+r.right)/2), dy=Math.abs((t.top+t.bottom)/2-(r.top+r.bottom)/2);
   const over = t.width>r.width+1 || t.height>r.height+1;
   if((dx>2&&!b.matches('.card'))||(dy>2&&!b.matches('.card'))||over) out.push(['off-centre/overflow', b.className, b.textContent.trim().slice(0,30), Math.round(dx), Math.round(dy), over]); });
 document.querySelectorAll('h1,h2,p,span,b,li,div.form').forEach(e=>{ if(e.scrollWidth>e.clientWidth+1 && getComputedStyle(e).overflow!=='visible') out.push(['clipped',e.className,e.textContent.trim().slice(0,30)]); });
 const tags=[...document.querySelectorAll('.tag')].map(t=>t.getBoundingClientRect());
 document.querySelectorAll('h1,h2,.pill,.form,.ey,.lead,.box,nav span,.cta').forEach(e=>{ const r=e.getBoundingClientRect(); tags.forEach(t=>{ if(r.left<t.right&&r.right>t.left&&r.top<t.bottom&&r.bottom>t.top) out.push(['under a tag', e.className||e.tagName, e.textContent.trim().slice(0,30)]); }); });
 out.push(['scrollWidth', document.documentElement.scrollWidth, innerWidth]);
 return out; }'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for w in [int(x) for x in sys.argv[2].split(',')]:
            pg=await (await b.new_context(viewport={'width':w,'height':900})).new_page()
            await pg.goto(URL); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
            print('==',w); [print(' ',x) for x in await pg.evaluate(JS)]
        await b.close()
asyncio.run(main())
