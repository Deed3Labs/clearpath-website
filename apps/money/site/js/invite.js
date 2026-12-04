/* invite — where a link lands, full screen.
   /w/<code> (a friend's waitlist link) arrives as ?ref=<code>: join the waitlist, and the friend moves up.
   /i/<code> (a member's invite) arrives as ?invite=<code>: the code field opens filled in, and you skip the line.
   The form itself is js/join.js; this only sets the words. */
(function () {
  document.addEventListener('DOMContentLoaded', () => {
    const s = document.getElementById('invite');
    if (!s) return;
    const q = new URLSearchParams(location.search);
    const set = (k, t) => { const el = s.querySelector(k); if (el) el.textContent = t; };
    if (q.get('invite')) {
      set('[data-iv-k]', 'A member vouched for you');
      set('[data-iv-h]', 'You’re invited.');
      set('[data-iv-say]', 'Add your email to skip the line. Your link to download Clear and open your account comes by email.');
      document.title = 'You’re invited — Clear Money';
    } else if (q.get('ref')) {
      set('[data-iv-k]', 'Sent by a friend');
      document.title = 'Get in line — Clear Money';
    } else {
      set('[data-iv-k]', 'The waitlist');
      document.title = 'Get in line — Clear Money';
    }
  });
})();
