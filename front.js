/* The front page's figure (scripts/news_front.py): select a mark and read it in the panel. Without this script the
   marks are links and the panel shows the newest article. An article's banner is read from its own page. */
(() => {
  'use strict';
  const figure = document.querySelector('.news-figure');
  const panel = document.querySelector('.front-panel');
  if (!figure || !panel) return;
  const part = name => panel.querySelector(name);
  const names = JSON.parse(document.getElementById('front-places').textContent);
  const order = [...figure.querySelectorAll('td .mark')].sort((a, b) => a.dataset.day.localeCompare(b.dataset.day));
  const byId = new Map(order.map(mark => [mark.dataset.id, mark]));
  const stacked = window.matchMedia('(max-width: 900px)');
  const banners = new Map();
  let selected = figure.querySelector('.mark.is-selected');
  const opening = selected;
  if (!selected) return;
  banners.set(selected, part('.front-banner').innerHTML);

  const visible = mark => mark.offsetParent !== null;

  function showBanner(mark) {
    const box = part('.front-banner');
    box.innerHTML = banners.get(mark) || '';
    if (banners.has(mark) || !mark.classList.contains('mark-article')) return;
    fetch(mark.href).then(reply => reply.ok ? reply.text() : '').then(text => {
      const svg = new DOMParser().parseFromString(text, 'text/html').querySelector('.article-banner svg');
      if (svg) {
        const holder = document.createElement('div');
        holder.className = 'article-figure card-figure card-banner';
        holder.setAttribute('aria-hidden', 'true');
        svg.removeAttribute('role'); svg.removeAttribute('aria-label');
        holder.append(svg);
        banners.set(mark, holder.outerHTML);
      } else banners.set(mark, '');
      if (selected === mark) box.innerHTML = banners.get(mark);
    }).catch(() => {});
  }

  function showPlaces(mark) {
    const line = document.createElement('p');
    line.className = 'project-places';
    const head = document.createElement('span');
    head.className = 'project-places-head'; head.textContent = 'Concerns';
    line.append(head);
    for (const id of (mark.dataset.places || '').split(' ').filter(id => names[id])) {
      const link = document.createElement('a');
      const dot = document.createElement('span');
      link.href = `../map/places/${id}.html`;
      dot.className = 'dot'; dot.style.background = `var(${names[id][1]})`;
      link.append(dot, names[id][0]);
      line.append(' ', link);
    }
    part('.front-places').replaceChildren(...(line.children.length > 1 ? [line] : []));
  }

  function select(mark, focus) {
    selected.classList.remove('is-selected');
    selected.tabIndex = -1;
    selected = mark;
    mark.classList.add('is-selected');
    mark.tabIndex = 0;
    if (focus) mark.focus({preventScroll: true});
    const {day, label, text} = mark.dataset;
    const title = mark.dataset.title || mark.title;
    const time = document.createElement('time');
    time.dateTime = day;
    time.textContent = new Date(day + 'T00:00:00').toLocaleDateString('en-GB', {day: 'numeric', month: 'long', year: 'numeric'});
    const link = document.createElement('a');
    link.href = mark.getAttribute('href'); link.textContent = title;
    if (window.MathJax?.typesetClear) MathJax.typesetClear([panel]);
    part('.story-label').replaceChildren(label + ' · ', time);
    part('h2').replaceChildren(link);
    part('.story-summary').textContent = text;
    showPlaces(mark);
    showBanner(mark);
    if (/\\[([]/.test(title + text) && window.MathJax?.typesetPromise) MathJax.typesetPromise([part('h2'), part('.story-summary')]).catch(() => {});
    steps();
  }

  function neighbour(step) {
    const list = order.filter(visible);
    return list[list.indexOf(selected) + step];
  }

  function steps() {
    for (const button of panel.querySelectorAll('[data-step]')) button.disabled = !neighbour(Number(button.dataset.step));
  }

  function choose(mark, focus) {
    select(mark, focus);
    history.replaceState(null, '', '#at=' + encodeURIComponent(mark.dataset.id));
  }

  // The marks are small: a click or tap beside one takes the nearest within reach.
  function nearest(event) {
    let best = null, reach = 22;
    for (const mark of order) {
      if (!visible(mark)) continue;
      const box = mark.getBoundingClientRect();
      const distance = Math.hypot(event.clientX - box.x - box.width / 2, event.clientY - box.y - box.height / 2);
      if (distance < reach) { best = mark; reach = distance; }
    }
    return best;
  }

  figure.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.target.closest('th a')) return;
    const mark = event.target.closest('td .mark') || (event.target.closest('td') && nearest(event));
    if (!mark) return;
    event.preventDefault();
    choose(mark, false);
    if (stacked.matches) panel.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest'});
  });

  // One mark is in the tab order. Left and right go through the items by date, up and down to the nearest mark of another
  // field; Enter selects, and the panel's title is the link.
  figure.addEventListener('keydown', event => {
    if (!event.target.matches('td .mark')) return;
    const step = {ArrowLeft: -1, ArrowRight: 1}[event.key];
    let mark = step && neighbour(step);
    if (event.key === 'ArrowUp' || event.key === 'ArrowDown') {
      const from = selected.getBoundingClientRect();
      const down = event.key === 'ArrowDown';
      let row = selected.closest('tr');
      do row = down ? row.nextElementSibling : row.previousElementSibling; while (row && ![...row.querySelectorAll('td .mark')].some(visible));
      if (row) mark = [...row.querySelectorAll('td .mark')].filter(visible)
        .sort((a, b) => Math.abs(a.getBoundingClientRect().x - from.x) - Math.abs(b.getBoundingClientRect().x - from.x))[0];
    } else if (!step) return;
    event.preventDefault();
    if (mark) choose(mark, true);
  });

  panel.addEventListener('click', event => {
    const button = event.target.closest('[data-step]');
    const mark = button && neighbour(Number(button.dataset.step));
    if (mark) choose(mark, false);
  });

  function fromAddress() {
    const id = location.hash.startsWith('#at=') ? decodeURIComponent(location.hash.slice(4)) : '';
    const mark = byId.get(id) || opening;
    if (mark !== selected) select(mark, false);
  }
  for (const mark of order) mark.tabIndex = mark === selected ? 0 : -1;
  part('.front-steps').hidden = false;
  panel.setAttribute('aria-live', 'polite');
  window.addEventListener('hashchange', fromAddress);
  stacked.addEventListener('change', steps);
  steps();
  fromAddress();
})();
