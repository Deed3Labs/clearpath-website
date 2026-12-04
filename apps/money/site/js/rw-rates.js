/* rw-rates — each worked example draws its arrow and counts its points up once, as its row arrives.
   The arithmetic is checked here so the page never shows a wrong number. */
(function () {
  /* whole points, rounded down. Save: $1 saved 30 days = 1 point, up to 1,500 a month. */
  const RULES = {
    save: (cents) => Math.min(Math.floor(cents / 100), 1500),
    partners: (cents) => Math.floor((cents * 3) / 10000),
    rent: (cents) => Math.floor((cents * 2) / 10000),
    card: (cents) => Math.floor(cents / 10000),
  };
  const money = (cents) => '$' + Math.floor(cents / 100).toLocaleString('en-US') + '.' + String(cents % 100).padStart(2, '0');
  const ease = (p) => 1 - Math.pow(1 - p, 3);   // power3.out

  const run = () => {
    const exs = [...document.querySelectorAll('#rw-rates .rw-ex')];
    exs.forEach((ex) => {
      const cents = +ex.dataset.cents, want = RULES[ex.dataset.ex](cents), cr = ex.querySelector('.rw-ex-cr');
      console.assert(ex.querySelector('.rw-ex-amt').textContent === money(cents), 'rw-rates: amount reads ' + money(cents));
      console.assert(+cr.dataset.cr === want && cr.textContent === '+' + want, 'rw-rates: ' + ex.dataset.ex + ' earns ' + want);
    });
    console.assert(RULES.save(50000) === 500 && RULES.partners(20000) === 6 && RULES.rent(165000) === 33 && RULES.card(181240) === 18,
      'rw-rates: 500 / 6 / 33 / 18');

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;

    const play = (ex) => {
      const cr = ex.querySelector('.rw-ex-cr'), n = +cr.dataset.cr, D = 900;
      ex.classList.remove('is-pre');
      const t0 = performance.now() + 200;
      const step = (now) => {
        const p = Math.max(0, Math.min(1, (now - t0) / D));
        cr.textContent = '+' + Math.round(n * ease(p));
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (!e.isIntersecting) return;
      io.unobserve(e.target); play(e.target);
    }), { rootMargin: '0px 0px -12% 0px', threshold: 0.6 });
    exs.forEach((ex) => {
      ex.classList.add('is-pre');
      ex.querySelector('.rw-ex-cr').textContent = '+0';
      io.observe(ex);
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
