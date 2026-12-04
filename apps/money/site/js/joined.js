/* joined — the confirmation, full screen. Reads what the join form stored (sessionStorage 'clear:joined',
   or ?s=&p=&l= when storage is off). Nothing stored means nobody just joined: back to the form. */
(function () {
  document.addEventListener('DOMContentLoaded', () => {
    const top = document.querySelector('#joined [data-jd]');
    if (!top) return;
    const KEY = 'clear:joined', q = new URLSearchParams(location.search);
    let v = null;
    try { v = JSON.parse(sessionStorage.getItem(KEY) || 'null'); } catch (_) {}
    if (!v && q.has('s')) v = { status: q.get('s'), position: +q.get('p') || 0, link: q.get('l') || '', email: '' };
    if (!v) { location.replace('index.html#join'); return; }

    const $ = (k) => top.querySelector(k);
    const S = {
      waitlisted: ['Your place in line', '#' + Number(v.position).toLocaleString('en-US'), 'Invites go out by email, in line order. Every friend who joins with your link moves you up.'],
      waiting: ['Already on the list', 'Welcome back.', 'We just emailed you your place in line and your link to share.'],
      invited: ['Invite accepted', 'You’re in.', 'Check your email for the link to download Clear and open your account.'],
      '': ['On the list', 'You’re in line.', 'Your invite comes by email when it’s your turn.'],
    };
    const st = S[v.status] ? v.status : '';
    const [k, h, say] = S[st];
    $('[data-jd-k]').textContent = k;
    $('[data-jd-h]').textContent = h;
    $('[data-jd-h]').classList.toggle('is-num', st === 'waitlisted');
    $('[data-jd-say]').textContent = say;
    $('[data-jd-share]').hidden = st !== 'waitlisted';
    if (st === 'waitlisted') $('[data-jd-link]').value = v.link;
    $('[data-jd-email]').textContent = v.email;
    $('.fs-sent').hidden = !v.email;
    document.title = (st === 'invited' ? 'You’re in' : 'You’re on the list') + ' — Clear Money';

    // the street: you're in your spot; the tag says which
    const art = document.querySelector('#joined .art-queue');
    const tagB = art && art.querySelector('.aq-tag-b');
    if (tagB) tagB.textContent = st === 'invited' ? 'You’re in' : 'On the list';
    if (art) requestAnimationFrame(() => art.classList.add('is-in'));
    top.hidden = false;

    const copy = $('[data-jd-copy]'), copyT = $('[data-jd-copy-t]'), link = $('[data-jd-link]');
    copy.addEventListener('click', async () => {
      const url = 'https://' + link.value;
      try { await navigator.clipboard.writeText(url); } catch (_) { link.select(); document.execCommand && document.execCommand('copy'); }
      copyT.textContent = 'Copied'; clearTimeout(copy._t); copy._t = setTimeout(() => { copyT.textContent = 'Copy link'; }, 1800);
    });
    link.addEventListener('focus', () => link.select());
    const nat = $('[data-jd-native]');
    if (navigator.share && st === 'waitlisted') {
      nat.hidden = false;
      nat.addEventListener('click', () => navigator.share({ title: 'Clear Money', text: 'Join me on the Clear Money waitlist.', url: 'https://' + link.value }).catch(() => {}));
    }
    $('[data-jd-reset]').addEventListener('click', () => { try { sessionStorage.removeItem(KEY); } catch (_) {} });
  });
})();
