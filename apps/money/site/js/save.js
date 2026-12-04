/* save — home-date calculator. Designer B. */
(function () {
  const init = () => {
    const root = document.getElementById('save');
    if (!root) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const GOAL = 15000, CAP = 1500, MAXN = Math.ceil(GOAL / 250) + 1; // 61 segments at most
    const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const now = new Date();
    const y0 = now.getFullYear(), m0 = now.getMonth();

    const seg = root.querySelector('.sv-seg');
    const thumb = root.querySelector('.sv-thumb');
    const radios = [...root.querySelectorAll('input[name="sv-amt"]')];
    const bar = root.querySelector('[data-sv="bar"]');
    const elMonths = root.querySelector('[data-sv="months"]');
    const elCredits = root.querySelector('[data-sv="points"]');
    const slots = { m: root.querySelector('[data-part="m"]'), y: root.querySelector('[data-part="y"]') };

    /* Build every possible month once; the bar only grows and shrinks them. */
    const segs = [];
    for (let i = 0; i < MAXN; i++) {
      const s = document.createElement('i');
      const m = (m0 + i) % 12;
      if (m === 0 && i > 0) { const b = document.createElement('b'); b.textContent = y0 + Math.floor((m0 + i) / 12); s.appendChild(b); }
      bar.appendChild(s); segs.push(s);
    }

    const calc = (amt) => {
      const months = Math.ceil(GOAL / Math.min(amt, CAP)) + 1;
      const t = m0 + months;
      return { months, mon: MON[t % 12], year: String(y0 + Math.floor(t / 12)), points: Math.min(amt, CAP) };
    };

    const fmt = (n) => Math.round(n).toLocaleString('en-US');
    const tweens = new WeakMap();
    const tweenNum = (el, to) => {
      const from = +el.dataset.v || +el.textContent.replace(/,/g, '') || 0;
      el.dataset.v = to;
      if (reduced || from === to) { el.textContent = fmt(to); return; }
      cancelAnimationFrame(tweens.get(el));
      const t0 = performance.now(), d = 700;
      const step = (t) => {
        const p = Math.min(1, (t - t0) / d), e = 1 - Math.pow(1 - p, 3);
        el.textContent = fmt(from + (to - from) * e);
        if (p < 1) tweens.set(el, requestAnimationFrame(step));
      };
      tweens.set(el, requestAnimationFrame(step));
    };

    /* Date parts roll like a counter: up when the date moves later, down when sooner. */
    const roll = (slot, text, dir) => {
      const cur = slot.querySelector('.sv-cur');
      if (!cur || cur.textContent === text) return;
      if (reduced || !slot.animate) { cur.textContent = text; return; }
      slot.querySelectorAll('.sv-old').forEach((o) => o.remove());
      const w0 = slot.offsetWidth;
      const next = document.createElement('span');
      next.className = 'sv-cur'; next.textContent = text;
      cur.className = 'sv-old';
      slot.appendChild(next);
      const cs = getComputedStyle(slot);
      const w1 = next.offsetWidth + parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight); // the slot's width includes its padding
      const opt = { duration: 650, easing: 'cubic-bezier(.16,1,.3,1)' };
      slot.animate([{ width: w0 + 'px' }, { width: w1 + 'px' }], opt);
      next.animate([{ transform: `translateY(${dir * 100}%)`, opacity: 0 }, { transform: 'none', opacity: 1 }], opt);
      cur.animate([{ transform: 'none', opacity: 1 }, { transform: `translateY(${-dir * 100}%)`, opacity: 0 }], opt)
        .onfinish = () => cur.remove();
    };

    const placeThumb = () => {
      const on = radios.find((r) => r.checked);
      if (!on) return;
      const lab = on.parentElement;
      const tx = lab.offsetLeft;
      thumb.style.width = lab.offsetWidth + 'px';
      thumb.style.setProperty('--tx', tx + 'px');
    };

    let last = null;
    const render = (amt, first) => {
      const r = calc(amt);
      const dir = last && r.months < last.months ? -1 : 1;
      segs.forEach((s, i) => {
        s.classList.toggle('off', i >= r.months);
        s.classList.toggle('land', i === r.months - 1);
        s.style.transitionDelay = first || reduced ? '0s' : (Math.abs(i - (last ? last.months : 0)) * 0.006).toFixed(3) + 's';
      });
      if (first) { slots.m.querySelector('.sv-cur').textContent = r.mon; slots.y.querySelector('.sv-cur').textContent = r.year;
        elMonths.textContent = r.months; elMonths.dataset.v = r.months; elCredits.textContent = fmt(r.points); elCredits.dataset.v = r.points; }
      else { roll(slots.m, r.mon, dir); roll(slots.y, r.year, dir); tweenNum(elMonths, r.months); tweenNum(elCredits, r.points); }
      last = r;
    };

    radios.forEach((r) => r.addEventListener('change', () => { placeThumb(); render(+r.value); }));
    /* No sliding on first paint. */
    thumb.style.transition = 'none';
    placeThumb();
    render(+radios.find((r) => r.checked).value, true);
    requestAnimationFrame(() => requestAnimationFrame(() => { thumb.style.transition = ''; }));
    if ('ResizeObserver' in window) new ResizeObserver(placeThumb).observe(seg);
    if (document.fonts) document.fonts.ready.then(placeThumb);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
