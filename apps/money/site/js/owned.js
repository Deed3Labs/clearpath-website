/* .art-coop — one calm movement when the scene scrolls into view: the members'
   windows come on one by one across every building on the street, then yours
   lights green and the callout draws up to its label. Plays once, never loops.
   Without GSAP, without JS, or under reduced motion nothing runs and the scene
   shows its final state exactly as drawn. */
(function () {
  function init() {
    var roots = document.querySelectorAll('.art-coop');
    if (!roots.length) return;
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var gsap = window.gsap;
    if (reduced || !gsap) return;
    var ST = window.ScrollTrigger;
    if (ST && gsap.registerPlugin) gsap.registerPlugin(ST);

    Array.prototype.forEach.call(roots, function (root) {
      var q = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
      var others = q('.cg-lit:not(.cg-lit-you)');
      var you = q('.cg-lit-you'), ring = q('.cg-you-ring'), line = q('.cg-you-line'),
          dot = q('.cg-you-dot'), label = q('.cg-you-label'), bulbs = q('.cg-bulb');
      if (!others.length && !you.length) return;
      var len = 0;
      if (line[0] && line[0].getTotalLength) { try { len = line[0].getTotalLength(); } catch (e) { len = 80; } }

      // shuffle so the street lights up in no particular order
      for (var i = others.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = others[i]; others[i] = others[j]; others[j] = t; }

      gsap.set(others.concat(you, ring, dot, bulbs), { opacity: 0 });
      if (len) gsap.set(line, { attr: { 'stroke-dasharray': len, 'stroke-dashoffset': len } });
      gsap.set(label, { opacity: 0, y: 6 });

      var tl = gsap.timeline({ paused: true });
      var step = Math.min(.035, 1.6 / Math.max(others.length, 1));
      others.forEach(function (el, k) {
        tl.to(el, { opacity: 1, duration: .35, ease: 'power1.out' }, .2 + k * step);
      });
      tl.to(bulbs, { opacity: 1, duration: .3, stagger: .04, ease: 'none' }, .6);
      var yourTurn = .2 + others.length * step + .35;   // after the last member's window
      tl.to(you, { opacity: 1, duration: .5, ease: 'power2.out' }, yourTurn)
        .to(ring, { opacity: .55, duration: .5, ease: 'power2.out' }, '<0.1')
        .to(line, { attr: { 'stroke-dashoffset': 0 }, duration: .55, ease: 'power3.out' }, '<0.15')
        .to(dot, { opacity: 1, duration: .25, ease: 'power2.out' }, '>-0.1')
        .to(label, { opacity: 1, y: 0, duration: .5, ease: 'power3.out' }, '<');

      if (ST) {
        ST.create({ trigger: root, start: 'top 72%', once: true, onEnter: function () { tl.play(); } });
      } else if ('IntersectionObserver' in window) {
        var io = new IntersectionObserver(function (entries) {
          entries.forEach(function (e) { if (e.isIntersecting) { tl.play(); io.disconnect(); } });
        }, { threshold: .35 });
        io.observe(root);
      } else {
        tl.progress(1);
      }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
