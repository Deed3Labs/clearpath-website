/* #cp-app — the accordion drives the phone. One item open at a time; the open
   item sets data-focus on the screen (swipe | pocket | clear), and CSS does the rest. */
(function () {
  function init() {
    const root = document.getElementById('cp-app');
    if (!root) return;
    const scr = root.querySelector('.cpa-scr');
    const items = [...root.querySelectorAll('.cp-acc details')];
    if (!scr || !items.length) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let live = false;   // the screen starts reacting once the phone has been seen

    const sync = () => {
      const open = items.find((d) => d.open);
      scr.dataset.focus = live && open ? open.dataset.focus : '';
    };

    items.forEach((d) => d.addEventListener('toggle', () => {
      if (d.open) items.forEach((o) => { if (o !== d && o.open) o.open = false; });
      sync();
    }));

    const go = () => { live = true; sync(); };
    if (reduced || !window.gsap || !window.ScrollTrigger) { go(); return; }
    sync();   // hide the note until the phone is in view, so it lands while you watch
    ScrollTrigger.create({ trigger: scr, start: 'top 70%', once: true, onEnter: () => setTimeout(go, 450) });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
