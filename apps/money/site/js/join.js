/* join — submitting the form puts you in your spot (the art reads .is-in on #join). */
(function () {
  document.addEventListener('DOMContentLoaded', () => {
    const root = document.getElementById('join');
    if (!root) return;
    let joined = false;
    const join = () => {
      if (joined) return;
      joined = true;
      const n = root.querySelector('[data-waitlist-note]');
      if (n) n.textContent = "You're on the list. Your invite comes by email.";
      root.classList.add('is-in');
    };
    root.querySelector('form.waitlist')?.addEventListener('submit', join);
    document.querySelector('#footer form.waitlist')?.addEventListener('submit', join);
  });
})();

/* ---------- The waitlist illustration (art/queue.js) ---------- */
/* Clear Money · waitlist illustration behaviour.
   - When the art scrolls into view, the line takes one step forward, the front door opens and the porch light comes on (CSS does the motion).
   - The "you" state is pure CSS: add .is-in to .art-queue (or to any ancestor, e.g. #join or .queue).
   - window.ArtQueue.setIn(true|false) / .toggle() / .isIn() for wiring and demos.
   No dependencies. Under prefers-reduced-motion nothing is armed, so the final state shows. */
(function () {
  var all = function () { return Array.prototype.slice.call(document.querySelectorAll('.art-queue')); };
  var isIn = function () { return all().some(function (r) { return !!r.closest('.is-in'); }); };
  // available as soon as this file runs; it finds the art when called
  window.ArtQueue = {
    setIn: function (on) { all().forEach(function (r) { r.classList.toggle('is-in', !!on); }); },
    toggle: function () { window.ArtQueue.setIn(!isIn()); },
    isIn: isIn,
  };

  function init() {
    var roots = Array.prototype.slice.call(document.querySelectorAll('.art-queue'));
    if (!roots.length) return;

    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reduce && 'IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (!e.isIntersecting) return;
          // two frames so the armed (one step back) state paints before the step
          requestAnimationFrame(function () { requestAnimationFrame(function () { e.target.classList.add('is-seen'); }); });
          io.unobserve(e.target);
        });
      }, { threshold: 0.35 });
      roots.forEach(function (r) {
        var box = r.getBoundingClientRect();
        if (box.top < innerHeight * 0.65 && box.bottom > 0) return;   // already on screen at load: show it as is
        r.classList.add('aq-armed');
        io.observe(r);
      });
    }

  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
