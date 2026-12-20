/* heycale.com: header shadow, scroll reveal, hero chat demo. No tracking, no storage. */
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Header gets a hairline once the page scrolls.
  var header = document.querySelector('.site-header');
  if (header) {
    var onScroll = function () { header.classList.toggle('scrolled', window.scrollY > 4); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // Reveal sections as they come into view.
  var targets = document.querySelectorAll('.reveal, .end');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
    targets.forEach(function (t) { io.observe(t); });
  } else {
    targets.forEach(function (t) { t.classList.add('in'); });
  }

  // Hero chat demo: steps appear one by one, then the conversation starts over.
  var demo = document.getElementById('demo');
  if (!demo) return;
  var steps = Array.prototype.slice.call(demo.querySelectorAll('[data-step]'));
  var press = demo.querySelector('[data-press]');
  var pressLabel = press ? press.textContent : '';

  function finalState() {
    steps.forEach(function (s) { if (!s.hasAttribute('data-transient')) s.classList.add('show'); });
    if (press) { press.className = 'done'; press.textContent = '기록 완료'; }
  }
  if (reduce) { demo.classList.add('js-demo', 'no-anim'); finalState(); return; }
  demo.classList.add('js-demo');

  // [step index, delay before it in ms]; typing bubbles are removed when the next step shows.
  var plan = [[0, 600], [1, 1300], [2, 700], [3, 1500], ['press', 1500], [4, 650], [5, 1700], [6, 700], [7, 1500], ['end', 4200]];
  var i = 0, timer = null, visible = true, inView = true, running = false;

  function byIndex(n) { return steps.filter(function (s) { return s.getAttribute('data-step') === String(n); })[0]; }
  function reset() {
    steps.forEach(function (s) { s.classList.remove('show'); });
    if (press) { press.className = 'go'; press.textContent = pressLabel; }
    i = 0;
  }
  function tick() {
    if (!visible) { running = false; return; }
    var item = plan[i];
    var what = item[0];
    if (what === 'end') { reset(); }
    else if (what === 'press') { press.className = 'done'; press.textContent = '기록 완료'; i++; }
    else {
      steps.forEach(function (s) { if (s.hasAttribute('data-transient')) s.classList.remove('show'); });
      byIndex(what).classList.add('show');
      i++;
    }
    timer = setTimeout(tick, (plan[i] || plan[0])[1]);
  }
  function start() { if (running) return; running = true; timer = setTimeout(tick, plan[i][1]); }
  function stop() { running = false; clearTimeout(timer); }

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      inView = entries[0].isIntersecting; visible = inView && !document.hidden;
      if (visible) start(); else stop();
    }, { threshold: 0.2 }).observe(demo);
  } else { start(); }
  document.addEventListener('visibilitychange', function () {
    visible = inView && !document.hidden; if (visible) start(); else stop();
  });
})();
