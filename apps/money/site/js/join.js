/* join — the waitlist form. It sends the email to the co-op's waitlist, the same one the co-op
   site's /join uses, tagged source "money". Only once the waitlist has kept it does the page say
   you're in: the art reads .is-in on #join, and the footer's ticket listens for "waitlist:joined".
   A failed send says so and leaves the email in the field. The build writes the endpoint in place
   of the placeholder below; without one (a local build) the form says it didn't send. */
(function () {
  var ENDPOINT = '__JOIN_ENDPOINT__';
  var FAILED = 'That did not send, and nothing was stored. Please try again.';
  document.addEventListener('DOMContentLoaded', () => {
    const root = document.getElementById('join');
    if (!root) return;
    const form = root.querySelector('form.waitlist');
    const note = root.querySelector('[data-waitlist-note]');
    const said = note ? note.textContent : '';
    if (note) note.setAttribute('aria-live', 'polite');
    let joined = false, sending = false;
    const join = () => {
      if (joined) return;
      joined = true;
      if (note) note.textContent = "You're on the list. Your invite comes by email.";
      root.classList.add('is-in');
      document.dispatchEvent(new CustomEvent('waitlist:joined'));
    };
    const fail = () => { if (note) note.textContent = FAILED; };
    form?.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (joined || sending) return;
      const email = (form.querySelector('input[name="email"]')?.value || '').trim();
      if (!email) return;
      if (note) note.textContent = said;
      if (!ENDPOINT || ENDPOINT === '__JOIN' + '_ENDPOINT__') {
        console.error('join: no waitlist endpoint was built in (NEXT_PUBLIC_JOIN_ENDPOINT), so nothing was sent.');
        fail();
        return;
      }
      const button = form.querySelector('button[type="submit"]');
      sending = true;
      form.setAttribute('aria-busy', 'true');
      if (button) button.disabled = true;
      try {
        const res = await fetch(ENDPOINT, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ email: email, source: 'money' }),
        });
        if (res.ok) join(); else fail();
      } catch (_) {
        fail();
      } finally {
        sending = false;
        form.removeAttribute('aria-busy');
        if (button) button.disabled = false;
      }
    });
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
