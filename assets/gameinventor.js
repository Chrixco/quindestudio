/* GameInventor page: the film's play button, feature loops that play while in view, and reveal on scroll. */
(function () {
  'use strict';
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('gi-js');

  /* The film: a big play button; the browser's own controls once it plays */
  $$('[data-film]').forEach(function (box) {
    var v = box.querySelector('video'), b = box.querySelector('.gi-play');
    if (!v || !b) return;
    v.removeAttribute('controls');
    b.hidden = false;
    b.addEventListener('click', function () {
      b.hidden = true;
      v.setAttribute('controls', '');
      var p = v.play(); if (p && p.catch) p.catch(function () {});
      v.focus();
    });
    v.addEventListener('ended', function () { b.hidden = false; v.removeAttribute('controls'); });
  });

  /* Feature loops: play in view, pause out of view; a button to stop them (WCAG 2.2.2) */
  var loops = $$('video[data-loop]');
  var paused = new WeakMap();
  loops.forEach(function (v) {
    var btn = v.parentNode.querySelector('.gi-pp');
    if (btn) {
      btn.hidden = false;
      var set = function (stopped) {
        paused.set(v, stopped);
        btn.setAttribute('aria-pressed', stopped ? 'true' : 'false');
        btn.setAttribute('aria-label', stopped ? 'Play this clip' : 'Pause this clip');
        if (stopped) v.pause(); else { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      };
      btn.addEventListener('click', function () { set(!paused.get(v)); });
      if (still) { paused.set(v, true); btn.setAttribute('aria-pressed', 'true'); btn.setAttribute('aria-label', 'Play this clip'); }
    }
  });
  if ('IntersectionObserver' in window) {
    var vio = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target;
        if (e.isIntersecting) {
          if (v.preload !== 'auto') { v.preload = 'auto'; }
          if (!paused.get(v) && !still) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
        } else { v.pause(); }
      });
    }, { threshold: 0.35 });
    loops.forEach(function (v) { vio.observe(v); });

    var rio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); rio.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -12% 0px' });
    $$('[data-reveal]').forEach(function (el) { rio.observe(el); });
  } else {
    $$('[data-reveal]').forEach(function (el) { el.classList.add('is-in'); });
  }
})();
