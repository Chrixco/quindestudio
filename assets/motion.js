/* Shared motion: reveal on scroll, and muted loops that play only while in view.
   Respects Reduce motion; every loop has a pause button when the page provides one. */
(function () {
  'use strict';
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('m-js');

  var loops = $$('video[data-loop]'), paused = new WeakMap();
  loops.forEach(function (v) {
    var btn = v.parentNode.querySelector('.gi-pp');
    if (still) paused.set(v, true);
    if (!btn) return;
    btn.hidden = false;
    var show = function () {
      var s = !!paused.get(v);
      btn.setAttribute('aria-pressed', s ? 'true' : 'false');
      btn.setAttribute('aria-label', s ? 'Play this clip' : 'Pause this clip');
    };
    show();
    btn.addEventListener('click', function () {
      paused.set(v, !paused.get(v)); show();
      if (paused.get(v)) v.pause(); else { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    });
  });

  if (!('IntersectionObserver' in window)) { $$('[data-reveal]').forEach(function (el) { el.classList.add('is-in'); }); return; }
  var vio = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var v = e.target;
      if (e.isIntersecting) { v.preload = 'auto'; if (!paused.get(v)) { var p = v.play(); if (p && p.catch) p.catch(function () {}); } }
      else v.pause();
    });
  }, { threshold: 0.35 });
  loops.forEach(function (v) { vio.observe(v); });
  var rio = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); rio.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -10% 0px' });
  $$('[data-reveal]').forEach(function (el) { rio.observe(el); });
})();
