/* rw-ladder — the rail fills in ink as the ladder scrolls by (scrubbed), node
   by node, up to the sample member's place between 4,000 and 8,000; rungs it
   passes turn solid, then the "D. Rivera · 4,812" marker lands (a class, so it never sits half-faded).
   Without motion (or without GSAP) the markup already shows that end state. */
(function () {
  const run = () => {
    const rl = document.querySelector('#rw-ladder [data-rl]');
    if (!rl || !window.gsap || !window.ScrollTrigger) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const rungs = [...rl.querySelectorAll('.rl-rung')];
    const here = rungs.findIndex((r) => r.classList.contains('is-here'));
    if (here < 0) return;
    const fills = rungs.slice(0, here + 1).map((r) => r.querySelector('.rl-fill'));
    const you = rl.querySelector('.rl-you');

    /* start: day one is always unlocked; everything above it waits for the fill */
    rungs.forEach((r, i) => r.classList.toggle('is-on', i === 0));
    gsap.set(fills, { scaleY: 0 });
    rl.classList.add('rl-anim');                      // marker waits (css) until the fill reaches it

    /* durations follow each segment's height so the fill moves at one speed */
    const lens = fills.map((f) => Math.max(1, f.getBoundingClientRect().height || f.parentElement.getBoundingClientRect().height));
    const total = lens.reduce((a, b) => a + b, 0);
    const tl = gsap.timeline({ defaults: { ease: 'none' } });
    let t = 0;
    const marks = [];
    fills.forEach((f, i) => {
      const d = lens[i] / total;
      tl.to(f, { scaleY: 1, duration: d }, t);
      t += d;
      marks.push(t);                                  // the fill reaches the next node (or the marker) here
    });

    const sync = () => {
      const p = tl.time();
      rungs.forEach((r, i) => { if (i > 0 && i <= here) r.classList.toggle('is-on', p >= marks[i - 1] - .002); });
      rl.classList.toggle('is-set', p >= t - .004);
    };
    tl.eventCallback('onUpdate', sync);

    ScrollTrigger.create({
      trigger: rl.querySelector('.rl-list'), start: 'top 82%',
      endTrigger: you, end: 'center 78%',
      scrub: .6, animation: tl,
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
