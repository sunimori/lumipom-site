// The build supplies the UI labels. Product copy stays in the site's own dictionaries.
(() => {
  'use strict';
  const labels = /* UI_LABELS */ {};
  const root = document.documentElement;
  const query = document.querySelector('#query');
  const entries = [...document.querySelectorAll('.questions details')];
  const empty = document.querySelector('.empty');
  const copy = document.querySelector('.copy');
  const status = document.querySelector('.email [role=status]');
  const brand = document.querySelector('.brand');
  let ui, timer;
  const fold = text => text.normalize('NFKC').toLocaleLowerCase(root.lang).trim();
  function filter() {
    const words = fold(query.value).split(/\s+/);
    let found = 0;
    entries.forEach(entry => {
      const answer = fold(entry.textContent);
      entry.hidden = !words.every(word => answer.includes(word));
      if (!entry.hidden) found++;
    });
    empty.hidden = found > 0;
  }
  if (query) {
    query.addEventListener('input', filter);
    document.addEventListener('keydown', e => {
      if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey || e.isComposing ||
          e.target.closest('input,textarea,[contenteditable],#languages')) return;
      e.preventDefault();
      query.focus();
    });
    window.addEventListener('pageshow', filter);
  }
  const links = [...document.querySelectorAll('.toc nav a')];
  const sections = [...document.querySelectorAll('article section')];
  let active = -1;
  function track() {
    if (!sections.length) return;
    let current = 0;
    sections.forEach((section, i) => {
      if (section.getBoundingClientRect().top <= 85) current = i;
    });
    if (scrollY + innerHeight >= root.scrollHeight - 2) {
      const target = sections.findIndex(s => '#' + s.id === location.hash);
      current = target >= 0 && sections[target].getBoundingClientRect().top >= 0 ? target : sections.length - 1;
    }
    if (active === current) return;
    active = current;
    links.forEach((link, i) => {
      link.classList.toggle('active', i === current);
      if (i === current) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  if (links.length) {
    for (const event of ['scroll','resize','hashchange','pageshow']) {
      window.addEventListener(event, track, { passive:true });
    }
  }
  function localize() {
    ui = labels[root.lang] || labels.en;
    const studio = new URL(brand.href);
    studio.searchParams.set('lang', root.lang);
    brand.href = studio.href;
    if (document.body.dataset.app === 'kotobaia') {
      const route = location.pathname.split('/')[1];
      if (ui[route]) document.title = ui[route] + ' — Kotobaia';
    }
    document.querySelectorAll('[data-help]').forEach(node => {
      node.textContent = ui[node.dataset.help];
    });
    document.querySelectorAll('[data-help-label]').forEach(node => {
      const label = ui[node.dataset.helpLabel];
      node.setAttribute('aria-label', label);
      if (node === query) node.placeholder = label;
      if (node === copy) node.title = label;
    });
    // The original Kotobaia translations include chapter numbers. The template supplies them.
    document.querySelectorAll('.policy [data-en].chapter').forEach(node => {
      node.textContent = node.textContent.replace(/^\s*[0-9٠-٩]+[.、．]\s*/, '');
    });
    if (query) {
      query.value = '';
      filter();
    }
    status.textContent = '';
    track();
  }
  copy.addEventListener('click', async () => {
    clearTimeout(timer);
    const address = copy.previousElementSibling;
    try {
      await navigator.clipboard.writeText(address.textContent.trim());
      status.textContent = ui.copied;
    } catch {
      const range = document.createRange();
      range.selectNodeContents(address);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = ui.manual;
    }
    timer = setTimeout(() => { status.textContent = ''; }, 2600);
  });
  localize();
  root.classList.add('enhanced');
  if (document.querySelector('[data-help]')) {
    new MutationObserver(localize).observe(root, {attributes:true, attributeFilter:['lang']});
  }
})();
