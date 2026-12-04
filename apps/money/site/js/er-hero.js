/* er-hero — the loop. gen/loop.py draws the world and writes, on each stage, the script of one coin's
   cycle (data-script): its moves, the layer and clip for each, the member who walks out of Mike's with
   a new tire, and the moments each station reacts. This file only plays that script: N coins, staggered
   by T/N, one requestAnimationFrame loop, transforms and opacity only. It pauses while the loop is off
   screen or the tab is hidden. Reduced motion: one composed still frame (script.still). */
(function () {
  const run = () => {
    const fig = document.querySelector('#er-hero [data-loop]');
    if (!fig) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const EASE = {
      l: (p) => p,
      io: (p) => (p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2),
      in: (p) => p * p,
      out: (p) => 1 - (1 - p) * (1 - p),
    };
    const OUT = 'cubic-bezier(.16, 1, .3, 1)';

    /* what each station does when the script says so: [data-r, keyframes, duration ms, easing] */
    const REACT = {
      'safe-in': [
        ['dial', [{ transform: 'rotate(0deg)' }, { transform: 'rotate(-360deg)' }], 1700, 'cubic-bezier(.45,0,.2,1)'],
        ['phone', [{ fill: '#6FCB9F' }, { fill: '#F2F4F1', offset: 0.1 }, { fill: '#F2F4F1', offset: 0.6 }, { fill: '#6FCB9F' }], 1900, 'linear'],
        ['led', [{ fill: '#0E6B4E' }, { fill: '#6FCB9F', offset: 0.12 }, { fill: '#6FCB9F', offset: 0.75 }, { fill: '#0E6B4E' }], 1900, 'linear'],
      ],
      'safe-out': [['flap', [{ transform: 'scaleY(1)' }, { transform: 'scaleY(.12)', offset: 0.22 }, { transform: 'scaleY(.12)', offset: 0.72 }, { transform: 'scaleY(1)' }], 1500, 'ease-in-out']],
      'pool-in': [['plus', [{ opacity: 0, transform: 'translateY(-16px)' }, { opacity: 1, transform: 'translateY(0px)', offset: 0.6 }, { opacity: 1, transform: 'translateY(0px)' }], 420, 'ease-in']],
      'pool-out': [['plus', [{ opacity: 1, transform: 'translateY(0px)' }, { opacity: 0, transform: 'translateY(-10px)' }], 260, 'ease-out']],
      door: [['door', [{ transform: 'scaleX(1)' }, { transform: 'scaleX(.16)', offset: 0.2 }, { transform: 'scaleX(.16)', offset: 0.72 }, { transform: 'scaleX(1)' }], 1700, 'ease-in-out']],
      bay: [['bay', [{ transform: 'scaleY(1)' }, { transform: 'scaleY(.07)', offset: 0.2 }, { transform: 'scaleY(.07)', offset: 0.74 }, { transform: 'scaleY(1)' }], 3300, 'ease-in-out']],
      payday: [
        ['sheet', [{ transform: 'scaleY(1)' }, { transform: 'scaleY(0)', offset: 0.09 }, { transform: 'scaleY(0)', offset: 0.86 }, { transform: 'scaleY(1)' }], 4600, 'ease-in-out'],
        ['stamp', [{ opacity: 0, transform: 'scale(.4)' }, { opacity: 0, transform: 'scale(.4)', offset: 0.1 }, { opacity: 1, transform: 'scale(1.12)', offset: 0.15 },
                   { opacity: 1, transform: 'scale(1)', offset: 0.19 }, { opacity: 1, transform: 'scale(1)', offset: 0.83 }, { opacity: 0, transform: 'scale(1)', offset: 0.86 }, { opacity: 0, transform: 'scale(1)' }], 4600, 'linear'],
      ],
      eflap: [['eflap', [{ transform: 'scaleY(1)' }, { transform: 'scaleY(-1)', offset: 0.14 }, { transform: 'scaleY(-1)', offset: 0.78 }, { transform: 'scaleY(1)' }], 2600, 'ease-in-out']],
      carrytag: [['carrytag', [{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'translateY(0px)', offset: 0.18 }, { opacity: 1, transform: 'translateY(-4px)', offset: 0.8 }, { opacity: 0, transform: 'translateY(-8px)' }], 1450, 'linear']],
    };

    const stages = [...fig.querySelectorAll('.erl-stage')].map((el) => {
      const s = JSON.parse(el.dataset.script);
      const L = {};
      ['tb', 'wb', 'w', 'tf'].forEach((k) => (L[k] = el.querySelector('.erl-l-' + k)));
      const toks = [...el.querySelectorAll('.erl-tw')].map((w) => ({
        w, g: w.firstElementChild, hang: w.querySelector('.erl-hang'), hl: w.querySelector('.erl-hl'),
        trol: w.querySelector('.erl-trol'), spin: w.querySelector('.erl-spin'), st: {},
      }));
      const mems = [...el.querySelectorAll('.erl-mw')].map((w) => ({
        w, g: w.firstElementChild, lb: w.querySelector('.erl-legB'), lf: w.querySelector('.erl-legF'), tire: w.querySelector('.erl-tire'), st: {},
      }));
      const R = {};
      el.querySelectorAll('[data-r]').forEach((n) => (R[n.dataset.r] = n));
      return { el, s, L, toks, mems, R, prev: null };
    });

    const segAt = (segs, u) => {
      for (let i = 0; i < segs.length; i++) if (u >= segs[i].a && u < segs[i].b) return segs[i];
      return segs[segs.length - 1];
    };
    const evalSeg = (s, u) => {
      const p = Math.min(1, Math.max(0, (u - s.a) / (s.b - s.a || 1)));
      const e = EASE[s.e](p);
      let x = s.p[0] + (s.p[2] - s.p[0]) * e, y = s.p[1] + (s.p[3] - s.p[1]) * e;
      if (s.h) y -= 4 * s.h * e * (1 - e);
      return { x, y, rot: s.r[0] + (s.r[1] - s.r[0]) * e, dist: s.d[0] + s.d[1] * e };
    };
    const show = (o, on) => { if (o.st.on !== on) { o.w.style.display = on ? '' : 'none'; o.st.on = on; } };
    const layer = (S, o, z) => { if (o.st.z !== z) { S.L[z].appendChild(o.w); o.st.z = z; } };

    const placeTok = (S, t, u) => {
      const s = segAt(S.s.tok, u);
      show(t, s.k !== 'x');
      if (s.k === 'x') return;
      layer(S, t, s.z);
      const c = s.c || '';
      if (t.st.c !== c) { if (c) t.w.setAttribute('clip-path', `url(#${c})`); else t.w.removeAttribute('clip-path'); t.st.c = c; }
      const cy = !!s.y;
      if (t.st.cy !== cy) { t.w.classList.toggle('is-carry', cy); t.st.cy = cy; }
      const v = evalSeg(s, u), R = S.s.R;
      t.g.setAttribute('transform', `translate(${v.x.toFixed(2)} ${v.y.toFixed(2)})`);
      t.spin.setAttribute('transform', `rotate(${v.rot.toFixed(1)})`);
      const L = s.tr ? v.y - R - s.tr[1] : s.g || 0;
      const hang = L > 0.5;
      if (t.st.hang !== hang) { t.hang.style.display = hang ? 'inline' : 'none'; t.st.hang = hang; }
      if (hang) {
        t.hl.setAttribute('d', `M0 ${-R}V${(-R - L).toFixed(2)}`);
        t.trol.setAttribute('transform', `translate(0 ${(-R - L).toFixed(2)})`);
      }
    };
    const placeMem = (S, m, u) => {
      const s = segAt(S.s.mem, u);
      show(m, s.k !== 'x');
      if (s.k === 'x') return;
      layer(S, m, s.z);
      const v = evalSeg(s, u);
      const ph = v.dist / (S.s.stride || 15) * Math.PI;
      const a = s.d[1] > 0 ? 21 * Math.sin(ph) : 0;
      const bob = s.d[1] > 0 ? Math.abs(Math.sin(ph)) * 0.9 : 0;
      m.g.setAttribute('transform', `translate(${v.x.toFixed(2)} ${(v.y - bob).toFixed(2)})`);
      m.lb.setAttribute('transform', `translate(0 -86) rotate(${(-a).toFixed(1)})`);
      m.lf.setAttribute('transform', `translate(0 -86) rotate(${a.toFixed(1)})`);
      m.tire.setAttribute('transform', `translate(40 -33) rotate(${(v.dist / S.s.TR * 57.2958).toFixed(1)})`);
    };
    const react = (S, name, at) => {
      (REACT[name] || []).forEach(([key, kf, dur, easing]) => {
        const el = S.R[key];
        if (!el || !el.animate) return;
        const an = el.animate(kf, { duration: dur, easing, fill: 'forwards' });
        if (at != null) { an.pause(); an.currentTime = at * dur; }
      });
    };
    const crossed = (t, a, b) => (a <= b ? t > a && t <= b : t > a || t <= b);

    const active = () => stages.find((S) => S.el.offsetWidth > 0);

    /* reduced motion: one still frame that tells the whole story */
    const still = () => {
      stages.forEach((S) => {
        const sc = S.s.still;
        S.toks.forEach((t, i) => (i < sc.tok.length ? placeTok(S, t, sc.tok[i]) : show(t, false)));
        S.mems.forEach((m, i) => (i < sc.mem.length ? placeMem(S, m, sc.mem[i]) : show(m, false)));
        sc.ev.forEach(([n, p]) => react(S, n, p));
      });
    };
    if (reduced) { still(); return; }

    let time = 0, last = 0, raf = 0, inView = false, S = null;
    const frame = (now) => {
      raf = 0;
      const next = active();
      if (!next) return;
      if (next !== S) { S = next; S.prev = null; }
      const dt = last ? Math.min(0.064, (now - last) / 1000) : 0;
      last = now;
      const { T, N, ev } = S.s;
      time = (time + dt) % T;
      for (let j = 0; j < N; j++) {
        const u = (time + j * T / N) % T;
        if (S.toks[j]) placeTok(S, S.toks[j], u);
        if (S.mems[j]) placeMem(S, S.mems[j], u);
        if (S.prev) ev.forEach(([t, n]) => { if (crossed(t, S.prev[j], u)) react(S, n); });
      }
      S.prev = Array.from({ length: N }, (_, j) => (time + j * T / N) % T);
      tick();
    };
    const tick = () => { if (inView && !document.hidden && !raf) raf = requestAnimationFrame(frame); };
    const stop = () => { if (raf) cancelAnimationFrame(raf); raf = 0; last = 0; };
    stages.forEach((st) => st.toks.slice(st.s.N).forEach((t) => show(t, false)));

    new IntersectionObserver((es) => {
      inView = es[es.length - 1].isIntersecting;
      if (inView) tick(); else stop();
    }, { rootMargin: '60px 0px' }).observe(fig);
    document.addEventListener('visibilitychange', () => (document.hidden ? stop() : tick()));
    /* first paint: everyone in place before anything moves */
    const first = active();
    if (first) { S = first; time = 0.01; frame(performance.now()); stop(); }
    addEventListener('resize', () => { if (!raf) tick(); });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
