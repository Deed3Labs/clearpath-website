/* Marquee (Designer A): clone the set until the strip covers the screen, then
   scroll by exactly one set width so the loop is seamless at any width. */
(function () {
  const start = () => {
    const root = document.getElementById('marquee');
    if (!root) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const track = root.querySelector('.mq-track');
    const set = root.querySelector('.mq-set');
    const SPEED = 70; // px per second
    const build = () => {
      track.querySelectorAll('.mq-set[aria-hidden]').forEach((n) => n.remove());
      const w = set.getBoundingClientRect().width;
      if (!w) return;
      const copies = Math.ceil(window.innerWidth / w) + 1;
      for (let i = 0; i < copies; i++) {
        const c = set.cloneNode(true);
        c.setAttribute('aria-hidden', 'true');
        track.appendChild(c);
      }
      track.style.setProperty('--mq-shift', -w + 'px');
      track.style.setProperty('--mq-dur', (w / SPEED).toFixed(2) + 's');
    };
    build();
    let t;
    let lastW = window.innerWidth;
    window.addEventListener('resize', () => {
      if (window.innerWidth === lastW) return;
      lastW = window.innerWidth;
      clearTimeout(t); t = setTimeout(build, 200);
    });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(build);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
