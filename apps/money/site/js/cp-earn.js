/* cp-earn — the month's points receipt: checks its own arithmetic, then prints once on scroll. */
(function () {
  const init = () => {
    const root = document.getElementById('cp-earn');
    if (!root) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const num = (s) => +String(s).replace(/[^0-9.]/g, '');
    const cents = (s) => Math.round(num(s) * 100);
    const fmt = (n) => n.toLocaleString('en-US');

    /* Arithmetic check. Spend earns per $100 at its rate (1% = 1 point per $100), whole points only.
       Savings match: 1 point per $1 held 30 days, capped at 1,500 a month. */
    const MATCH_CAP = 1500;
    let total = 0;
    root.querySelectorAll('.ce-line').forEach((tr) => {
      const c = +tr.dataset.cents, rate = tr.dataset.rate, cells = tr.querySelectorAll('td');
      console.assert(cents(cells[0].textContent) === c, 'cp-earn: amount label', tr);
      const points = rate === 'match' ? Math.min(Math.floor(c / 100), MATCH_CAP) : Math.floor(c * +rate / 10000);
      console.assert(num(cells[2].textContent) === points, 'cp-earn: points', tr, points);
      const g = tr.dataset.group;
      if (g) {
        const parts = [...root.querySelectorAll(`.ce-sub[data-of="${g}"]`)].reduce((a, s) => a + +s.dataset.cents, 0);
        console.assert(parts === c, 'cp-earn: group parts', g, parts, c);
        root.querySelectorAll(`.ce-sub[data-of="${g}"]`).forEach((s) => console.assert(cents(s.querySelector('td').textContent) === +s.dataset.cents, 'cp-earn: sub label', s));
      }
      total += points;
    });
    const q = (k) => root.querySelector(`[data-ce="${k}"]`);
    const prev = num(q('prev').textContent);
    console.assert(fmt(total) === q('sum').textContent && fmt(total) === q('total').textContent, 'cp-earn: total', total);
    console.assert(fmt(prev + total) === q('new').textContent && q('new').textContent === q('bal').textContent && prev + total === 4812, 'cp-earn: balance', prev + total);

    /* Print: the paper feeds down out of the slot, once. */
    const paper = root.querySelector('.ce-shadow');
    if (reduced || !window.gsap || !window.ScrollTrigger) return;
    gsap.set(paper, { yPercent: -100 });
    gsap.to(paper, {
      yPercent: 0, duration: 2.2, ease: 'power2.inOut',
      scrollTrigger: { trigger: root.querySelector('.ce-printer'), start: 'top 78%', once: true },
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
