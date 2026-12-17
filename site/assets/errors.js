/* PostHog error tracking for heycale.com (Cale project). Errors only: no pageviews, no clicks,
   no session recording, no cookies or local storage (memory persistence), no IP. Turn it off
   remotely in PostHog (Project settings > Error tracking > Exception autocapture). */
(function () {
  var KEY = "phc_vKd9ToPKQqDVo9pNnoFb3YL7pMCdRtVttCwp2DLRxwFc";
  var s = document.createElement("script");
  s.async = true;
  s.crossOrigin = "anonymous";
  s.src = "https://us-assets.i.posthog.com/static/array.js";
  s.onload = function () {
    var ph = window.posthog;
    if (!ph || typeof ph.init !== "function") return;
    ph.init(KEY, {
      api_host: "https://us.i.posthog.com",
      persistence: "memory",
      autocapture: false,
      capture_pageview: false,
      capture_pageleave: false,
      capture_dead_clicks: false,
      disable_session_recording: true,
      disable_surveys: true,
      advanced_disable_flags: true,
      capture_exceptions: true,
      ip: false,
      person_profiles: "never",
    });
    ph.register({ platform: "web", site: "heycale.com" });
  };
  document.head.appendChild(s);
})();
