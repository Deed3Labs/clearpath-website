/* rw-hero — the blueprint house builds as you scroll: the built layer rises from the ground to the member's
   4,812 of 15,000, the build line and its count rise with it, and each level on the scale switches on as
   the build passes it. Without motion (or JS) the markup is the finished state. */
(function () {
  const run = () => {
    const m = document.querySelector('#rw-hero [data-rwb]');
    if (!m) return;
    const MAX = 15000, N = +m.dataset.n, VH = 520, GROUND = 496, APEX = 64, TOP = 42;   /* viewBox: 0 TOP 560 VH-TOP */
    const yOf = (v) => GROUND - v / MAX * (GROUND - APEX);
    const fmt = (v) => Math.round(v).toLocaleString('en-US');
    const stage = m.querySelector('.rwb-stage'), clip = m.querySelector('#rwb-cliprect');
    const nEl = m.querySelector('[data-rwb-n]'), goEl = m.querySelector('[data-rwb-go]');
    const toks = [...m.querySelectorAll('.rcs')], track = m.querySelector('.rcp-track'), n2 = m.querySelector('[data-rwb-n2]');
    const STOPS = [0, 1500, 4000, 8000, 15000];
    const pos = (n) => { if (n >= MAX) return [1, 3]; let i = 0; while (n >= STOPS[i + 1]) i++; return [(i + (n - STOPS[i]) / (STOPS[i + 1] - STOPS[i])) / 4, i]; };
    console.assert(N === 4812 && MAX - N === 10188, 'rw-hero: 4,812 of 15,000, 10,188 to go');
    console.assert(Math.abs(+clip.getAttribute('y') - yOf(N)) < .1, 'rw-hero: built layer stops at 4,812');
    console.assert(Math.abs(parseFloat(stage.style.getPropertyValue('--b')) - (yOf(N) - TOP) / (VH - TOP) * 100) < .01, 'rw-hero: build line at 4,812');
    console.assert(Math.abs(pos(N)[0] - parseFloat(track.style.getPropertyValue('--p'))) < .001, 'rw-hero: timeline at 4,812');
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const chips = [...m.querySelectorAll('.rwb-chip')];
    const set = (v) => {
      const y = yOf(v);
      clip.setAttribute('y', y.toFixed(2)); clip.setAttribute('height', (VH - y).toFixed(2));
      stage.style.setProperty('--b', ((y - TOP) / (VH - TOP) * 100).toFixed(3) + '%');
      nEl.textContent = fmt(v); goEl.textContent = fmt(MAX - v);
      const [pp, i] = pos(v);
      track.style.setProperty('--p', pp.toFixed(4)); track.style.setProperty('--pa', (i / 4).toFixed(4)); track.style.setProperty('--pb', ((i + 1) / 4).toFixed(4));
      const ni = STOPS.findIndex((x) => x > v);
      toks.forEach((t, k) => { t.classList.toggle('is-on', STOPS[k] <= v); t.classList.toggle('is-next', k === ni); });
      n2.textContent = fmt(v);
    };
    set(0); chips.forEach((c) => { c.style.opacity = 0; c.style.transform = 'translateY(12px)'; c.style.transition = 'opacity .5s var(--ease), transform .7s var(--ease)'; });

    /* Scroll builds it. From the top of the page to the moment the house's foot is three-quarters of the way
       down the screen, the build rises from 0 to the member's 4,812; scrolling back takes it down again.
       The shown value eases toward the scroll target, so a flick of the wheel still reads as a build. */
    let end = 1, target = 0, shown = 0, raf = 0;
    const measure = () => {
      const r = m.getBoundingClientRect();
      end = Math.max(220, r.bottom + scrollY - innerHeight * 0.78);
    };
    const onScroll = () => { target = Math.max(0, Math.min(1, scrollY / end)); if (!raf) raf = requestAnimationFrame(step); };
    const step = () => {
      shown += (target - shown) * 0.16;
      if (Math.abs(target - shown) < 0.0008) shown = target;
      set(N * shown);
      chips.forEach((c, i) => { const on = shown > 0.35 + i * 0.25; c.style.opacity = on ? 1 : 0; c.style.transform = on ? 'none' : 'translateY(12px)'; });
      raf = shown === target ? 0 : requestAnimationFrame(step);
    };
    measure(); onScroll();
    addEventListener('scroll', onScroll, { passive: true });
    addEventListener('resize', () => { measure(); onScroll(); });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
