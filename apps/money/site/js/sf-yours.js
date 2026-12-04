/* #sf-yours — once, when the phone comes into view: the lock on the Held chip
   closes (its shackle settles down into the body). Short and quiet.
   Reduced motion or no GSAP: the end state, as authored (lock closed). */
(function () {
  function init() {
    const root = document.getElementById('sf-yours');
    if (!root) return;
    const shackle = root.querySelector('.sfy-shackle');
    const chip = root.querySelector('.sfy-held');
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced || !window.gsap || !window.ScrollTrigger || !shackle || !chip) return;

    gsap.set(shackle, { y: -3.5 });
    gsap.set(chip, { backgroundColor: 'rgba(14,107,78,0)' });

    const tl = gsap.timeline({ paused: true, delay: 0.35 });
    tl.to(shackle, { y: 0, duration: 0.55, ease: 'power3.out' }, 0)
      .to(chip, { backgroundColor: 'rgba(14,107,78,.09)', duration: 0.6, ease: 'power3.out' }, 0.1);

    ScrollTrigger.create({ trigger: root.querySelector('.sfy-scr'), start: 'top 70%', once: true, onEnter: () => tl.play() });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
