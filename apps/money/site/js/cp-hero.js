/* cp-hero — the Clear Visa settles in on load, the two stickers follow.
   On desktop pointers the card tilts toward the pointer (eased, at most 7deg),
   its sheen and edge follow, and the shadow on the cobalt moves away.
   Reduced motion: the CSS end state, no tilt. */
(function () {
  const start = () => {
    const root = document.querySelector('#cp-hero .cph');
    if (!root) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced || !window.gsap) return;

    const card = root.querySelector('.cph-in');
    const tags = root.querySelectorAll('.cph-tag-in');

    /* Entrance: the card rises and turns into its pose while it stands up
       from lying back (--erx), then the stickers land. */
    const tl = gsap.timeline({ delay: 0.15 });
    tl.fromTo(card, { opacity: 0, y: 90, rotation: 10, scale: 0.96 },
                    { opacity: 1, y: 0, rotation: 0, scale: 1, duration: 1.05, ease: 'expo.out' }, 0)
      .fromTo(root, { '--erx': '26deg' }, { '--erx': '0deg', duration: 1.15, ease: 'expo.out' }, 0)
      .fromTo(tags, { opacity: 0, y: 16, scale: 0.94 },
                    { opacity: 1, y: 0, scale: 1, duration: 0.75, ease: 'power3.out', stagger: 0.14 }, 0.6);
    setTimeout(() => { if (tl.progress() < 1) tl.progress(1); }, 3500);

    /* Pointer tilt: desktop pointers only. */
    if (!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;
    const hero = document.getElementById('cp-hero');
    const stage = root.querySelector('.cph-stage');
    const cur = { x: 0, y: 0 }, tgt = { x: 0, y: 0 };
    let raf = 0;
    const clamp = (v) => Math.max(-1, Math.min(1, v));
    const apply = () => {
      const { x, y } = cur, s = root.style;
      s.setProperty('--ry', (x * 7).toFixed(3) + 'deg');
      s.setProperty('--rx', (-y * 5).toFixed(3) + 'deg');
      s.setProperty('--ex', (2 - x * 3).toFixed(2) + 'px');
      s.setProperty('--ey', (5 - y * 2).toFixed(2) + 'px');
      s.setProperty('--sx', (34 + x * 26).toFixed(2) + '%');
      s.setProperty('--shx', (-x * 12).toFixed(2) + 'px');
      s.setProperty('--shy', (-y * 8).toFixed(2) + 'px');
      s.setProperty('--px', x.toFixed(4));
      s.setProperty('--py', y.toFixed(4));
    };
    const tick = () => {
      cur.x += (tgt.x - cur.x) * 0.075;
      cur.y += (tgt.y - cur.y) * 0.075;
      apply();
      if (Math.abs(tgt.x - cur.x) > 0.001 || Math.abs(tgt.y - cur.y) > 0.001) raf = requestAnimationFrame(tick);
      else raf = 0;
    };
    const go = () => { if (!raf) raf = requestAnimationFrame(tick); };
    hero.addEventListener('pointermove', (e) => {
      const r = stage.getBoundingClientRect();
      tgt.x = clamp((e.clientX - (r.left + r.width / 2)) / (r.width * 0.75));
      tgt.y = clamp((e.clientY - (r.top + r.height / 2)) / (r.height * 0.75));
      go();
    });
    hero.addEventListener('pointerleave', () => { tgt.x = 0; tgt.y = 0; go(); });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
