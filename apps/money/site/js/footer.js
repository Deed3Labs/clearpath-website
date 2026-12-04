/* footer — joining from either form stamps the ticket; the two waitlist forms stay in step. */
(function () {
  document.addEventListener('DOMContentLoaded', () => {
    const t = document.querySelector('#footer .ticket');
    if (!t) return;
    const stamp = (invited) => {
      t.classList.toggle('is-in', invited !== null);
      const n = t.querySelector('[data-waitlist-note]');
      if (!n) return;
      if (!n.dataset.idle) n.dataset.idle = n.textContent;
      n.textContent = invited === null ? n.dataset.idle
        : invited ? 'You\u2019re in. Check your email to download Clear.' : 'You\u2019re on the list. Your invite comes by email.';
    };
    t.querySelector('form.waitlist')?.addEventListener('submit', () => stamp(false));
    /* #join says when a signup actually went through (and when "Not you?" undoes it) */
    document.addEventListener('waitlist:joined', (e) => stamp(!!(e.detail && e.detail.invited)));
    document.addEventListener('waitlist:reset', () => stamp(null));
  });
})();
