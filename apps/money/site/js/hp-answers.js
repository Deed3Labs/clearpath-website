(() => {
  const root = document.getElementById('hp-answers'); if (!root) return;
  const groups = [...root.querySelectorAll('.hp-group')];
  const links = [...root.querySelectorAll('.hp-nav a')];
  const none = root.querySelector('.hp-none');
  const q = document.getElementById('hp-q');
  const clear = document.querySelector('#hp-hero .hp-clear');
  const chips = [...document.querySelectorAll('#hp-hero .hp-chips button')];
  const nav = root.querySelector('.hp-nav');
  const setOn = id => links.forEach(a => {
    const on = a.getAttribute('href') === '#' + id; a.classList.toggle('on', on);
    if (on && getComputedStyle(nav).display === 'flex') nav.scrollTo({ left: a.offsetLeft - 20, behavior: 'smooth' });
  });
  // scroll-spy: the group nearest the top of the viewport is the current one
  let tick = false;
  const spy = () => {
    tick = false; const y = innerHeight * .3; let cur = null;
    for (const g of groups) { if (g.hidden) continue; if (g.getBoundingClientRect().top <= y) cur = g; }
    cur = cur || groups.find(g => !g.hidden); if (cur) setOn(cur.id);
  };
  addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(spy); } }, { passive: true });
  // search: filter questions and answers as you type
  const norm = s => s.toLowerCase().replace(/[\u2018\u2019]/g, "'");
  const run = (scroll) => {
    const term = norm(q.value.trim()); let total = 0;
    groups.forEach(g => {
      let n = 0;
      g.querySelectorAll('details').forEach(d => {
        const hit = !term || norm(d.textContent).includes(term);
        d.hidden = !hit; if (hit) n++;
        d.open = !!term && hit && term.length > 2;
      });
      g.hidden = n === 0; total += n;
      links.find(a => a.getAttribute('href') === '#' + g.id)?.classList.toggle('off', n === 0);
    });
    none.hidden = total > 0; none.querySelector('span').textContent = q.value.trim();
    clear.hidden = !q.value;
    chips.forEach(c => c.setAttribute('aria-pressed', String(!!term && c.dataset.q === term)));
    if (scroll && term) document.getElementById('answers').scrollIntoView({ behavior: 'smooth', block: 'start' });
    spy();
  };
  let t; q.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => run(false), 120); });
  q.form.addEventListener('submit', e => { e.preventDefault(); run(true); });
  clear.addEventListener('click', () => { q.value = ''; run(false); q.focus(); });
  chips.forEach(c => c.addEventListener('click', () => { q.value = c.dataset.q; run(true); }));
  links.forEach(a => a.addEventListener('click', () => setOn(a.getAttribute('href').slice(1))));
})();
