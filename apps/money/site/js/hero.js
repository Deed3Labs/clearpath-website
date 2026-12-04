/* hero — the intro plays once; then scrolling lifts the phone and swings the card in. */
(function () {
  const start = () => {
    const hero = document.getElementById('hero');
    if (!hero) return;
    const all = hero.querySelectorAll('[data-in]');
    const showAll = () => all.forEach((el) => { el.style.opacity = 1; });
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced || !window.gsap) { showAll(); return; }
    const $ = (s) => hero.querySelectorAll(s);

    const tl = gsap.timeline({ defaults: { ease: 'power3.out' }, delay: 0.1 });
    tl.fromTo($('.hero-pill'), { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.6 }, 0)
      .fromTo($('.hero-title [data-in]'), { opacity: 1, yPercent: 108 }, { yPercent: 0, duration: 1.05, stagger: 0.1 })
      .fromTo($('.hero-lead, .hero-join'), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.8, stagger: 0.08 }, 0.4)
      .fromTo($('.h-phone [data-in]'), { opacity: 0, y: 160 }, { opacity: 1, y: 0, duration: 1.3, ease: 'expo.out' }, 0.3)
      .fromTo($('.h-card [data-in]'), { opacity: 0, x: 80, rotation: 10 }, { opacity: 1, x: 0, rotation: 0, duration: 1.2, ease: 'expo.out' }, 0.55)
      .fromTo($('.h-note [data-in]'), { opacity: 0, y: -24, scale: .96 }, { opacity: 1, y: 0, scale: 1, duration: 0.9, ease: 'back.out(1.6)' }, 1.35);
    setTimeout(() => { if (tl.progress() < 1) { tl.progress(1); showAll(); } }, 3500);

    if (window.ScrollTrigger) {
      gsap.registerPlugin(ScrollTrigger);
      const st = { trigger: hero, start: 'top top', end: 'bottom top', scrub: 0.6 };
      gsap.to($('.h-rise'), { y: () => -hero.querySelector('.hero-stage').offsetHeight * 0.22, ease: 'none', scrollTrigger: st });
      gsap.to($('.h-card'), { rotation: 3, x: () => -hero.querySelector('.hero-stage').offsetWidth * 0.03, ease: 'none', scrollTrigger: { ...st } });
      gsap.to($('.h-note'), { y: () => -hero.querySelector('.hero-stage').offsetHeight * 0.12, ease: 'none', scrollTrigger: { ...st } });
      gsap.to($('.hero-copy'), { y: -60, opacity: 0.2, ease: 'none', scrollTrigger: { ...st, end: '60% top' } });
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
