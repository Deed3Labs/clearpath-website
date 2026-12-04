/* #cp-partners — on enter the phone comes up into place, the code is read, and the
   "Paid" sticker pops. Plays once. Reduced motion or no GSAP: the paid state, as drawn. */
(function () {
  function init() {
    const root = document.getElementById('cp-partners');
    if (!root) return;
    const box = root.querySelector('.pz-box');
    const hand = root.querySelector('.pz-hand');
    const scan = root.querySelector('.pz-scan');
    const done = root.querySelector('.pz-done');
    if (!box || !hand) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced || !window.gsap || !window.ScrollTrigger) { box.classList.add('is-paid'); return; }

    const vq = 34;   // the viewfinder code's size in scene units (see the generator)
    gsap.set(hand, { y: 150, x: 40, rotation: 6, transformOrigin: '50% 100%' });
    gsap.set(done, { scale: .86, opacity: 0, transformOrigin: '0% 100%' });
    const tl = gsap.timeline({ paused: true });
    tl.to(hand, { y: 0, x: 0, rotation: 0, duration: 1.1, ease: 'power3.out' })
      .set(scan, { opacity: 1 }, '-=.35')
      .fromTo(scan, { y: 0 }, { y: vq, duration: .55, ease: 'power1.inOut', repeat: 1, yoyo: true }, '<')
      .set(scan, { opacity: 0 })
      .add(() => box.classList.add('is-paid'))
      .to(done, { scale: 1, opacity: 1, duration: .45, ease: 'power3.out' }, '+=.05');
    ScrollTrigger.create({ trigger: box, start: 'top 72%', once: true, onEnter: () => tl.play() });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
