/* cp-order — pick a purchase, watch it split across cash, savings, cushion. */
(function () {
  const init = () => {
    const root = document.getElementById('cp-order');
    if (!root) return;
    const panel = root.querySelector('.co');
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const gsap = window.gsap;

    /* Sample balances, in cents. Chosen so only the largest purchase reaches the cushion. */
    const START = { cash: 4860, sav: 30000, cush: 50000 };
    const KEYS = ['cash', 'sav', 'cush'];
    const NAMES = { cash: 'cash', sav: 'savings', cush: 'cushion' };

    const split = (amt) => {
      const cash = Math.min(amt, START.cash); let rest = amt - cash;
      const sav = Math.min(rest, START.sav); rest -= sav;
      const cush = Math.min(rest, START.cush); rest -= cush;
      return { cash, sav, cush, short: rest };
    };
    const money = (c) => '$' + (Math.floor(c / 100)).toLocaleString('en-US') + '.' + String(c % 100).padStart(2, '0');

    const picks = [...root.querySelectorAll('.co-pick')];
    /* Check the arithmetic: every purchase is fully covered, sources add up, and the
       cushion is only ever drawn once savings are empty. */
    picks.forEach((b) => {
      const a = +b.dataset.amt, s = split(a);
      console.assert(s.cash + s.sav + s.cush === a && s.short === 0, 'cp-order: split does not add up', a, s);
      console.assert(s.cush === 0 || s.sav === START.sav, 'cp-order: cushion used while savings hold money', a, s);
      console.assert(b.querySelector('b').textContent === money(a), 'cp-order: chip label != amount', a);
    });
    console.assert(picks.filter((b) => split(+b.dataset.amt).cush > 0).length === 1, 'cp-order: only one purchase should reach the cushion');

    const q = (k) => root.querySelector(`[data-co="${k}"]`);
    const segs = Object.fromEntries(KEYS.map((k) => [k, root.querySelector(`.co-seg[data-k="${k}"]`)]));
    const pks = Object.fromEntries(KEYS.map((k) => [k, root.querySelector(`.co-pk[data-k="${k}"]`)]));
    const bar = root.querySelector('.co-bar');
    const shown = { cash: 0, sav: START.sav, cush: START.cush, amt: 0 };
    let current = null, tl = null;

    const setAmt = (c) => {
      const el = q('amt');
      el.innerHTML = '$' + Math.floor(c / 100).toLocaleString('en-US') + '<small>.' + String(c % 100).padStart(2, '0') + '</small>';
    };
    const setVals = () => KEYS.forEach((k) => { q(k).textContent = money(Math.round(shown[k])); });

    /* A segment too narrow for its label shows the label under the bar instead. */
    const fit = (s, a) => {
      const live = KEYS.filter((k) => s[k] > 0);
      const w = bar.clientWidth - (live.length - 1) * parseFloat(getComputedStyle(bar).getPropertyValue('--g'));
      KEYS.forEach((k) => {
        const seg = segs[k];
        const inner = seg.querySelector('.co-in');
        const tw = w * s[k] / a;
        seg.classList.toggle('tight', s[k] > 0 && tw < inner.offsetWidth + 28);
        seg.classList.toggle('end', k === live[live.length - 1] && live.length > 1);
      });
    };

    const line = (s) => {
      if (s.cush > 0) return `Savings ran out, so your cushion covered ${money(s.cush)}. Your next paycheck clears it.`;
      if (s.sav > 0) return 'Covered by cash and savings. Cushion untouched.';
      return 'Covered by cash. Savings and cushion untouched.';
    };

    const render = (btn, animate) => {
      if (btn === current) return;
      current = btn;
      picks.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      const a = +btn.dataset.amt, s = split(a);
      const after = { cash: START.cash - s.cash, sav: START.sav - s.sav, cush: START.cush - s.cush };

      q('name').textContent = btn.dataset.name;
      KEYS.forEach((k) => {
        const seg = segs[k];
        seg.classList.toggle('off', s[k] === 0);
        if (s[k] > 0) seg.style.flexGrow = s[k];
        seg.querySelectorAll('b').forEach((b) => { b.textContent = money(s[k]); });
        q(k + '-use').textContent = s[k] > 0 ? `Used ${money(s[k])} of ${money(START[k])}` : 'Untouched';
        pks[k].classList.toggle('is-idle', s[k] === 0);
        pks[k].classList.toggle('is-empty', after[k] === 0);
      });
      panel.classList.toggle('uses-cush', s.cush > 0);
      fit(s, a);
      q('line').textContent = line(s);
      q('sr').textContent = ` ${btn.dataset.name}, ${money(a)}: ` + KEYS.filter((k) => s[k] > 0).map((k) => `${money(s[k])} from ${NAMES[k]}`).join(', ') + '.';

      if (animate && gsap && !reduced) {
        /* Balances move one source at a time, so the readout never shows the cushion drawn while
           savings still hold money: refills go cushion, savings, cash; draws go cash, savings, cushion. */
        if (tl) tl.kill();
        tl = gsap.timeline({ onUpdate: setVals, onComplete: () => { Object.assign(shown, after); setVals(); } });
        const ups = ['cush', 'sav', 'cash'].filter((k) => after[k] > shown[k]);
        const downs = KEYS.filter((k) => after[k] < shown[k]);
        [...ups, ...downs].forEach((k) => tl.to(shown, { [k]: after[k], duration: 0.38, ease: 'power2.inOut' }));
        gsap.to(shown, { amt: a, duration: 0.8, ease: 'power3.out', overwrite: 'auto', onUpdate: () => setAmt(Math.round(shown.amt)), onComplete: () => setAmt(a) });
      } else {
        Object.assign(shown, after, { amt: a }); setVals(); setAmt(a);
      }
    };

    picks.forEach((b) => b.addEventListener('click', () => render(b, true)));
    /* Arrow keys move between purchases, like a segmented control. */
    root.querySelector('.co-picks').addEventListener('keydown', (e) => {
      const i = picks.indexOf(document.activeElement);
      if (i < 0) return;
      const d = (e.key === 'ArrowRight' || e.key === 'ArrowDown') ? 1 : (e.key === 'ArrowLeft' || e.key === 'ArrowUp') ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      const n = picks[(i + d + picks.length) % picks.length];
      n.focus(); render(n, true);
    });

    if (reduced) root.querySelectorAll('.co-seg').forEach((s) => { s.style.transition = 'none'; });
    render(picks.find((b) => b.getAttribute('aria-pressed') === 'true') || picks[0], false);
    let t;
    window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => { const a = +current.dataset.amt; fit(split(a), a); }, 120); });
    document.fonts && document.fonts.ready.then(() => { const a = +current.dataset.amt; fit(split(a), a); });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
