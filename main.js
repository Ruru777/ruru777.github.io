'use strict';

const header = document.querySelector('.header');
const menu = document.querySelector('.menu-toggle');
const navigation = document.getElementById('navigation');
const links = [...navigation.querySelectorAll('a')];
const sections = links.map(link => document.querySelector(link.hash));
const contactLink = header.querySelector('.contact-link');
const contact = document.getElementById('contact');
header.classList.add('interactive');

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  navigation.classList.toggle('open', open);
}

menu.addEventListener('click', () => setMenu(!navigation.classList.contains('open')));
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) setMenu(false);
});
header.addEventListener('focusout', event => {
  if (!header.contains(event.relatedTarget)) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && navigation.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});

function indicateLocation() {
  const threshold = header.offsetHeight + window.innerHeight * 0.22;
  // Publications and Grants share a row. Use the selected link to distinguish them.
  const index = sections.findLastIndex(section =>
    (section.id !== 'grants' || location.hash === '#grants') &&
    section.getBoundingClientRect().top <= threshold
  );
  let current = links[Math.max(0, index)];
  if (contact.getBoundingClientRect().bottom <= window.innerHeight + 2) {
    current = location.hash === '#about' ? links[links.length - 1] : contactLink;
  }
  const previous = header.querySelector('[aria-current]');
  if (current === previous) return;
  previous?.removeAttribute('aria-current');
  current.setAttribute('aria-current', 'location');
}
window.addEventListener('scroll', indicateLocation, { passive: true });
window.addEventListener('resize', indicateLocation);
window.addEventListener('hashchange', indicateLocation);
indicateLocation();

const papers = [...document.querySelectorAll('.paper-list li')];
const paperPreviewCount = 5;
const filter = document.getElementById('topic-filter');
const showPapers = document.getElementById('show-papers');
const paperStatus = document.getElementById('paper-status');
filter.hidden = false;

function updatePapers(expanded) {
  const unfiltered = filter.value === 'all';
  const matches = papers.filter(item =>
    unfiltered || item.dataset.topics.split(' ').includes(filter.value)
  );
  const visible = expanded ? matches : matches.slice(0, paperPreviewCount);
  papers.forEach(item => { item.hidden = !visible.includes(item); });
  showPapers.hidden = matches.length <= paperPreviewCount;
  showPapers.setAttribute('aria-expanded', String(expanded));
  showPapers.querySelector('span').textContent = expanded ? 'Show fewer papers' : 'Show more papers';
  paperStatus.textContent = 'Showing ' + visible.length + ' of ' + matches.length + ' matching papers.';
  if (expanded) {
    matches[paperPreviewCount]?.querySelector('a').focus({ preventScroll: true });
  }
}
filter.addEventListener('change', () => updatePapers(false));
showPapers.addEventListener('click', () => {
  const expand = showPapers.getAttribute('aria-expanded') !== 'true';
  updatePapers(expand);
  if (!expand) {
    document.getElementById('publications').scrollIntoView();
  }
});
updatePapers(false);

// Each half-wave spans four columns. Its extrema are on vertical grid lines,
// so joining consecutive crossings gives one straight segment per cut cell.
function setupMeshDemo(demo) {
  if (!demo) return;
  const [unfitted, polygonal] = demo.querySelectorAll('.mesh-diagrams svg');
  const slider = demo.querySelector('input');
  const cell = 28, width = 12 * cell, height = 6 * cell;
  const halfWave = 4 * cell, amplitude = 36;
  let grid = '';
  for (let x = 0; x <= width; x += cell) grid += `M${x} 0V${height}`;
  for (let y = 0; y <= height; y += cell) grid += `M0 ${y}H${width}`;

  function draw(plot, points, vertices) {
    const path = 'M' + points.join('L');
    plot.innerHTML = `
      <rect width="${width}" height="${height}" fill="white"/>
      <path d="${path}V${height}H0Z" fill="#ace9ef"/>
      <path d="${grid}" stroke="#5487b0" fill="none"/>
      <path d="${path}" stroke="#d85c2e" stroke-width="2.8" stroke-linejoin="round" fill="none"/>
      ${vertices ? points.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3" fill="#104b95"/>`).join('') : ''}`;
  }

  function update() {
    const center = height / 2 + slider.valueAsNumber;
    const curve = x => center - amplitude * Math.cos(Math.PI * x / halfWave);
    const samples = [];
    const crossings = [];
    for (let x = 0; x <= width; x += 2) {
      samples.push([x, curve(x)]);
      if (x % cell === 0) crossings.push([x, curve(x)]);
    }
    for (let y = cell; y < height; y += cell) {
      if (Math.abs(center - y) >= amplitude) continue;
      const distance = halfWave * Math.acos((center - y) / amplitude) / Math.PI;
      // A crossing at a grid vertex has already been counted.
      if (Math.abs(distance / cell - Math.round(distance / cell)) < 1e-8) continue;
      crossings.push([distance, y], [2 * halfWave - distance, y], [2 * halfWave + distance, y]);
    }
    draw(unfitted, samples, false);
    draw(polygonal, crossings.sort((a, b) => a[0] - b[0]), true);
  }
  slider.addEventListener('input', update);
  demo.addEventListener('toggle', () => {
    if (demo.open) demo.scrollIntoView({ block: 'start' });
  });
  demo.hidden = false;
  update();
}

function setupComparison(group) {
  const select = group.querySelector('select');
  const panels = group.querySelectorAll('[data-panel]');
  const captions = group.querySelectorAll('[data-caption]');
  function update() {
    const setting = select.selectedOptions[0].text;
    captions.forEach(caption => {
      caption.hidden = caption.dataset.caption !== select.value;
    });
    panels.forEach(link => {
      const panel = link.dataset.panel.replace('{value}', select.value);
      const image = link.querySelector('img');
      link.href = 'assets/imaging/' + panel + '.png';
      image.src = link.href;
      image.alt = link.dataset.description + ' (' + setting + ')';
    });
  }
  select.addEventListener('change', update);
  select.closest('label').hidden = false;
  update();
}

function setupFlowMovie(figure) {
  const image = figure.querySelector('img');
  const poster = image.src;
  const movie = figure.querySelector('a').href;
  const button = figure.querySelector('button');

  function play(playing) {
    image.src = playing ? movie : poster;
    button.textContent = playing ? 'Show final paths' : 'Play animation';
  }

  button.addEventListener('click', () => play(image.src !== movie));
  button.hidden = false;
  play(!window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  dialog.addEventListener('close', () => play(false), { once: true });
}

const dialog = document.querySelector('dialog');

function setupLearningTabs(content, initialPanel) {
  const tablist = content.querySelector('.learning-tabs');
  const panels = [...content.querySelectorAll('.learning-panel')];
  const initialIndex = panels.findIndex(panel => panel.id === initialPanel);
  const tabs = panels.map((panel, index) => {
    const title = panel.querySelector('h3');
    const tab = document.createElement('button');
    tab.type = 'button';
    tab.textContent = title.textContent;
    title.hidden = true;
    // The original sections keep their fragment IDs for direct links.
    tab.id = 'tab-' + panel.id;
    panel.id = 'panel-' + panel.id;
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', panel.id);
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', tab.id);
    tab.addEventListener('click', () => activate(index));
    tablist.append(tab);
    return tab;
  });

  function activate(index) {
    tabs.forEach((tab, i) => {
      tab.setAttribute('aria-selected', i === index);
      tab.tabIndex = i === index ? 0 : -1;
      panels[i].hidden = i !== index;
    });
    dialog.scrollTop = 0;
  }

  tablist.addEventListener('keydown', event => {
    const index = tabs.indexOf(event.target);
    const destinations = {
      ArrowLeft: (index + tabs.length - 1) % tabs.length,
      ArrowRight: (index + 1) % tabs.length,
      Home: 0,
      End: tabs.length - 1
    };
    const next = destinations[event.key];
    if (next === undefined) return;
    event.preventDefault();
    activate(next);
    tabs[next].focus();
  });
  tablist.hidden = false;
  activate(initialIndex < 0 ? 0 : initialIndex);
}

if (typeof dialog.showModal === 'function') {
  const notes = document.querySelector('.topic-notes');
  const content = document.getElementById('detail-content');
  const related = dialog.querySelector('a[href="#publications"]');
  const wideScreen = window.matchMedia('(min-width: 801px)');
  notes.hidden = true;

  function placePublicationLink() {
    const options = wideScreen.matches && content.querySelector('.learning-options, .tpd-heading');
    (options || dialog.querySelector('.dialog-body')).append(related);
  }
  wideScreen.addEventListener('change', placePublicationLink);

  function showTopic(topic, initialPanel) {
    content.replaceChildren(...Array.from(topic.children, child => child.cloneNode(true)));
    placePublicationLink();
    if (topic.id === 'learning') setupLearningTabs(content, initialPanel);
    setupMeshDemo(content.querySelector('.mesh-demo'));
    content.querySelectorAll('[data-comparison]').forEach(setupComparison);
    content.querySelector('h2').id = 'detail-title';
    dialog.setAttribute('aria-labelledby', 'detail-title');
    dialog.dataset.topic = topic.id;
    dialog.toggleAttribute('data-wide', topic.hasAttribute('data-wide'));
    dialog.showModal();
    dialog.scrollTop = 0;
    if (topic.id === 'optimization') setupFlowMovie(content.querySelector('.tpd-movie'));
  }

  document.querySelectorAll('.topic-link').forEach(link => {
    link.setAttribute('aria-haspopup', 'dialog');
    link.addEventListener('click', event => {
      event.preventDefault();
      showTopic(notes.querySelector(link.hash));
    });
  });

  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  const requested = location.hash.slice(1);
  const initialTopic = document.getElementById(requested)?.closest('.topic-notes article');
  if (initialTopic) showTopic(initialTopic, requested);
  related.addEventListener('click', () => {
    filter.value = dialog.dataset.topic;
    updatePapers(false);
    dialog.close();
  });
}

const copy = document.getElementById('copy-email');
if (navigator.clipboard?.writeText) {
  const status = document.getElementById('copy-status');
  const email = contact.querySelector('a[href^="mailto:"]');
  let clearMessage;
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(email.textContent.trim());
      status.textContent = 'Email copied';
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(email);
      status.textContent = 'Email selected. Use Copy to save it.';
    }
    clearTimeout(clearMessage);
    clearMessage = setTimeout(() => { status.textContent = ''; }, 3000);
  });
}
