/* PostHog error tracking for heycale.com (Cale project). Errors only: no pageviews, no clicks,
   no session recording, no cookies or local storage (memory persistence), no IP. Turn it off
   remotely in PostHog (Project settings > Error tracking > Exception autocapture).

   What may leave the page is an allowlist, enforced in before_send (privacy policy §6: the error, the
   page address, the browser). Everything else the SDK adds (referrer, entry URL, user agent, ...) is
   dropped, so a new SDK property stays out until it is added here. Invite links carry the code in the
   path (/i/CODE) and in the query (/i/?c=CODE), so addresses keep only a known path, never a query or
   hash. Test: tools/test-errors.mjs. */
(function () {
  var KEY = "phc_vKd9ToPKQqDVo9pNnoFb3YL7pMCdRtVttCwp2DLRxwFc";
  var HOST = "heycale.com";
  var PAGES = ["/", "/privacy/", "/support/", "/account/delete/", "/terms/", "/i/"];
  // token and distinct_id (random per page load, kept in memory) are what PostHog needs to accept the
  // event; $process_person_profile: false keeps it from creating a person.
  var KEEP = ["token", "distinct_id", "$process_person_profile", "$lib", "$lib_version",
    "$browser", "$browser_version", "$exception_level", "platform", "site"];

  function safePath(path) {
    if (/^\/i(\/|$)/.test(path)) return "/i/";
    path = path.replace(/index\.html$/, "");
    if (PAGES.indexOf(path) >= 0) return path;
    if (PAGES.indexOf(path + "/") >= 0) return path + "/";
    return /^\/assets\/[a-z0-9_./-]+$/i.test(path) ? path : "/[other]";
  }

  // Own pages keep a known path; other sites keep only the origin; anything else (cale://code/CODE,
  // intent://, file:///Users/name, extensions) keeps only the scheme.
  function safeUrl(raw) {
    var u;
    try { u = new URL(raw); } catch (e) { return "[url]"; }
    if (u.protocol !== "https:" && u.protocol !== "http:") return u.protocol + "//[removed]";
    return u.hostname === HOST ? u.origin + safePath(u.pathname) : u.origin;
  }

  function decode(s) {
    try { return decodeURIComponent(s); } catch (e) { return s; }
  }

  // Values in this page's own address (the invite code, any query value), to blank out wherever they show up.
  function secrets() {
    var found = [];
    function add(v) {
      if (v && v.length >= 4) found.push(v, decode(v), encodeURIComponent(v));
    }
    [location.search, location.hash].forEach(function (part) {
      new URLSearchParams(part.slice(1)).forEach(add);
    });
    var m = location.pathname.match(/^\/i\/([^/]+)/);
    if (m) add(m[1]);
    // Longest first, so a value inside another one doesn't leave a piece behind.
    return found.sort(function (a, b) { return b.length - a.length; });
  }

  function safeText(value, limit) {
    var text = String(value == null ? "" : value)
      .replace(/\b[a-z][a-z0-9+.-]*:\/\/[^\s"'<>()]+/gi, safeUrl)
      .replace(/\/i\/[^\s"'<>()/]+/gi, "/i/[removed]")
      .replace(/[?&#][^\s"'<>()=&]+=[^\s"'<>()]*/g, "[query]")
      .replace(/[^\s"'<>()@:,;]+@[^\s"'<>()@:,;]+\.[^\s"'<>()@:,;]+/g, "[email]")
      .replace(/\+?\d(?:[ .-]?\d){7,}/g, "[number]");
    secrets().forEach(function (v) {
      text = text.replace(new RegExp(v.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi"), "[removed]");
    });
    return text.slice(0, limit);
  }

  function safeFrame(f) {
    return {
      platform: "web:javascript",
      filename: /^[a-z][a-z0-9+.-]*:/i.test(f.filename || "") ? safeUrl(f.filename) : "<anonymous>",
      function: safeText(f.function || "?", 120),
      in_app: !!f.in_app,
      lineno: f.lineno,
      colno: f.colno,
    };
  }

  function safeException(e) {
    var m = e.mechanism || {};
    var out = {
      type: safeText(e.type || "Error", 80),
      value: safeText(e.value, 300),
      mechanism: { type: "generic", handled: !!m.handled, synthetic: !!m.synthetic },
    };
    if (e.stacktrace && e.stacktrace.frames) {
      out.stacktrace = { type: "raw", frames: e.stacktrace.frames.map(safeFrame) };
    }
    return out;
  }

  function beforeSend(event) {
    // No event at all is better than an unfiltered one.
    try {
      if (!event || event.event !== "$exception") return null;
      var from = event.properties, to = {};
      KEEP.forEach(function (k) { if (from[k] !== undefined) to[k] = from[k]; });
      to.$current_url = safeUrl(location.href);
      to.$pathname = safePath(location.pathname);
      to.$host = location.hostname;
      to.$geoip_disable = true;
      to.$exception_list = from.$exception_list.map(safeException);
      return { uuid: event.uuid, event: event.event, properties: to, timestamp: event.timestamp };
    } catch (e) {
      return null;
    }
  }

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
      before_send: beforeSend,
    });
    ph.register({ platform: "web", site: HOST });
  };
  document.head.appendChild(s);
})();
