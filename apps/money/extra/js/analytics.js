/* Umami on useclear.org, for the Clear Command Center's Growth page, which reads the numbers back
   through Umami's API. Umami is self-hosted, open source and cookie-free.

   This is not part of the design source (it lives in extra/, not site/): the build
   (scripts/build.mjs, change 6) copies it to dist/js/ and adds it, and the
   tracker after it, only when NEXT_PUBLIC_UMAMI_SRC and NEXT_PUBLIC_UMAMI_WEBSITE_ID are set, and
   the tracker's data-domains keeps the count to useclear.org and www, so a preview or a local
   build never sends a page view. It does what the co-op site's tracker does
   (apps/coop/components/analytics/Analytics.tsx):

   - every event leaves without its hash and with only its utm_ parameters: a poster's QR says
     utm_source=poster, which is how Growth tells poster visits apart, and an invite's ?ref= or
     ?invite= code is nobody else's business;
   - "Leave", once a page view, as the page closes or its tab goes hidden: Growth times a page from
     its view to the visit's next event, so without it the last page of a visit has no time.

   js/join.js sends the "Join" event itself, once the waitlist has kept the answer. */
(function (w, d) {
  function cleanUrl(u) {
    if (!u) return u;
    try {
      var relative = !/^[a-z][a-z0-9+.-]*:/i.test(u);
      var url = new URL(u, w.location.origin);
      url.hash = '';
      Array.from(url.searchParams.keys()).forEach(function (k) {
        if (k.indexOf('utm_') !== 0) url.searchParams.delete(k);
      });
      return relative ? url.pathname + url.search : url.toString();
    } catch (_) {
      return u;
    }
  }
  w.clearUmamiCleanUrl = cleanUrl;
  w.clearUmamiBeforeSend = function (type, payload) {
    var out = {};
    for (var k in payload) out[k] = payload[k];
    if (typeof out.url === 'string') out.url = cleanUrl(out.url);
    if (typeof out.referrer === 'string') out.referrer = cleanUrl(out.referrer);
    return out;
  };

  var left = false;
  function leave() {
    if (left || !w.umami) return;
    left = true;
    try {
      w.umami.track('Leave');
    } catch (_) {
      /* analytics never gets in the way of the page */
    }
  }
  w.addEventListener('pagehide', leave);
  d.addEventListener('visibilitychange', function () {
    if (d.visibilityState === 'hidden') leave();
  });
  // a page brought back from the back/forward cache is a new view, as Umami counts it
  w.addEventListener('pageshow', function (e) {
    if (e.persisted) left = false;
  });
})(window, document);
