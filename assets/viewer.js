/* Image viewer and carousels, for every page of the site.
 *
 * Viewer: click any content image to see it large on liquid glass. Close with the × button,
 * Esc, or a click anywhere outside the frame. Arrows, ‹ › keys and swipes step through the
 * other images: those of the same carousel, or the page's other images.
 * Left alone: images inside links or buttons, SVG, anything shown under 180 px wide, anything
 * inside [data-no-zoom], and elements that have their own zoom or tilt ([data-zoom], [data-tilt]).
 *
 * Carousels: <div class="carousel" data-carousel> with .car-viewport > .car-track > .car-slide,
 * and .car-prev / .car-next buttons and an empty .car-dots. Scroll-snap does the sliding;
 * this script adds the buttons, dots and keyboard.
 *
 * No inline styles or scripts are needed, so it works under the site's CSP.
 */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var MIN = 180;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- which images can be enlarged ---------- */
  function isZoomable(img) {
    if (!img || img.tagName !== 'IMG') return false;
    /* elements with their own zoom or tilt (the Magic Mountain cards, tiles and tilt photos) keep it */
    if (img.closest('[data-no-zoom], [data-zoom], [data-tilt], button, label, .vw')) return false;
    var a = img.closest('a');
    if (a && !a.classList.contains('zoom')) return false;
    var src = img.currentSrc || img.src || '';
    if (/\.svg(\?|$)/i.test(src)) return false;
    var r = img.getBoundingClientRect();
    return r.width >= MIN && r.height > 0;
  }

  function largest(srcset) {
    var best = null, bw = -1;
    (srcset || '').split(',').forEach(function (part) {
      var p = part.trim().split(/\s+/), w = parseInt(p[1], 10) || 0;
      if (p[0] && w > bw) { bw = w; best = p[0]; }
    });
    return best;
  }

  function fullSrc(img) {
    var a = img.closest('a.zoom');
    if (a) return a.getAttribute('href');
    var pic = img.parentElement && img.parentElement.tagName === 'PICTURE' ? img.parentElement : null;
    var cands = [img.getAttribute('srcset')];
    if (pic) $$('source', pic).forEach(function (s) { cands.push(s.getAttribute('srcset')); });
    for (var i = 0; i < cands.length; i++) { var l = largest(cands[i]); if (l) return l; }
    return img.currentSrc || img.src;
  }

  function caption(img) {
    var a = img.closest('a.zoom');
    if (a && a.getAttribute('data-caption')) return a.getAttribute('data-caption');
    var fig = img.closest('figure');
    var fc = fig && $('figcaption', fig);
    return fc ? fc.textContent.trim() : '';
  }

  function group(img) {
    var car = img.closest('[data-carousel]');
    var pool = car ? $$('.car-slide img', car) : $$('img').filter(function (i) { return !i.closest('[data-carousel]'); });
    var seen = {}, out = [];
    pool.forEach(function (i) {
      if (i !== img && !(car ? true : isZoomable(i))) return;
      var s = fullSrc(i); if (seen[s]) return; seen[s] = 1;
      out.push(i);
    });
    return out;
  }

  /* ---------- the viewer ---------- */
  if (typeof HTMLDialogElement === 'undefined') return;
  var dlg = document.createElement('dialog');
  dlg.className = 'vw';
  dlg.setAttribute('aria-label', 'Image viewer');
  dlg.innerHTML =
    '<div class="vw-stage">' +
      '<figure class="vw-frame"><img class="vw-img" alt=""><figcaption class="vw-cap"></figcaption></figure>' +
    '</div>' +
    '<button type="button" class="vw-btn vw-close" aria-label="Close image">' +
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' +
    '<button type="button" class="vw-btn vw-prev" aria-label="Previous image">' +
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button>' +
    '<button type="button" class="vw-btn vw-next" aria-label="Next image">' +
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button>' +
    '<p class="vw-count" aria-live="polite"></p>';
  document.body.appendChild(dlg);
  var vImg = $('.vw-img', dlg), vCap = $('.vw-cap', dlg), vCount = $('.vw-count', dlg);
  var list = [], cur = 0, opener = null;

  function show(i) {
    cur = (i + list.length) % list.length;
    var img = list[cur];
    dlg.classList.add('vw-loading');
    vImg.onload = function () { dlg.classList.remove('vw-loading'); };
    vImg.src = fullSrc(img);
    vImg.alt = img.alt || '';
    var c = caption(img); vCap.textContent = c; vCap.hidden = !c;
    var many = list.length > 1;
    $('.vw-prev', dlg).hidden = !many; $('.vw-next', dlg).hidden = !many; vCount.hidden = !many;
    vCount.textContent = (cur + 1) + ' / ' + list.length;
  }

  function open(img) {
    list = group(img); if (!list.length) return;
    opener = img.closest('a.zoom') || img;
    show(Math.max(0, list.indexOf(img)));
    document.documentElement.classList.add('vw-open');
    dlg.showModal();
    if (!reduce) { dlg.classList.remove('vw-in'); void dlg.offsetWidth; dlg.classList.add('vw-in'); }
  }

  function close() { if (dlg.open) dlg.close(); }
  dlg.addEventListener('close', function () {
    document.documentElement.classList.remove('vw-open');
    vImg.removeAttribute('src');
    if (opener && opener.focus) { if (opener.tagName === 'IMG' && !opener.hasAttribute('tabindex')) opener.setAttribute('tabindex', '-1'); opener.focus({ preventScroll: true }); }
  });

  $('.vw-close', dlg).addEventListener('click', close);
  $('.vw-prev', dlg).addEventListener('click', function () { show(cur - 1); });
  $('.vw-next', dlg).addEventListener('click', function () { show(cur + 1); });
  /* a click anywhere that is not the frame or a button closes */
  dlg.addEventListener('click', function (e) {
    if (!e.target.closest('.vw-frame, .vw-btn')) close();
  });
  dlg.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { e.preventDefault(); show(cur - 1); }
    if (e.key === 'ArrowRight') { e.preventDefault(); show(cur + 1); }
  });
  /* swipe */
  var sx = null, sy = null;
  dlg.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
  dlg.addEventListener('touchend', function (e) {
    if (sx === null || list.length < 2) return;
    var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy; sx = null;
    if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.4) show(cur + (dx < 0 ? 1 : -1));
  });

  /* open on click (delegated, so images added later work too) */
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var img = e.target.closest ? e.target.closest('img') : null;
    if (!img || dlg.contains(img) || !isZoomable(img)) return;
    e.preventDefault();
    open(img);
  });

  /* zoom cursor and keyboard access on the images that open */
  function mark() {
    $$('img').forEach(function (img) {
      if (dlg.contains(img)) return;
      var z = isZoomable(img);
      img.classList.toggle('vw-zoomable', z);
      if (z && !img.closest('a') && !img.hasAttribute('tabindex')) { img.setAttribute('tabindex', '0'); img.setAttribute('data-vw-tab', ''); }
      if (!z && img.hasAttribute('data-vw-tab')) { img.removeAttribute('tabindex'); img.removeAttribute('data-vw-tab'); }
    });
  }
  document.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('vw-zoomable') && e.target.tagName === 'IMG') {
      e.preventDefault(); open(e.target);
    }
  });
  var t; function later() { clearTimeout(t); t = setTimeout(mark, 150); }
  window.addEventListener('load', mark); window.addEventListener('resize', later); mark();

  /* ---------- carousels ---------- */
  $$('[data-carousel]').forEach(function (car) {
    var vp = $('.car-viewport', car), slides = $$('.car-slide', car), dots = $('.car-dots', car);
    var prev = $('.car-prev', car), next = $('.car-next', car);
    if (!vp || slides.length < 2) { if (prev) prev.hidden = true; if (next) next.hidden = true; return; }
    var buttons = [];
    if (dots) slides.forEach(function (s, i) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'car-dot';
      b.setAttribute('aria-label', 'Show image ' + (i + 1) + ' of ' + slides.length);
      b.addEventListener('click', function () { go(i); });
      dots.appendChild(b); buttons.push(b);
    });
    function index() {
      var mid = vp.scrollLeft + vp.clientWidth / 2, best = 0, bd = Infinity;
      slides.forEach(function (s, i) { var c = s.offsetLeft + s.offsetWidth / 2, d = Math.abs(c - mid); if (d < bd) { bd = d; best = i; } });
      return best;
    }
    function go(i) {
      i = (i + slides.length) % slides.length;
      var s = slides[i];
      vp.scrollTo({ left: s.offsetLeft - (vp.clientWidth - s.offsetWidth) / 2, behavior: reduce ? 'auto' : 'smooth' });
    }
    function update() {
      var i = index();
      buttons.forEach(function (b, j) { if (j === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
      slides.forEach(function (s, j) { s.classList.toggle('is-active', j === i); });
    }
    prev.addEventListener('click', function () { go(index() - 1); });
    next.addEventListener('click', function () { go(index() + 1); });
    car.addEventListener('keydown', function (e) {
      if (e.target.closest('.car-dots')) return;
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(index() - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); go(index() + 1); }
    });
    var raf = 0; vp.addEventListener('scroll', function () { cancelAnimationFrame(raf); raf = requestAnimationFrame(update); }, { passive: true });
    window.addEventListener('resize', update);
    update();
  });
})();
