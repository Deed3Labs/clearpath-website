/* #er-yours — once, when the phone comes into view: the composition bar draws
   (pool, then bonds) and the "backs your limit" figure counts up to $1,250.00.
   Reduced motion or no GSAP: the end state, as authored. */
(function () {
  function init() {
    const root = document.getElementById('er-yours');
    if (!root) return;
    const segs = root.querySelectorAll('.eyy-comp i');
    const plus = root.querySelector('.eyy-plus');
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced || !window.gsap || !window.ScrollTrigger || !plus) return;

    const to = parseFloat(plus.dataset.to) || 0;
    const fmt = (v) => '+$' + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    gsap.set(segs, { scaleX: 0 });
    plus.textContent = fmt(0);

    const tl = gsap.timeline({ paused: true });
    tl.to(segs, { scaleX: 1, duration: 0.9, ease: 'power3.out', stagger: 0.18 }, 0);
    const n = { v: 0 };
    tl.to(n, { v: to, duration: 1.1, ease: 'power3.out', onUpdate: () => { plus.textContent = fmt(Math.round(n.v)); } }, 0.35);

    ScrollTrigger.create({ trigger: root.querySelector('.eyy-scr'), start: 'top 72%', once: true, onEnter: () => tl.play() });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
