/* join — the waitlist ask (sections/_waitlist-form.html), wherever it sits: #join on every page and
   invite.html, the page a share link or a member's invite lands on.
   Email only: a place in line and a link to share (each friend who joins with it moves you up).
   With an invite code: skip the line. Either way a successful signup goes to joined.html, which reads
   the answer from sessionStorage ('clear:joined'), or from the query string if storage is off.
   URL: ?invite=CODE opens the code field filled in; ?ref=CODE and utm_* ride along with the signup.

   Backend: the Clear API's join route (apps/api, POST /api/command/join, the same one the co-op site's
   form uses), set as window.CLEAR_WAITLIST = { endpoint } at build. Request:
     { as: "member", email, invite?, ref?, source: "money", utm_source?, utm_medium?, utm_campaign? }
   Response (201):
     { ok: true, status: "waitlisted", position, link }   a new place in line
     { ok: true, status: "waiting" }                        already on the list: the API emails their place and
                                                            link instead of showing it, so an email address can't
                                                            be looked up from here
     { ok: true, status: "invited" }                        a member's code, redeemed: the API emails the app link
     { ok: true }                                           (today's API, before it returns a status): "You're in line." with no number
   Errors: 400 { error: "invite_invalid" | ... }, 429 when rate-limited.
   With no endpoint (this preview) it simulates. Invite codes look like 7KQ2M-RX4PA (the API's alphabet has no
   0, O, 1, I or L), so a code with any of those fails here; an email starting "again" plays "already waiting". */
(function () {
  const fmt = (n) => '#' + Number(n).toLocaleString('en-US');
  const sim = (body) => new Promise((res) => setTimeout(() => {
    if (body.invite) {
      const ok = /^[A-HJKMNP-Z2-9]{5}-?[A-HJKMNP-Z2-9]{5}$/.test(body.invite);
      return res(ok ? { ok: true, status: 'invited' } : { ok: false, error: 'invite_invalid' });
    }
    if (/^again/.test(body.email)) return res({ ok: true, status: 'waiting' });
    let h = 0; for (const c of body.email) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    const code = h.toString(36).toUpperCase().slice(0, 6).padEnd(6, 'X');
    res({ ok: true, status: 'waitlisted', position: 900 + (h % 1600), link: 'useclear.org/w/' + code });
  }, 650));
  const send = async (body) => {
    const ep = window.CLEAR_WAITLIST && window.CLEAR_WAITLIST.endpoint;
    if (!ep) return sim(body);
    const r = await fetch(ep, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (r.status === 429) return { ok: false, error: 'rate_limited' };
    return r.json().catch(() => ({ ok: false }));
  };

  const KEY = 'clear:joined';
  const goJoined = (r, email) => {
    const v = { status: r.status || '', position: r.position || 0, link: r.link || '', email, at: Date.now() };
    try { sessionStorage.setItem(KEY, JSON.stringify(v)); location.href = 'joined.html'; }
    catch (_) { location.href = 'joined.html?' + new URLSearchParams({ s: v.status, p: v.position, l: v.link }); }
  };
  window.ClearWaitlist = { KEY };

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-wl]').forEach((box) => {
      const $ = (k) => box.querySelector(k);
      const form = $('form.waitlist'); if (!form) return;
      const email = form.querySelector('input[type=email]'), btn = form.querySelector('button[type=submit]');
      const code = $('[data-wl-code]'), codeIn = $('[data-wl-code] input'), cta = $('[data-wl-cta]'), err = $('[data-wl-err]');
      const skip = $('[data-wl-code-on]'), q = new URLSearchParams(location.search), ref = q.get('ref') || '';
      const note = $('[data-waitlist-note]');   /* "in line order" doesn't apply once you're skipping the line */

      const setErr = (msg) => { err.textContent = msg || ''; err.hidden = !msg; };
      const openCode = (val) => {
        code.hidden = false; code.classList.add('is-open'); if (note) note.hidden = true;
        cta.textContent = 'Skip the line';
        if (val) codeIn.value = val.toUpperCase();
      };
      const closeCode = () => {
        code.hidden = true; code.classList.remove('is-open', 'is-bad'); if (note) note.hidden = false;
        codeIn.value = ''; cta.textContent = 'Join the waitlist'; setErr('');
      };
      skip && skip.addEventListener('click', () => { openCode(); codeIn.focus(); });
      $('[data-wl-code-off]').addEventListener('click', () => { closeCode(); email.focus(); });
      codeIn.addEventListener('input', () => { codeIn.value = codeIn.value.toUpperCase().replace(/[^A-Z0-9-]/g, ''); code.classList.remove('is-bad'); setErr(''); });
      if (q.get('invite')) openCode(q.get('invite'));

      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        setErr('');
        if (!email.value || !email.checkValidity()) { setErr('Enter an email address we can send your invite to.'); email.focus(); return; }
        const invite = code.hidden ? '' : codeIn.value.trim();
        if (!code.hidden && !invite) { code.classList.add('is-bad'); setErr('Enter your invite code, or remove it to join the waitlist.'); codeIn.focus(); return; }
        btn.setAttribute('aria-busy', 'true');
        const utm = {}; ['utm_source', 'utm_medium', 'utm_campaign'].forEach((k) => { if (q.get(k)) utm[k] = q.get(k); });
        let r;
        try { r = await send({ as: 'member', email: email.value.trim(), ...(invite && { invite }), ...(ref && { ref }), source: 'money', ...utm }); }
        catch (_) { r = { ok: false, error: 'network' }; }
        if (!r || !r.ok) {
          btn.removeAttribute('aria-busy');
          if (r && r.error === 'invite_invalid') { code.classList.add('is-bad'); setErr('That code didn’t work. Check it, or remove it to join the waitlist.'); codeIn.focus(); }
          else if (r && r.error === 'rate_limited') setErr('Too many tries from here. Wait a minute, then try again.');
          else setErr('Something went wrong on our side. Try again in a moment.');
          return;
        }
        /* the same Umami event the co-op form sends, which the Command Center's Growth page counts */
        try { window.umami && window.umami.track('Join', { as: 'member', from: 'money', status: r.status || 'ok' }); } catch (_) {}
        goJoined(r, email.value.trim());
      });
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

/* full-screen pages (invite.html, joined.html): the street takes the height left under the words.
   --art-h drives the art's scale; below a tenth of the width the scene would crop wrong, so it stops there. */
(function () {
  function fit() {
    document.querySelectorAll('.fs-art').forEach(function (box) {
      var art = box.querySelector('.art-queue'); if (!art) return;
      var h = Math.max(box.clientHeight, box.clientWidth / 10);
      art.style.setProperty('--art-h', Math.round(Math.min(h, 520)) + 'px');
    });
  }
  function init() {
    if (!document.querySelector('.fs-art')) return;
    fit();
    if ('ResizeObserver' in window) document.querySelectorAll('.fs-art').forEach(function (b) { new ResizeObserver(fit).observe(b); });
    else window.addEventListener('resize', fit);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
