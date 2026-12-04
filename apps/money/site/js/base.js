/* Clear Money — shared behaviour. Sections add their own js/<section>.js. */
(function () {
  const doc = document.documentElement;
  doc.classList.remove('no-js');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) doc.classList.add('reduced');

  /* Phones: scale the 390 x 844 screen to whatever width the device is drawn at. */
  const sizePhone = (el) => el.style.setProperty('--k', (el.getBoundingClientRect().width / 412).toFixed(5));
  const phones = document.querySelectorAll('.phone');
  if ('ResizeObserver' in window) {
    const ro = new ResizeObserver((entries) => entries.forEach((e) => sizePhone(e.target)));
    phones.forEach((p) => ro.observe(p));
  }
  phones.forEach(sizePhone);

  /* Mobile menu sheet. */
  const sheet = document.getElementById('sheet');
  const openBtn = document.querySelector('[data-open-sheet]');
  if (sheet && openBtn) {
    const set = (open) => {
      sheet.hidden = !open;
      openBtn.setAttribute('aria-expanded', String(open));
      document.body.style.overflow = open ? 'hidden' : '';
      if (open) sheet.querySelector('a, button')?.focus();
    };
    openBtn.addEventListener('click', () => set(true));
    sheet.querySelectorAll('[data-close-sheet]').forEach((b) => b.addEventListener('click', () => set(false)));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !sheet.hidden) set(false); });
  }

  /* Header gains a hairline once the page scrolls. */
  const head = document.querySelector('.site-head');
  if (head) {
    /* The header takes the colour of whatever section sits under it
       (any element with data-head="green|cobalt|ink|amber"; paper otherwise). */
    const toned = () => [...document.querySelectorAll('[data-head]')];
    let tone = '';
    const onScroll = () => {
      head.classList.toggle('scrolled', window.scrollY > 8);
      const y = head.getBoundingClientRect().bottom + 1;   // the line just under the header: at the top of the page that is the hero
      let t = 'paper';
      for (const el of toned()) {
        if (!el.offsetHeight) continue;            // hidden at this width
        const r = el.getBoundingClientRect();
        if (r.top <= y && r.bottom > y) t = el.dataset.head;
      }
      if (t !== tone) { tone = t; head.dataset.tone = t; }
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    document.addEventListener('head:retone', onScroll);
  }

  /* Waitlist forms: mock submit for the prototype. */
  document.querySelectorAll('form.waitlist').forEach((f) => !f.closest('[data-wl]') && f.addEventListener('submit', (e) => {
    e.preventDefault();
    const note = f.parentElement.querySelector('[data-waitlist-note]');
    if (note) note.textContent = "You're on the list. Your invite comes by email.";
    f.querySelector('input')?.blur();
  }));

  if (reduced || !window.gsap) {
    document.querySelectorAll('[data-reveal]').forEach((el) => { el.style.opacity = 1; el.style.transform = 'none'; });
    window.ClearMotion = { reduced: true };
    return;
  }

  gsap.registerPlugin(ScrollTrigger);

  /* Reveal: anything with [data-reveal] rises in when it enters.
     Siblings sharing a [data-reveal-group] parent stagger. */
  document.querySelectorAll('[data-reveal]').forEach((el) => {
    if (el.parentElement && el.parentElement.hasAttribute('data-reveal-group')) return;
    gsap.to(el, { opacity: 1, y: 0, duration: 0.9, ease: 'power3.out', delay: +(el.dataset.revealDelay || 0),
      scrollTrigger: { trigger: el, start: 'top 88%', once: true } });
  });
  document.querySelectorAll('[data-reveal-group]').forEach((g) => {
    const items = g.querySelectorAll(':scope > [data-reveal]');
    gsap.to(items, { opacity: 1, y: 0, duration: 0.9, ease: 'power3.out', stagger: 0.08,
      scrollTrigger: { trigger: g, start: 'top 85%', once: true } });
  });

  /* Pointer parallax: inside [data-parallax], children with data-depth="n" drift n px.
     Desktop pointers only; touch devices keep the float animation alone. */
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.querySelectorAll('[data-parallax]').forEach((stage) => {
      const layers = [...stage.querySelectorAll('[data-depth]')].map((el) => ({
        el, d: +el.dataset.depth,
        x: gsap.quickTo(el, 'x', { duration: 0.9, ease: 'power3.out' }),
        y: gsap.quickTo(el, 'y', { duration: 0.9, ease: 'power3.out' }),
      }));
      stage.addEventListener('pointermove', (e) => {
        const r = stage.getBoundingClientRect();
        const px = ((e.clientX - r.left) / r.width - 0.5) * 2;
        const py = ((e.clientY - r.top) / r.height - 0.5) * 2;
        layers.forEach((l) => { l.x(px * l.d); l.y(py * l.d * 0.6); });
      });
      stage.addEventListener('pointerleave', () => layers.forEach((l) => { l.x(0); l.y(0); }));
    });
  }

  window.ClearMotion = { reduced: false, gsap, ScrollTrigger };
})();
