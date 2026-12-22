/* GameInventor page: the film player, feature loops that play while in view, and reveal on scroll. */
(function () {
  'use strict';
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('gi-js');

  /* The film: a big play button over the poster; the browser's own controls once it plays.
     The whole poster starts it, it shows when it is loading, it pauses when scrolled away or
     the tab is hidden, it offers to resume where you stopped, and it falls back to a download. */
  var fmt = function (t) { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2); };
  var store = (function () { try { var k = '__gi'; localStorage.setItem(k, k); localStorage.removeItem(k); return localStorage; } catch (e) { return null; } })();
  $$('[data-film]').forEach(function (box) {
    var v = box.querySelector('video'), b = box.querySelector('.gi-play');
    if (!v || !b) return;
    var lbl = b.querySelector('.gi-play-t'), key = 'gi-film:' + (v.currentSrc || (v.querySelector('source') || {}).src || '');
    var started = false, saved = store ? parseFloat(store.getItem(key)) || 0 : 0;
    var label = function (text, aria) { if (lbl) lbl.textContent = text; b.setAttribute('aria-label', aria); };
    var idle = function () {
      if (saved > 3) label('Resume ' + fmt(saved), 'Resume the film from ' + fmt(saved));
      else label(v.duration ? fmt(v.duration) : '1:23', 'Play the film, ' + (v.duration ? fmt(v.duration) : '1 minute 23 seconds'));
    };
    v.removeAttribute('controls');
    b.hidden = false; idle();
    var start = function () {
      if (started) return;
      started = true; b.hidden = true; box.classList.add('is-on');
      v.setAttribute('controls', '');
      var at = saved, seek = function () { if (at > 3 && at < v.duration - 2) { try { v.currentTime = at; } catch (e) {} } };
      if (v.readyState >= 1) seek(); else v.addEventListener('loadedmetadata', seek, { once: true });
      var p = v.play(); if (p && p.catch) p.catch(function () {});
      v.focus({ preventScroll: true });
    };
    b.addEventListener('click', start);
    v.addEventListener('click', function (e) { if (!started) { e.preventDefault(); start(); } });
    v.addEventListener('loadedmetadata', function () { if (!started) idle(); });

    /* Loading: a quiet ring while it waits for data */
    var busy = function (on) { box.classList.toggle('is-busy', on); };
    v.addEventListener('waiting', function () { busy(true); });
    ['playing', 'pause', 'canplay', 'ended', 'error'].forEach(function (ev) { v.addEventListener(ev, function () { busy(false); }); });

    /* Remember where you stopped, for the next visit */
    var last = 0;
    v.addEventListener('timeupdate', function () {
      if (!store || !started || Math.abs(v.currentTime - last) < 2) return;
      last = v.currentTime; store.setItem(key, String(last));
    });

    /* At the end: back to the poster, offer to watch again */
    v.addEventListener('ended', function () {
      started = false; saved = 0; if (store) store.removeItem(key);
      box.classList.remove('is-on'); v.removeAttribute('controls');
      try { v.currentTime = 0; } catch (e) {}
      label('Watch again', 'Watch the film again');
      b.hidden = false; b.focus({ preventScroll: true });
    });

    /* If the file cannot play, say so and offer the download */
    var src = v.querySelector('source');
    (src || v).addEventListener('error', function () {
      if (box.querySelector('.gi-film-err')) return;
      b.hidden = true; v.removeAttribute('controls');
      var m = document.createElement('p'); m.className = 'gi-film-err'; m.setAttribute('role', 'status');
      var a = document.createElement('a'); a.href = (src && src.src) || v.currentSrc; a.textContent = 'download the film (MP4)';
      m.appendChild(document.createTextNode('The film could not play here. You can ')); m.appendChild(a); m.appendChild(document.createTextNode(' instead.'));
      box.appendChild(m);
    });

    /* Pause when it leaves the screen or the tab is hidden (not in picture-in-picture) */
    var pip = function () { return document.pictureInPictureElement === v || v.webkitPresentationMode === 'picture-in-picture'; };
    var fs = function () { return (document.fullscreenElement || document.webkitFullscreenElement) === v || v.webkitDisplayingFullscreen; };
    var hold = function () { if (!v.paused && !pip() && !fs()) v.pause(); };
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.intersectionRatio < 0.2) hold(); }); }, { threshold: 0.2 }).observe(v);
    }
    document.addEventListener('visibilitychange', function () { if (document.hidden) hold(); });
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
