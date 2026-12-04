/* footer — joining from either form stamps the ticket; the two waitlist forms stay in step. */
(function () {
  document.addEventListener('DOMContentLoaded', () => {
    const t = document.querySelector('#footer .ticket');
    if (!t) return;
    const done = "You're on the list. Your invite comes by email.";
    const stamp = () => {
      t.classList.add('is-in');
      const n = t.querySelector('[data-waitlist-note]');
      if (n) n.textContent = done;
    };
    t.querySelector('form.waitlist')?.addEventListener('submit', stamp);
    document.querySelector('#join form.waitlist')?.addEventListener('submit', stamp);
  });
})();
