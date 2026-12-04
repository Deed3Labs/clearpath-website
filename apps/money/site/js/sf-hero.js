/* sf-hero — the block (gen/places.py draws it in its end state, which is what reduced motion and no-JS show).
   Once, on first scroll-in: the lights come on at D. Rivera's home, the dial on her safe turns and its lamp
   lights; a green line runs from her front door along the walk to the bank, the co-op and the lot; a coin
   leaves her stack in the co-op's pool for the member at the window; and the frame on her lot rises to its
   line (4,812 of 15,000). The signs never move. No loops. */
(function () {
  const len = (d) => {                     // length of an M/L polyline
    const n = d.match(/-?[\d.]+/g).map(Number);
    let L = 0;
    for (let i = 2; i < n.length; i += 2) L += Math.hypot(n[i] - n[i - 2], n[i + 1] - n[i - 1]);
    return L;
  };
  const run = () => {
    const fig = document.querySelector('#sf-hero [data-places]');
    if (!fig || !window.gsap || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const gsap = window.gsap;
    const tl = gsap.timeline({ paused: true });
    fig.querySelectorAll('.sfp-svg').forEach((svg) => {
      // lights at home (and the street lamp): off, then on in turn
      const on = svg.querySelectorAll('.sfp-on');
      gsap.set(on, { opacity: 0 });
      tl.to(on, { opacity: 1, duration: 0.35, ease: 'power1.out', stagger: 0.12 }, 0.15);
      // her safe: the dial turns, then its lamp lights
      const dial = svg.querySelector('.sfp-dial');
      const led = svg.querySelector('.sfp-led');
      if (dial) {
        gsap.set(dial, { transformOrigin: '50% 50%' });
        tl.fromTo(dial, { rotation: 0 }, { rotation: -300, duration: 1.3, ease: 'power2.inOut' }, 0.3);
      }
      if (led) {
        const lit = led.getAttribute('fill');
        led.setAttribute('fill', '#0E6B4E');
        tl.call(() => led.setAttribute('fill', lit), null, 1.6);
      }
      // her line: out from her door, to the bank and the co-op together, then on to the lot
      const paths = [...svg.querySelectorAll('.sfp-lines path')];
      const segs = [];
      for (let i = 0; i < paths.length; i += 2) segs.push([paths[i], paths[i + 1]]);
      segs.forEach((pair, i) => {
        const L = len(pair[0].getAttribute('d')) + 2;
        pair.forEach((p) => { p.style.strokeDasharray = `${L} ${L}`; p.style.strokeDashoffset = L; });
        const at = i < 2 ? 1.0 : 1.9;
        tl.to(pair, { strokeDashoffset: 0, duration: i < 2 ? 0.9 : 0.8, ease: i < 2 ? 'power2.inOut' : 'power2.out' }, at);
      });
      const ends = [...svg.querySelectorAll('.sfp-end')];
      if (ends.length) {
        gsap.set(ends, { opacity: 0 });
        tl.to(ends[0], { opacity: 1, duration: 0.25 }, 0.95);
        tl.to(ends.slice(1), { opacity: 1, duration: 0.3, stagger: 0.45 }, 1.8);
      }
      // the co-op: a coin from her green stack to the member at the window
      const out = svg.querySelector('.sfp-cout');
      if (out) {
        const [fx, fy] = out.dataset.from.split(' ').map(Number);
        const [tx, ty] = out.dataset.to.split(' ').map(Number);
        const dx = fx - tx, dy = fy - ty;
        gsap.set(out, { x: dx, y: dy, opacity: 0 });
        tl.to(out, { opacity: 1, duration: 0.2 }, 2.0)
          .to(out, { keyframes: [
            { x: dx, y: dy - 10, duration: 0.3, ease: 'power2.out' },
            { x: dx * 0.4, y: Math.min(dy, 0) - 16, duration: 0.4, ease: 'none' },
            { x: 0, y: 0, duration: 0.45, ease: 'power2.in' },
          ] }, 2.0);
      }
      // the lot: the frame rises from the deck to its line
      const built = svg.querySelector('.sfp-built');
      const clip = built && built.querySelector('.sfp-cliprect');
      if (clip) {
        const y1 = parseFloat(clip.getAttribute('y'));
        const o = { y: 0 };
        const set = () => clip.setAttribute('y', o.y.toFixed(2));
        set();
        tl.to(o, { y: y1, duration: 1.5, ease: 'power3.out', onUpdate: set }, 2.3);
      }
    });
    if (window.ScrollTrigger) {
      window.ScrollTrigger.create({ trigger: fig, start: 'top 80%', once: true, onEnter: () => tl.play() });
    } else tl.play();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
