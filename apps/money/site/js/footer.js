/* footer — joining stamps the ticket. js/join.js fires "waitlist:joined" once the waitlist has
   kept the email, not on submit, so a send that fails never stamps it. */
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
    document.addEventListener('waitlist:joined', stamp);
  });
})();
