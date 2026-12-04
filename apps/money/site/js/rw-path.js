/* rw-path — "When could you apply?" Four sliders feed one date.
   Same date model as the home page's save calculator (js/save.js):
   months = ceil(15000 / points a month) + 1, counted from this month. */
(function () {
  const GOAL = 15000, CAP = 1500, YEARS = 10;
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  /* ---------- model (pure) ---------- */
  const creditsOf = (v) => ({
    save: Math.min(v.save, CAP),               // $1 saved 30 days = 1 point, up to 1,500 a month
    rent: Math.floor(v.rent * 2 / 100),        // 2%
    card: Math.floor(v.card / 100),            // 1 point per $100
    partners: Math.floor(v.partners * 3 / 100) // 3%
  });
  const monthsFor = (perMonth) => (perMonth > 0 ? Math.ceil(GOAL / perMonth) + 1 : Infinity);
  const dateAt = (months, y0, m0) => { const t = m0 + months; return { mon: MON[t % 12], year: String(y0 + Math.floor(t / 12)) }; };
  const model = (v, y0, m0) => {
    const c = creditsOf(v);
    const total = c.save + c.rent + c.card + c.partners;
    const months = monthsFor(total), alone = monthsFor(c.save);
    return { c, total, months, alone, sooner: isFinite(alone) && isFinite(months) ? alone - months : 0,
      date: isFinite(months) ? dateAt(months, y0, m0) : null };
  };

  /* The defaults must agree with the brief and with the home page (Dec 2026 start). */
  (() => {
    const d = model({ save: 500, card: 1800, rent: 1850, partners: 200 }, 2026, 11);
    console.assert(d.c.save === 500 && d.c.rent === 37 && d.c.card === 18 && d.c.partners === 6, 'rw-path: points by source', d.c);
    console.assert(d.total === 561, 'rw-path: 561 points a month', d.total);
    console.assert(d.months === 28 && d.date.mon === 'Apr' && d.date.year === '2029', 'rw-path: Apr 2029', d);
    console.assert(d.alone === 31 && d.sooner === 3, 'rw-path: 3 months sooner', d);
    const home = dateAt(monthsFor(500), 2026, 11);
    console.assert(home.mon === 'Jul' && home.year === '2029', 'rw-path: home page agrees (auto-save $500.00 -> Jul 2029)', home);
    const none = model({ save: 0, card: 0, rent: 0, partners: 0 }, 2026, 11);
    console.assert(none.total === 0 && none.date === null && none.sooner === 0, 'rw-path: empty state', none);
    const max = model({ save: 1500, card: 4000, rent: 3500, partners: 1000 }, 2026, 11);
    console.assert(max.total === 1640 && max.months === 11, 'rw-path: max', max);
  })();

  const init = () => {
    const root = document.getElementById('rw-path');
    if (!root) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const now = new Date();
    const y0 = now.getFullYear(), m0 = now.getMonth();

    const panel = root.querySelector('.rp-panel');
    const inputs = [...root.querySelectorAll('input[data-rp]')];
    const outs = Object.fromEntries([...root.querySelectorAll('[data-rp-out]')].map((o) => [o.dataset.rpOut, o]));
    const cOut = Object.fromEntries([...root.querySelectorAll('[data-rp-c]')].map((o) => [o.dataset.rpC, o]));
    const line = root.querySelector('[data-rp-line]');
    const keyS = root.querySelector('.rp-key-s');
    const more = root.querySelector('[data-rp-more]');
    const slots = { m: root.querySelector('[data-part="m"]'), y: root.querySelector('[data-part="y"]') };

    const money = (n) => '$' + n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    const count = (n) => n.toLocaleString('en-US');

    /* ---------- the calendar: YEARS rows x 12 months, built once ---------- */
    const yearsEl = root.querySelector('[data-rp-years]');
    const rows = [], cells = [];
    for (let r = 0; r < YEARS; r++) {
      const row = document.createElement('div'); row.className = 'rp-yr';
      const clip = document.createElement('div');
      const inner = document.createElement('div'); inner.className = 'rp-yr-in';
      const lab = document.createElement('b'); lab.textContent = y0 + r; inner.appendChild(lab);
      for (let m = 0; m < 12; m++) {
        const c = document.createElement('i'); c.className = 'rp-c';
        c.innerHTML = '<svg viewBox="0 0 20 20"><use href="#i-home"/></svg>';
        c.dataset.i = r * 12 + m - m0; // months from today
        inner.appendChild(c); cells.push(c);
      }
      clip.appendChild(inner); row.appendChild(clip); yearsEl.appendChild(row); rows.push(row);
    }

    const stateOf = (i, r) => {
      if (i < 0) return 'past';
      if (!isFinite(r.months)) return '';
      if (i < r.months - 1) return 'on';
      if (i === r.months - 1) return 'land';   // the month the last points arrive
      if (i === r.months) return 'home';
      if (isFinite(r.alone) && i <= r.alone) return 's'; // months spending saves
      return '';
    };

    const anims = new WeakMap();
    const paintCells = (r, first) => {
      const front = isFinite(r.months) ? r.months : 0;
      cells.forEach((c) => {
        const i = +c.dataset.i, next = stateOf(i, r), prev = c.dataset.s || '';
        if (next === prev) return;
        let from = null;
        if (!first && !reduced && prev && prev !== 'past' && !next) {
          const cs = getComputedStyle(c); from = { bg: cs.backgroundImage !== 'none' ? cs.backgroundImage : cs.backgroundColor, sh: cs.boxShadow };
        }
        if (prev) c.classList.remove(prev);
        if (next) c.classList.add(next);
        c.dataset.s = next;
        if (first || reduced || !c.animate) return;
        const old = anims.get(c); if (old) old.cancel();
        const delay = Math.min(Math.abs(i - front) * 10, 220);
        let a;
        if (from) { // drops away, then the empty month fades back in
          a = c.animate([
            { background: from.bg, boxShadow: from.sh, transform: 'none', opacity: 1 },
            { background: from.bg, boxShadow: from.sh, transform: 'translateY(7px) scale(.55)', opacity: 0, offset: .55 },
            { transform: 'none', opacity: 0, offset: .56 },
            { transform: 'none', opacity: 1 }
          ], { duration: 620, delay, easing: 'cubic-bezier(.16,1,.3,1)', fill: 'backwards' });
        } else if (!prev || prev === 'past') { // a new month appears
          a = c.animate([{ transform: 'translateY(-6px) scale(.5)', opacity: 0 }, { transform: 'none', opacity: 1 }],
            { duration: 520, delay, easing: 'cubic-bezier(.16,1,.3,1)', fill: 'backwards' });
        }
        if (a) anims.set(c, a);
      });
    };

    /* Date parts roll like a counter: up when the date moves later, down when sooner (as on the home page).
       While a roll is running, new values queue instead of cutting it off: the slot finishes its roll,
       then rolls once more to the latest value. Dragging a slider fast therefore reads as a steady
       ticking counter that ends exactly on the final date, with no snap. */
    const roll = (slot, text, dir) => {
      const cur = slot.querySelector('.rp-cur');
      if (!cur) return;
      if (slot._busy) { slot._next = { text, dir }; return; }
      if (cur.textContent === text) return;
      if (reduced || !slot.animate) { cur.textContent = text; return; }
      slot._busy = true;
      const quick = !!slot._chain;            // a follow-on roll is shorter, so a long drag doesn't lag behind
      const w0 = slot.getBoundingClientRect().width;
      const next = document.createElement('span');
      next.className = 'rp-cur'; next.textContent = text;
      cur.className = 'rp-old'; cur.setAttribute('aria-hidden', 'true');
      slot.appendChild(next);
      const w1 = slot.getBoundingClientRect().width;
      const opt = { duration: quick ? 260 : 520, easing: quick ? 'cubic-bezier(.3,.7,.4,1)' : 'cubic-bezier(.16,1,.3,1)' };
      slot.animate([{ width: w0 + 'px' }, { width: w1 + 'px' }], opt);
      next.animate([{ transform: `translateY(${dir * 100}%)`, opacity: 0 }, { transform: 'none', opacity: 1 }], opt);
      const out = cur.animate([{ transform: 'none', opacity: 1 }, { transform: `translateY(${-dir * 100}%)`, opacity: 0 }], opt);
      out.onfinish = () => {
        cur.remove(); slot._busy = false;
        const q = slot._next; slot._next = null;
        if (q && q.text !== next.textContent) { slot._chain = true; roll(slot, q.text, q.dir); }
        else slot._chain = false;
      };
    };

    const fill = (inp) => {
      const f = (inp.value - inp.min) / (inp.max - inp.min);
      inp.style.setProperty('--p', `calc(12px + (100% - 24px) * ${f.toFixed(4)})`);
    };

    let last = null;
    const render = (first) => {
      const v = Object.fromEntries(inputs.map((i) => [i.dataset.rp, +i.value]));
      inputs.forEach((i) => {
        fill(i);
        outs[i.dataset.rp].textContent = money(+i.value);
        i.setAttribute('aria-valuetext', money(+i.value) + ' a month');
      });
      const r = model(v, y0, m0);
      Object.keys(cOut).forEach((k) => { cOut[k].textContent = count(r.c[k]); });

      const empty = r.total === 0;
      panel.classList.toggle('is-empty', empty);
      const mon = empty ? 'Not' : r.date.mon, yr = empty ? 'yet' : r.date.year;
      const key = (x) => (isFinite(x) ? x : 1e9);
      const dir = last && key(r.months) < key(last.months) ? -1 : 1;
      if (first) { slots.m.querySelector('.rp-cur').textContent = mon; slots.y.querySelector('.rp-cur').textContent = yr; }
      else { roll(slots.m, mon, dir); roll(slots.y, yr, dir); }

      const two = (a) => `<span>${a}</span><span class="rp-dot" aria-hidden="true"></span><span><b>${count(r.total)}</b> points a month</span>`;
      if (empty) line.innerHTML = '<span>Nothing earning yet.</span> <span>Move a slider to see your date.</span>';
      else if (!isFinite(r.alone)) line.innerHTML = two('<b>From spending alone</b>');
      else if (r.sooner > 0) line.innerHTML = two(`<b>${r.sooner} month${r.sooner === 1 ? '' : 's'} sooner</b> than saving alone`);
      else line.innerHTML = two('<b>Same as saving alone</b>');
      keyS.classList.toggle('off', !(r.sooner > 0));

      /* rows: this year to the later of the date and the saving-alone date */
      const reach = empty ? 40 - m0 : Math.max(r.months, isFinite(r.alone) ? r.alone : 0);
      const lastRow = Math.floor((m0 + reach) / 12);
      const shown = Math.min(lastRow, YEARS - 1);
      rows.forEach((row, k) => row.classList.toggle('off', k > shown));
      panel.classList.toggle('is-long', shown >= 6); // seven or more years: shorter months so the panel holds its size
      const extra = lastRow - (YEARS - 1);
      more.textContent = extra > 0 ? `+${extra} more year${extra === 1 ? '' : 's'}` : '';

      paintCells(r, first);
      last = r;
    };

    inputs.forEach((i) => i.addEventListener('input', () => render(false)));
    render(true);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
