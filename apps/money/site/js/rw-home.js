/* #rw-home — the member's home switches its lights on, once, when the street
   scrolls into view: porch light, the door's glass, the front rooms, the attic,
   the kitchen; then the leader draws up to the "Yours" tag. The markup is drawn
   lit, so reduced motion, no GSAP and no JS all show the end state. */
(function () {
  function init() {
    var root = document.querySelector('#rw-home .hm-art');
    if (!root) return;
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var gsap = window.gsap;
    if (reduced || !gsap) return;
    var ST = window.ScrollTrigger;
    if (ST && gsap.registerPlugin) gsap.registerPlugin(ST);

    var q = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
    var steps = {};
    q('.hm-on').forEach(function (el) { (steps[el.getAttribute('data-step')] = steps[el.getAttribute('data-step')] || []).push(el); });
    var line = root.querySelector('.hm-line'), dot = root.querySelector('.hm-dot'), tag = root.querySelector('.hm-yours-in');
    var len = 40;
    if (line && line.getTotalLength) { try { len = line.getTotalLength(); } catch (e) {} }

    gsap.set(q('.hm-on'), { opacity: 0 });
    gsap.set(dot, { opacity: 0 });
    if (line) gsap.set(line, { attr: { 'stroke-dasharray': len, 'stroke-dashoffset': len } });
    gsap.set(tag, { opacity: 0, y: 6 });

    // a light switching on: quick, not a fade-in
    var on = function () { return { opacity: 1, duration: .22, ease: 'power1.out', stagger: .06 }; };
    var tl = gsap.timeline({ paused: true, delay: .35 });
    var at = { 1: 0, 2: .5, 3: .95, 4: 1.5, 5: 1.85 };
    Object.keys(steps).sort().forEach(function (k) { tl.to(steps[k], on(steps[k]), at[k] != null ? at[k] : 2); });
    if (line) tl.to(line, { attr: { 'stroke-dashoffset': 0 }, duration: .5, ease: 'power3.out' }, 2.25);
    tl.to(dot, { opacity: 1, duration: .2, ease: 'power2.out' }, '>-0.1')
      .to(tag, { opacity: 1, y: 0, duration: .5, ease: 'power3.out' }, '<');

    if (ST) {
      ST.create({ trigger: root, start: 'top 70%', once: true, onEnter: function () { tl.play(); } });
    } else if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { if (e.isIntersecting) { tl.play(); io.disconnect(); } });
      }, { threshold: .4 });
      io.observe(root);
    } else {
      tl.progress(1);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
