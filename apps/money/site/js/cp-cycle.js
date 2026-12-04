/* cp-cycle — plays one cycle once, when it scrolls into view:
   days tick 1 to 14, two swipes land, payday lands and sweeps back to clear them.
   Without motion (or without GSAP) the markup already shows the cleared end state. */
(function () {
  const run = () => {
    const fig = document.querySelector('#cp-cycle .cy');
    if (!fig || !window.gsap || !window.ScrollTrigger) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const $ = (s) => fig.querySelector(s);
    const cells = [...fig.querySelectorAll('.cy-c')];
    const dayEl = $('[data-cy-day]'), leftEl = $('[data-cy-left]'), amtEl = $('[data-cy-amt]');
    const [mkA, mkB] = fig.querySelectorAll('.cy-mk');
    const pay = $('.cy-pay'), sweep = $('.cy-sweep'), ax14 = $('.cy-ax-td');
    const SPEND = { 6: 84.20, 9: 122.20 };

    const money = (v) => {
      const c = Math.round(v * 100), d = Math.floor(c / 100).toLocaleString('en-US'), r = String(c % 100).padStart(2, '0');
      return '$' + d + '<small>.' + r + '</small>';
    };
    const amt = { v: 0 };
    const paintAmt = () => { amtEl.innerHTML = money(amt.v); };

    let shown = 0;
    const setDay = (d) => {
      if (d === shown) return; shown = d;
      dayEl.textContent = d; leftEl.textContent = 30 - d;
      cells.forEach((c, i) => {
        const n = i + 1;
        c.classList.toggle('on', n <= d);
        c.classList.toggle('td', n === d);
        c.classList.toggle('sp', n <= d && n in SPEND);
      });
    };

    /* start state: day 1, nothing spent, nothing cleared */
    fig.classList.remove('is-clear');
    cells.forEach((c) => c.classList.remove('cl', 'on', 'sp', 'td'));
    setDay(1); paintAmt(); ax14.classList.remove('on');
    gsap.set([mkA, mkB], { autoAlpha: 0, y: -10 });
    gsap.set(pay, { autoAlpha: 0, y: 8 });
    gsap.set(sweep, { scaleX: 0 });

    const T = 1.9;                                   // days 1 to 14
    const at = (d) => ((d - 1) / 13) * T;
    const day = { d: 1 };
    const tl = gsap.timeline({ paused: true, defaults: { ease: 'power3.out' } });
    tl.to(day, { d: 14, duration: T, ease: 'none', onUpdate: () => setDay(Math.round(day.d)) }, 0);
    [[mkA, 6], [mkB, 9]].forEach(([mk, d]) => {
      tl.to(mk, { autoAlpha: 1, y: 0, duration: .55 }, at(d));
      tl.to(amt, { v: SPEND[d], duration: .5, ease: 'power2.out', onUpdate: paintAmt }, at(d));
    });
    tl.call(() => ax14.classList.add('on'), null, T);
    tl.to(pay, { autoAlpha: 1, y: 0, duration: .6 }, T + .1);
    const S = T + .5, SD = .8;                        // the sweep runs back from day 14 to day 1
    tl.to(sweep, { scaleX: 1, duration: SD, ease: 'power2.inOut' }, S);
    cells.slice(0, 14).reverse().forEach((c, i) => tl.call(() => c.classList.add('cl'), null, S + (i / 13) * SD * .92));
    tl.to(amt, { v: 0, duration: SD, ease: 'power2.inOut', onUpdate: paintAmt }, S);
    tl.call(() => fig.classList.add('is-clear'), null, S + SD);

    ScrollTrigger.create({ trigger: fig, start: 'top 72%', once: true, onEnter: () => tl.play() });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
