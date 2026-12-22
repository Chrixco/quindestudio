// GameInventor Help: one search over every help page (index in gihelp-index.js), a topic list that follows your
// reading, questions that open when linked, and the guided contact form on the support page.
(() => {
  const INDEX = window.GIHELP || [];
  document.querySelectorAll('[data-needs-js]').forEach((el) => { el.hidden = false; });
  const toc = document.querySelector('.hp-toc-d');
  if (toc && window.matchMedia('(max-width: 60rem)').matches) toc.open = false;

  const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  // Words people type that the guides spell differently.
  const ALIAS = { excel: 'spreadsheet', csv: 'spreadsheet', sheets: 'spreadsheet', xlsx: 'spreadsheet', printer: 'print', tts: 'tabletop simulator',
    crash: 'recover', crashed: 'recover', lost: 'recover', backup: 'backups', meeple: 'standee', counter: 'token', counters: 'tokens',
    box: 'packaging', word: 'docx', shortcut: 'keys', template: 'blueprint', templates: 'blueprint', hotkey: 'keys', dpi: 'dpi',
    colour: 'color', color: 'colour', grey: 'gray', tile: 'tile', hex: 'hex', cmyk: 'cmyk', bug: 'report a bug' };
  const entries = INDEX.map((e) => ({ ...e, nt: norm(e.t), ns: norm(e.s), nk: e.k }));

  function score(e, terms) {
    let total = 0;
    for (const w of terms) {
      const alt = ALIAS[w];
      const hit = (s) => s.includes(w) || (alt && s.includes(alt));
      if (hit(e.nt)) total += e.nt.startsWith(w) ? 12 : 8;
      else if (hit(e.ns)) total += 4;
      else if (hit(e.nk)) total += 1;
      else return 0;
    }
    return total;
  }

  function search(q, limit = 8) {
    const terms = norm(q).split(/\s+/).filter((w) => w.length > 1 || /\d/.test(w));
    if (!terms.length) return [];
    return entries.map((e) => [score(e, terms), e]).filter(([s]) => s > 0)
      .sort((a, b) => b[0] - a[0]).slice(0, limit).map(([, e]) => e);
  }

  // Loose search for the contact form: any word may match; the more words match, the higher it ranks.
  const STOP = new Set('the a an and or to of in on for my is it do does not dont can cant i we you with when what how why this that at be are from'.split(' '));
  function searchAny(q, limit = 4) {
    const terms = norm(q).split(/[^a-z0-9]+/).filter((w) => w.length > 2 && !STOP.has(w));
    if (!terms.length) return [];
    return entries.map((e) => [terms.reduce((n, w) => n + score(e, [w]), 0), e]).filter(([s]) => s >= 4)
      .sort((a, b) => b[0] - a[0]).slice(0, limit).map(([, e]) => e);
  }

  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // Search box with results list (ARIA combobox).
  const input = document.getElementById('hp-q');
  const list = document.getElementById('hp-results');
  if (input && list) {
    let items = [];
    let active = -1;
    const render = () => {
      const res = search(input.value);
      items = res;
      active = res.length ? 0 : -1;
      if (!input.value.trim()) { list.hidden = true; input.setAttribute('aria-expanded', 'false'); return; }
      list.innerHTML = res.length
        ? res.map((e, i) => `<li id="hp-r${i}" role="option"${i === 0 ? ' aria-selected="true"' : ''}><a href="${e.u}"><b>${esc(e.t)}</b><span class="hp-r-area">${esc(e.a)}</span><span class="hp-r-sum">${esc(e.s)}</span></a></li>`).join('')
        : `<li class="hp-r-none" role="option" aria-disabled="true">No guide matches “${esc(input.value.trim())}”. <a href="/apps/gameinventor/help/contact/">Ask us</a>.</li>`;
      list.hidden = false;
      input.setAttribute('aria-expanded', 'true');
      input.setAttribute('aria-activedescendant', res.length ? 'hp-r0' : '');
    };
    const move = (d) => {
      if (!items.length) return;
      const opts = list.querySelectorAll('[role="option"]');
      opts[active]?.removeAttribute('aria-selected');
      active = (active + d + items.length) % items.length;
      opts[active].setAttribute('aria-selected', 'true');
      opts[active].scrollIntoView({ block: 'nearest' });
      input.setAttribute('aria-activedescendant', `hp-r${active}`);
    };
    let t;
    input.addEventListener('input', () => { clearTimeout(t); t = setTimeout(render, 60); });
    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
      else if (e.key === 'Enter' && items[active]) { e.preventDefault(); location.href = items[active].u; }
      else if (e.key === 'Escape') { input.value = ''; render(); }
    });
    document.addEventListener('click', (e) => { if (!e.target.closest('.hp-search')) { list.hidden = true; input.setAttribute('aria-expanded', 'false'); } });
    input.addEventListener('focus', () => { if (input.value.trim()) render(); });
    document.addEventListener('keydown', (e) => {
      if (e.key === '/' && document.activeElement !== input && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) {
        e.preventDefault(); input.focus();
      }
    });
    const q = new URLSearchParams(location.search).get('q');
    if (q) { input.value = q; render(); }
  }

  // A link to a question opens it.
  const openHash = () => {
    const el = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (el && el.tagName === 'DETAILS') { el.open = true; el.scrollIntoView({ block: 'start' }); }
  };
  window.addEventListener('hashchange', openHash);
  openHash();

  // The topic list marks the guide you are reading.
  const tocLinks = [...document.querySelectorAll('.hp-toc a[href^="#"]')];
  if (tocLinks.length && 'IntersectionObserver' in window) {
    const byId = new Map(tocLinks.map((l) => [l.hash.slice(1), l]));
    const io = new IntersectionObserver((ents) => {
      ents.forEach((en) => {
        if (!en.isIntersecting) return;
        tocLinks.forEach((l) => l.removeAttribute('aria-current'));
        byId.get(en.target.id)?.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-15% 0px -75% 0px' });
    document.querySelectorAll('.hp-art[id]').forEach((s) => io.observe(s));
  }

  // Contact support: topic → suggested guides → a filled-in email.
  const form = document.getElementById('hp-contact-form');
  if (form) {
    const topicInputs = form.querySelectorAll('input[name="topic"]');
    const suggest = document.getElementById('hp-suggest');
    const suggestList = document.getElementById('hp-suggest-list');
    const fields = document.getElementById('hp-fields');
    const bugOnly = form.querySelectorAll('[data-bug]');
    const summary = document.getElementById('hp-f-summary');
    const showSuggestions = () => {
      const topic = form.querySelector('input[name="topic"]:checked');
      if (!topic) return;
      const res = searchAny(summary.value.trim() ? summary.value : (topic.dataset.q || ''), 4);
      suggestList.innerHTML = res.map((e) => `<li><a href="${e.u}" target="_blank" rel="noopener"><b>${esc(e.t)}</b><span>${esc(e.s)}</span></a></li>`).join('');
      suggest.hidden = !res.length;
      fields.hidden = false;
      const isBug = topic.dataset.kind === 'bug';
      bugOnly.forEach((el) => { el.hidden = !isBug; });
    };
    topicInputs.forEach((r) => r.addEventListener('change', showSuggestions));
    let st;
    summary.addEventListener('input', () => { clearTimeout(st); st = setTimeout(showSuggestions, 250); });
    const sys = document.getElementById('hp-f-system');
    if (sys && !sys.value) {
      const p = navigator.userAgentData?.platform || navigator.platform || '';
      sys.placeholder = p ? `For example: ${/mac/i.test(p) ? 'macOS 15.2, MacBook Air M2' : p}` : sys.placeholder;
    }
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const topic = form.querySelector('input[name="topic"]:checked');
      const get = (id) => (document.getElementById(id)?.value || '').trim();
      if (!topic || !get('hp-f-summary')) {
        document.getElementById('hp-f-error').hidden = false;
        (topic ? summary : topicInputs[0]).focus();
        return;
      }
      document.getElementById('hp-f-error').hidden = true;
      const isBug = topic.dataset.kind === 'bug';
      const lines = [
        `Topic: ${topic.value}`, '',
        'What I was trying to do:', get('hp-f-goal') || '-', '',
        isBug ? 'What happened instead:' : 'Details:', get('hp-f-detail') || '-', '',
      ];
      if (isBug) lines.push('Steps to make it happen again:', get('hp-f-steps') || '-', '');
      lines.push(`GameInventor version: ${get('hp-f-version') || '-'}`, `Computer and system: ${get('hp-f-system') || '-'}`, '',
        '(Attach screenshots or the project folder, zipped, if they help.)');
      const to = topic.dataset.to || 'support@quindestudio.com';
      const subject = `GameInventor: ${get('hp-f-summary')}`;
      location.href = `mailto:${to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join('\n'))}`;
      document.getElementById('hp-f-sent').hidden = false;
    });
  }
})();
