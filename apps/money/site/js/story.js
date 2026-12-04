/* story — scroll position through the track picks the step; everything on the stage follows. */
(function () {
  const start = () => {
    const root = document.getElementById('story');
    if (!root) return;
    const track = root.querySelector('.st-track');
    const stage = root.querySelector('.st-stage');
    const keys = [...root.querySelectorAll('.st-prog li')].map((l) => l.dataset.k);
    const n = keys.length;
    const groups = ['.st-heads > *', '.st-leads > *', '.st-phone .sx-scr'].map((s) => [...root.querySelectorAll(s)]);
    const bars = [...root.querySelectorAll('.st-prog i')];
    const TONE = { save: 'green', spend: 'cobalt', clear: 'ink', rewards: 'amber', earn: 'paper' };
    const bodies = [...root.querySelectorAll('.st-leads > .st-body')];
    let cur = -1;

    const set = (i) => {
      if (i === cur) return;
      cur = i;
      stage.dataset.on = keys[i];
      stage.dataset.head = TONE[keys[i]];
      document.dispatchEvent(new Event('head:retone'));
      groups.forEach((g) => g.forEach((el, j) => {
        el.classList.toggle('is-on', j === i);
        el.classList.toggle('is-out', j < i);
      }));
      /* the stacked lines share one spot: only the step on screen can take focus */
      bodies.forEach((b, j) => b.querySelectorAll('a').forEach((a) => {
        if (j === i) a.removeAttribute('tabindex'); else a.tabIndex = -1;
      }));
    };

    const update = () => {
      if (!track.offsetHeight) return; // phone layout
      const r = track.getBoundingClientRect();
      const span = track.offsetHeight - window.innerHeight;
      const p = Math.min(1, Math.max(0, -r.top / span));
      const f = p * n;
      set(Math.min(n - 1, Math.floor(f)));
      bars.forEach((b, j) => b.style.setProperty('--p', Math.min(1, Math.max(0, f - j))));
    };
    set(0);
    update();
    /* Arriving from another page at index.html#how-<step>: land on that step's slice of the track. */
    const h = location.hash.slice(1);
    if (h.startsWith('how-') && track.offsetHeight) {
      const i = keys.indexOf(h.slice(4));
      if (i >= 0) requestAnimationFrame(() => {
        const span = track.offsetHeight - window.innerHeight;
        scrollTo({ top: track.getBoundingClientRect().top + scrollY + span * (i + 0.5) / n });
      });
    }
    addEventListener('scroll', update, { passive: true });
    addEventListener('resize', update);

    /* Nav links to a step: on desktop jump to that step's slice of the track. */
    document.addEventListener('click', (e) => {
      const a = e.target.closest('a[href*="#how-"]');
      if (!a || !track.offsetHeight) return;
      const u = new URL(a.href, location.href);
      const same = (p) => p.replace(/index\.html$/, '');
      if (same(u.pathname) !== same(location.pathname)) return;   // a link to the home page from another page
      const i = keys.indexOf(u.hash.slice(5));
      if (i < 0) return;
      e.preventDefault();
      const span = track.offsetHeight - window.innerHeight;
      const y = track.getBoundingClientRect().top + scrollY + span * (i + 0.5) / n;
      scrollTo({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
