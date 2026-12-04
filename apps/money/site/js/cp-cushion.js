/* cp-cushion — the stair builds once, column by column, when it scrolls into view.
   Without motion (or without GSAP) the markup already shows the finished stair. */
(function () {
  const run = () => {
    const fig = document.querySelector('#cp-cushion .cu');
    if (!fig || !window.gsap || !window.ScrollTrigger) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const cols = [...fig.querySelectorAll('.cu-col')];
    const ticks = [...fig.querySelectorAll('.cu-c svg')];
    const stk = fig.querySelector('.cu-stk');

    gsap.set(fig.querySelectorAll('.cu-b'), { autoAlpha: 0, y: -18 });
    gsap.set(fig.querySelectorAll('.cu-tread'), { autoAlpha: 0, y: 6 });
    gsap.set(ticks, { scale: 0, autoAlpha: 0 });
    gsap.set(stk, { autoAlpha: 0, y: -12 });

    const tl = gsap.timeline({ paused: true, defaults: { ease: 'power3.out' } });
    const STEP = 0.18;
    cols.forEach((col, i) => {
      const t = i * STEP;
      tl.to(ticks[i], { scale: 1, autoAlpha: 1, duration: .4 }, t);
      tl.to(col.querySelectorAll('.cu-b'), { autoAlpha: 1, y: 0, duration: .45, stagger: .08 }, t + .05);
      const tread = col.querySelector('.cu-tread');
      if (tread) tl.to(tread, { autoAlpha: 1, y: 0, duration: .5 }, t + .3);
    });
    tl.to(stk, { autoAlpha: 1, y: 0, duration: .7 }, cols.length * STEP + .25);

    ScrollTrigger.create({ trigger: fig, start: 'top 72%', once: true, onEnter: () => tl.play() });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
