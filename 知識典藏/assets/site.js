/* Builds the shell around a page's charts: top bar, directory, and a sheet for the note of an item.
   What a part or a chart says stays in the page, around its drawing, so the page reads in one order.
   A classic script rather than a module, because browsers refuse modules opened from disk. */
const Site = (function () {
  'use strict';

  const OVERVIEW = 'overview';
  const OPEN_KEY = 'course-notes-directory-open';
  const WIDTH_KEY = 'course-notes-directory-width';
  const DIRECTORY_MIN = 200; // these two match the grid in style.css
  const PAGE_MIN = 480;
  const WIDTH_STEP = 24;
  const GAP = 16; // between the top of the page area, the block in view and the sheet
  const SHEET_MIN = 240;
  const SHEET_SHARE = 0.5; // of the page area: the height of the sheet, if more than SHEET_MIN
  const LEGEND = [
    { selector: '.skill-mark', name: 'skill', label: '收進 skill' },
    { selector: '.node--take', name: 'take', label: '收' },
    { selector: '.node--leave', name: 'leave', label: '不收' },
    { selector: '.node--human', name: 'human', label: '人' },
    { selector: '.node--ai', name: 'ai', label: 'AI' },
    { selector: '.node--trouble', name: 'trouble', label: '難處' },
    { selector: '.node--diverge', name: 'diverge', label: '發散' },
    { selector: '.node--converge', name: 'converge', label: '收斂' },
    { selector: '.phase:not(.phase--human, .phase--ai)', name: 'phase', label: '區塊' },
    { selector: '.node--later', name: 'later', label: '只提到，還沒有筆記' },
    { selector: '.letter', name: 'letter', label: '同一個字母：環節與它的展開圖（可點）' },
  ];

  function el(doc, tag, attrs, ...children) {
    const node = doc.createElement(tag);
    Object.entries(attrs).forEach(([name, value]) => node.setAttribute(name, value));
    node.append(...children);
    return node;
  }

  function findPage(pages, id) {
    const page = pages.find(p => p.id === id);
    if (!page) throw new Error(`Unknown page "${id}": add it to assets/course.js`);
    return page;
  }

  function nameOf(doc, page) {
    const title = doc.createTextNode(page.title);
    return page.label ? [el(doc, 'span', { class: 'no' }, page.label), title] : [title];
  }

  function lessonsOf(chart) {
    return (chart.dataset.lesson ?? '').split(' ').filter(Boolean);
  }

  // For a chart that does not belong to the lesson of its page.
  function lessonTag(doc, lessons, chart) {
    const ids = lessonsOf(chart);
    if (!ids.length) return null;
    const unknown = ids.find(id => !(id in lessons));
    if (unknown) throw new Error(`Unknown lesson "${unknown}": add it to assets/course.js`);
    const titles = ids.map(id => `第 ${id} 堂 ${lessons[id]}`).join('\n');
    return el(doc, 'span', { class: 'lesson', title: titles }, `第 ${ids.join('、')} 堂`);
  }

  // For a chart that opens up one box of another chart: both carry the letter.
  function letterTag(doc, chart) {
    return chart.dataset.letter ? el(doc, 'span', { class: 'letter' }, chart.dataset.letter) : null;
  }

  function partsIn(root) {
    return [...root.querySelectorAll('.part')];
  }

  function chartsIn(root) {
    return [...root.querySelectorAll('.chart')];
  }

  function isPart(section) {
    return section.classList.contains('part');
  }

  // The top level of a page: its parts, and the charts that stand outside any part.
  function sectionsIn(root) {
    return [...root.querySelectorAll('.part, .chart')].filter(s => !s.parentNode.closest('.part'));
  }

  // One note may sit in several charts, so ids are listed once.
  // The listing drawn below a drawing comes first: its rows are the reading order.
  function itemsOf(chart) {
    const nodes = [...chart.querySelectorAll('.listing [data-note]'), ...chart.querySelectorAll('svg [data-note]')];
    return [...new Set(nodes.map(n => n.dataset.note))];
  }

  function noteOrder(root) {
    const sections = [...root.querySelectorAll('.part, .chart')];
    return [...new Set([OVERVIEW, ...sections.flatMap(s => isPart(s) ? [s.id] : [s.id, ...itemsOf(s)])])];
  }

  function isFolded(chart) {
    return chart.querySelector('.fold')?.hidden ?? false;
  }

  function setExample(chart, open) {
    const fold = chart.querySelector('.fold');
    if (!fold) return;
    fold.hidden = !open;
    headingOf(chart).querySelector('button').setAttribute('aria-expanded', String(open));
  }

  function neighbours(order, id) {
    const i = order.indexOf(id);
    return { prev: order[i - 1] ?? null, next: order[i + 1] ?? null };
  }

  function chartOf(root, id) {
    return chartsIn(root).find(c => c.id === id || itemsOf(c).includes(id)) ?? null;
  }

  // A chart inside a part has an h3, one outside has an h2.
  function headingOf(section) {
    return section.querySelector('h2, h3');
  }

  function titleOf(section) {
    const heading = headingOf(section);
    return (heading.querySelector('.title') ?? heading).textContent.trim(); // without the tags beside it
  }

  function noteTemplate(root, id) {
    return root.querySelector(`template[data-for="${id}"]`);
  }

  function noteTitle(root, id) {
    return noteTemplate(root, id)?.content.querySelector('h2')?.textContent ?? '';
  }

  function crumbOf(root, id, chart = chartOf(root, id)) {
    const items = itemsOf(chart);
    return `${titleOf(chart)}　${items.indexOf(id) + 1}／${items.length}`;
  }

  function resolveNote(order, hash) {
    let id = '';
    try { id = decodeURIComponent(hash.slice(1)); } catch { /* a malformed address is no note */ }
    return order.includes(id) ? id : OVERVIEW;
  }

  function legendOf(chart) {
    return LEGEND.filter(l => chart.querySelector(`svg ${l.selector}`));
  }

  // What a skill takes from the notes (assets/skills.js): picked items are marked and counted.
  // A pick is a chart id, for the whole chart; a group id, for the group and all it holds; or
  // an item id. A note is picked or not everywhere it is drawn, so an item is marked in every
  // chart that shows it. Marks come last, once every chart and group taken whole is known:
  // each of those is marked once as a whole, and what it holds gets no mark of its own.
  function markSkill(doc, root, entry) {
    if (!entry) return;
    root.dataset.skill = entry.skill;
    entry.picks.forEach(id => {
      const chart = chartsIn(root).find(c => c.id === id);
      const groups = chart ? [] : [...root.querySelectorAll(`svg .phase[data-note="${id}"]`)];
      const ids = chart ? itemsOf(chart) : [id, ...groups.flatMap(g => membersOf(g).map(m => m.dataset.note))];
      const items = ids.flatMap(i => [...root.querySelectorAll(`svg [data-note="${i}"]`)]);
      if (!items.length) throw new Error(`Unknown skill pick "${id}": fix assets/skills.js`);
      if (chart) chart.dataset.skill = entry.skill;
      items.forEach(item => { item.dataset.skill = entry.skill; });
    });
    const held = new Set([...root.querySelectorAll('svg .phase[data-skill]')].flatMap(membersOf));
    root.querySelectorAll('svg [data-skill]').forEach(item => {
      if (item.closest('.chart')?.dataset.skill || held.has(item)) return;
      item.classList.add('skill-mark');
      circle(item);
    });
  }

  // A box gets a copy of its shape behind it, drawn as a thick ring; frames and arrows
  // marked .skill-mark are restyled by style.css instead.
  function circle(item) {
    const shape = item.querySelector(':scope > rect, :scope > polygon');
    if (!item.classList.contains('node') || !shape || item.querySelector(':scope > .skill-ring')) return;
    const ring = shape.cloneNode(false);
    ring.setAttribute('class', 'skill-ring');
    ring.setAttribute('aria-hidden', 'true');
    shape.before(ring);
  }

  // An item's frame, box or arrow as [left, top, right, bottom], read from its attributes so
  // that it works before the page is laid out.
  function boxOf(item) {
    const shape = item.querySelector(':scope > rect, :scope > polygon');
    if (!shape) return null;
    if (shape.localName === 'polygon') {
      const points = shape.getAttribute('points').trim().split(/[\s,]+/).map(Number);
      const xs = points.filter((_, i) => i % 2 === 0);
      const ys = points.filter((_, i) => i % 2 === 1);
      return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    }
    const [x, y, width, height] = ['x', 'y', 'width', 'height'].map(a => Number(shape.getAttribute(a) ?? 0));
    return [x, y, x + width, y + height];
  }

  // What a group holds: the items drawn wholly inside its frame. The markup puts a frame
  // beside its members rather than around them, so this goes by where they are drawn.
  function membersOf(group) {
    const frame = group.classList.contains('phase') && boxOf(group);
    if (!frame) return [];
    const [left, top, right, bottom] = frame;
    return [...group.closest('svg').querySelectorAll('[data-note]')].filter(item => {
      const box = item !== group && boxOf(item);
      return box && box[0] >= left && box[1] >= top && box[2] <= right && box[3] <= bottom;
    });
  }

  // What the sheet keeps in view above it when an item is shown: the block the item belongs to,
  // or the item itself when that block is too tall to fit. An item belongs to the innermost
  // group around it, or to the whole drawing.
  function anchorOf(target) {
    if (target.classList.contains('phase')) return { block: target, item: target };
    const area = group => { const [left, top, right, bottom] = boxOf(group); return (right - left) * (bottom - top); };
    const groups = [...target.closest('svg').querySelectorAll('.phase')].filter(g => membersOf(g).includes(target));
    const inner = groups.sort((a, b) => area(a) - area(b))[0];
    return { block: inner ?? target.closest('.canvas'), item: target };
  }

  // Where an item is shown when it is reached by its id rather than clicked: its row in the
  // listing, or else where the chart draws it.
  function placeOf(root, id, chart = chartOf(root, id)) {
    return chart?.querySelector(`.listing [data-note="${id}"]`) ?? chart?.querySelector(`svg [data-note="${id}"]`) ?? null;
  }

  // Where to scroll the page area and how tall to make the sheet: the sheet takes half the
  // page area, and the block sits in the middle of the room left above it, where the eye
  // still finds it. A block that does not fit there with a gap above and below gives its
  // place to the item; an item too tall for the room starts a gap below the top. An open
  // sheet (current) stays as it is while the block is in view above it, so clicking around
  // in one block moves nothing. Tops count from the start of the page area's content.
  function sheetPlan({ view, block, item, current = null }) {
    const height = Math.max(view.height * SHEET_SHARE, SHEET_MIN);
    const room = view.height - height;
    const anchor = block.height <= room - 2 * GAP ? block : item;
    const bottom = anchor.top + anchor.height;
    if (current && anchor.top >= current.scrollTop && bottom <= current.scrollTop + view.height - current.height) return current;
    return { scrollTop: Math.max(0, anchor.top - Math.max(GAP, (room - anchor.height) / 2)), height };
  }

  // Where to scroll a drawing that is wider than its place, so that the item is in view a gap
  // inside its edges; an item wider than the place shows its start. Lefts count from the
  // start of the drawing.
  function acrossPlan({ width, scrollLeft, item }) {
    const right = item.left + item.width + GAP;
    if (item.left - GAP < scrollLeft) return Math.max(0, item.left - GAP);
    if (right > scrollLeft + width) return Math.min(item.left - GAP, right - width);
    return scrollLeft;
  }

  // The picked items of a chart, a part or the whole page, once each.
  function pickedOf(section) {
    return itemsOf(section).filter(id => section.querySelector(`svg [data-note="${id}"][data-skill]`));
  }

  function skillTag(doc, chart) {
    const picked = pickedOf(chart).length;
    if (!picked) return null;
    const all = itemsOf(chart).length;
    const skill = chart.querySelector('svg [data-skill]').dataset.skill;
    return el(doc, 'span', { class: 'skill-tag', title: `${all} 項裡有 ${picked} 項收進 /${skill}` }, `skill ${picked}/${all}`);
  }

  // The line under the title of an item's note, whether the skill takes it; on the overview,
  // how much of the page it takes.
  function skillLine(doc, root, id) {
    const skill = root.dataset.skill;
    if (!skill) return null;
    const line = text => el(doc, 'p', { class: 'skill-note' }, text, el(doc, 'code', {}, `/${skill}`), '。');
    if (id === OVERVIEW) {
      const n = pickedOf(root).length;
      return n ? line(`這一頁有 ${n} 項收進 `) : null;
    }
    return root.querySelector(`svg [data-note="${id}"][data-skill]`) ? line('收進 ') : null;
  }

  // A heading stays a heading: what its section says is in the page. Only an example's heading
  // does something, folding the example open and shut.
  function enhanceChart(doc, root, chart, lessons) {
    const example = 'example' in chart.dataset;
    headingOf(chart).replaceChildren(example
      ? el(doc, 'button', { type: 'button', class: 'title' }, titleOf(chart))
      : el(doc, 'span', { class: 'title' }, titleOf(chart)));
    const tag = lessonTag(doc, lessons, chart);
    if (tag) headingOf(chart).append(tag);
    const letter = letterTag(doc, chart);
    if (letter) headingOf(chart).prepend(letter);
    const skill = skillTag(doc, chart);
    if (skill) headingOf(chart).append(skill);
    chart.querySelectorAll('svg [data-note]').forEach(item => {
      item.setAttribute('role', 'button');
      item.setAttribute('tabindex', '0');
      item.setAttribute('aria-label', noteTitle(root, item.dataset.note));
    });
    const legend = legendOf(chart).map(l => el(doc, 'span', {}, el(doc, 'i', { class: l.name }), l.label));
    const canvas = chart.querySelector('.canvas');
    if (legend.length) canvas.after(el(doc, 'p', { class: 'legend' }, ...legend));
    if (!example) return;
    const fold = el(doc, 'div', { class: 'fold' });
    canvas.before(fold);
    fold.append(...chart.querySelectorAll('.canvas, .legend, .detail'));
    setExample(chart, false);
  }

  function findShelf(shelves, id) {
    const shelf = shelves.find(s => s.id === id);
    if (!shelf) throw new Error(`Unknown shelf "${id}": add it to assets/course.js`);
    return shelf;
  }

  // A shelf is a set of pages with a directory of its own, such as the notes or the choices
  // made about them. The top bar links each shelf to its first page, so a shelf stays out of
  // the directory of another.
  function buildShelves(doc, page, shelves) {
    if (page.shelf) findShelf(shelves, page.shelf);
    return el(doc, 'nav', { class: 'shelves', 'aria-label': '分類' }, ...shelves.map(shelf => {
      const link = el(doc, 'a', { href: shelf.page }, shelf.title);
      if (shelf.id === page.shelf) link.setAttribute('aria-current', 'true');
      return link;
    }));
  }

  function buildTopbar(doc, page, shelves = []) {
    return el(doc, 'header', { class: 'topbar' },
      el(doc, 'h1', {}, ...nameOf(doc, page)),
      ...(shelves.length ? [buildShelves(doc, page, shelves)] : []),
      el(doc, 'button', { type: 'button', class: 'toggle', 'aria-controls': 'directory' }));
  }

  // A part folds its charts under its name, so a long page lists only its parts until one is
  // opened. The name goes to the part and the button beside it folds; a <details> would fold
  // on a click on the name as well.
  function outlineLinks(doc, root) {
    const entry = section => {
      const link = el(doc, 'a', { href: `#${section.id}` }, titleOf(section));
      if (isPart(section)) {
        const fold = el(doc, 'button', { type: 'button', 'aria-expanded': 'false', 'aria-label': `${titleOf(section)}的圖` });
        return el(doc, 'li', { class: 'to-part' },
          el(doc, 'div', { class: 'part-name' }, link, fold), el(doc, 'ol', { hidden: '' }, ...chartsIn(section).map(entry)));
      }
      link.append(...[skillTag(doc, section)].filter(Boolean));
      return el(doc, 'li', { class: 'example' in section.dataset ? 'to-example' : 'to-chart' }, link);
    };
    return el(doc, 'ol', { class: 'outline' }, ...sectionsIn(root).map(entry));
  }

  function setOutlinePart(item, open) {
    item.querySelector(':scope > ol').hidden = !open;
    item.querySelector(':scope > .part-name > button').setAttribute('aria-expanded', String(open));
  }

  // The pages outside any chapter, such as the overview, then the chapters with their pages;
  // only those on the shelf of the current page. A chapter starts folded unless it holds the
  // current page, or the current page is in none.
  function buildDirectory(doc, course, currentId, root) {
    const current = findPage(course.pages, currentId);
    const pages = course.pages.filter(p => p.shelf === current.shelf);
    const chapters = (course.chapters ?? []).filter(c => pages.some(p => p.chapter === c.id));
    const entry = page => {
      const link = el(doc, 'a', { href: page.page }, ...nameOf(doc, page));
      const item = el(doc, 'li', {}, link);
      if (page.id === currentId) {
        link.setAttribute('aria-current', 'page');
        item.append(outlineLinks(doc, root));
      }
      return item;
    };
    const chapter = c => {
      const details = el(doc, 'details', {},
        el(doc, 'summary', {}, el(doc, 'span', {}, ...nameOf(doc, c))),
        el(doc, 'ol', {}, ...pages.filter(p => p.chapter === c.id).map(entry)));
      details.open = !current.chapter || current.chapter === c.id;
      return el(doc, 'li', { class: 'chapter' }, details);
    };
    const list = el(doc, 'ol', {}, ...pages.filter(p => !p.chapter).map(entry), ...chapters.map(chapter));
    return el(doc, 'nav', { class: 'directory', id: 'directory', 'aria-label': '目錄' }, list);
  }

  // The note of the page, first in the page itself: what the page covers. Its outline is in the directory.
  function buildOverview(doc, root) {
    const note = noteTemplate(root, OVERVIEW);
    const section = el(doc, 'section', { class: 'overview note' }, ...(note ? [note.content.cloneNode(true)] : []));
    const line = skillLine(doc, root, OVERVIEW);
    if (line) section.querySelector('h2')?.after(line);
    return section;
  }

  // The note of what was clicked, slid up over the bottom of the page. The page stays usable
  // beside it, so another click swaps the note instead of having to close the sheet first.
  function buildSheet(doc) {
    return el(doc, 'aside', { class: 'sheet', 'aria-label': '摘要', hidden: '' },
      el(doc, 'div', { class: 'sheet-top' },
        el(doc, 'span', { class: 'crumb' }),
        el(doc, 'button', { type: 'button', class: 'close', 'aria-label': '收起摘要' }, '收起')),
      el(doc, 'div', { class: 'sheet-body note', 'aria-live': 'polite' }),
      el(doc, 'nav', { class: 'sheet-nav', 'aria-label': '摘要切換' }));
  }

  function setDirectory(doc, open) {
    doc.querySelector('.directory').hidden = !open;
    doc.querySelector('.splitter').hidden = !open;
    doc.querySelector('.areas').classList.toggle('directory-closed', !open);
    const button = doc.querySelector('.toggle');
    button.setAttribute('aria-expanded', String(open));
    button.textContent = open ? '收合目錄' : '展開目錄';
  }

  function initialOpen(env) {
    const remembered = env.load(OPEN_KEY);
    return remembered === null ? env.wide() : remembered === 'true';
  }

  function clampWidth(width, room) {
    return Math.round(Math.max(DIRECTORY_MIN, Math.min(width, room)));
  }

  function roomFor(areas) {
    return areas.clientWidth - PAGE_MIN;
  }

  function buildSplitter(doc) {
    return el(doc, 'div', {
      class: 'splitter', role: 'separator', tabindex: '0', title: '拖曳調整寬度，雙擊還原',
      'aria-label': '調整目錄寬度', 'aria-orientation': 'vertical', 'aria-valuemin': DIRECTORY_MIN,
    });
  }

  function setDirectoryWidth(areas, width) {
    if (width) areas.style.setProperty('--directory-width', `${width}px`);
    else areas.style.removeProperty('--directory-width');
    areas.querySelector('.splitter').setAttribute('aria-valuenow', areas.querySelector('.directory').offsetWidth);
  }

  // onChange: the page area is now wider or narrower.
  function attachSplitter(doc, areas, env, onChange) {
    const splitter = areas.querySelector('.splitter');
    const directory = areas.querySelector('.directory');

    function resize(width) {
      const clamped = clampWidth(width, roomFor(areas));
      setDirectoryWidth(areas, clamped);
      env.save(WIDTH_KEY, String(clamped));
      onChange();
    }

    splitter.addEventListener('pointerdown', event => {
      if (event.button !== 0) return;
      event.preventDefault(); // or the drag would select text
      const grip = directory.getBoundingClientRect().right - event.clientX;
      const move = e => resize(e.clientX + grip - directory.getBoundingClientRect().left);
      const stop = () => {
        areas.classList.remove('is-resizing');
        doc.removeEventListener('pointermove', move);
        doc.removeEventListener('pointerup', stop);
        doc.removeEventListener('pointercancel', stop);
      };
      areas.classList.add('is-resizing');
      doc.addEventListener('pointermove', move);
      doc.addEventListener('pointerup', stop);
      doc.addEventListener('pointercancel', stop);
    });
    splitter.addEventListener('keydown', event => {
      const step = { ArrowLeft: -WIDTH_STEP, ArrowRight: WIDTH_STEP }[event.key];
      if (!step) return;
      event.preventDefault();
      resize(directory.offsetWidth + step);
    });
    splitter.addEventListener('dblclick', () => {
      setDirectoryWidth(areas, null);
      env.save(WIDTH_KEY, '');
      onChange();
    });
  }

  function browserEnv(win) {
    return {
      hash: () => win.location.hash,
      record: id => win.history.replaceState(null, '', id === OVERVIEW ? win.location.pathname : `#${id}`),
      // Storage can be blocked; the page then just forgets the choice.
      load: key => { try { return win.localStorage.getItem(key); } catch { return null; } },
      save: (key, value) => { try { win.localStorage.setItem(key, value); } catch { /* see above */ } },
      wide: () => win.matchMedia('(min-width: 1200px)').matches,
      narrow: () => win.matchMedia('(max-width: 900px)').matches,
      onHashChange: handler => win.addEventListener('hashchange', handler),
      onResize: handler => win.addEventListener('resize', handler),
    };
  }

  function start(doc, course, env) {
    const main = doc.querySelector('main');
    const page = findPage(course.pages, doc.body.dataset.page);
    markSkill(doc, main, course.skills?.[page.id]); // before the outline and legends count the picks
    const order = noteOrder(main);
    const charts = chartsIn(main);
    const sheet = buildSheet(doc);
    const directory = buildDirectory(doc, course, page.id, main);

    doc.title = nameOf(doc, page).map(n => n.textContent).join(' ');
    main.prepend(buildOverview(doc, main));
    charts.forEach(chart => enhanceChart(doc, main, chart, course.lessons));
    const areas = el(doc, 'div', { class: 'areas' });
    const stage = el(doc, 'div', { class: 'stage' });
    main.replaceWith(areas);
    stage.append(main, sheet);
    areas.append(directory, buildSplitter(doc), stage);
    areas.before(buildTopbar(doc, page, course.shelves));
    setDirectory(doc, initialOpen(env));
    // Left unclamped: the grid limits it, so a wide choice survives a narrow window.
    const remembered = Number(env.load(WIDTH_KEY));
    setDirectoryWidth(areas, remembered > 0 ? remembered : null);

    let opener = null; // where focus goes back to when the sheet closes
    let placed = null; // what the sheet was placed for, to place it again when the page area changes
    let walked = null; // the chart that previous and next step through: the one the note was reached in

    // Brings the block of target into view above the sheet; afresh, also when it is in view
    // already. Scrolling is smooth where style.css says so, except at once on opening the page.
    function place(target, { afresh, behavior = 'auto' }) {
      placed = target;
      // What the page area takes on its right (its scrollbar), so the sheet centres under the charts.
      stage.style.setProperty('--scrollbar', `${main.offsetWidth - main.clientWidth - main.clientLeft}px`);
      const { block, item } = anchorOf(target);
      const origin = main.getBoundingClientRect().top - main.scrollTop;
      const box = node => { const r = node.getBoundingClientRect(); return { top: r.top - origin, height: r.height }; };
      const current = afresh ? null : { scrollTop: main.scrollTop, height: parseFloat(stage.style.getPropertyValue('--sheet-height')) };
      const plan = sheetPlan({ view: { height: main.clientHeight }, block: box(block), item: box(item), current });
      stage.style.setProperty('--sheet-height', `${plan.height}px`);
      main.scrollTo({ top: plan.scrollTop, behavior });
      const canvas = target.closest('.canvas');
      if (!canvas) return;
      const r = target.getBoundingClientRect();
      const start = canvas.getBoundingClientRect().left - canvas.scrollLeft;
      const left = acrossPlan({ width: canvas.clientWidth, scrollLeft: canvas.scrollLeft, item: { left: r.left - start, width: r.width } });
      // At once: a browser may run only one smooth scroll at a time, and this one would cut the page's short.
      if (left !== canvas.scrollLeft) canvas.scrollTo({ left, behavior: 'instant' });
    }

    function placeAgain() {
      if (!sheet.hidden && placed?.isConnected) place(placed, { afresh: true });
    }

    function fill(id, chart) {
      sheet.querySelector('.crumb').textContent = crumbOf(main, id, chart);
      const body = sheet.querySelector('.sheet-body');
      const template = noteTemplate(main, id);
      body.replaceChildren(template ? template.content.cloneNode(true) : el(doc, 'p', {}, '這一項還沒有摘要。'));
      const line = skillLine(doc, main, id);
      const title = body.querySelector('h2');
      if (line && title) title.after(line);
      else if (line) body.prepend(line);
      body.scrollTop = 0;
      body.classList.remove('enter');
      void body.offsetWidth; // restarts the entrance animation
      body.classList.add('enter');

      // Only through the chart, so the sheet never skips over the page between two charts.
      walked = chart;
      const { prev, next } = neighbours(itemsOf(chart), id);
      sheet.querySelector('.sheet-nav').replaceChildren(
        ...[['prev', '上一項', prev], ['next', '下一項', next]].filter(([, , to]) => to).map(([cls, label, to]) =>
          el(doc, 'button', { type: 'button', class: cls, 'data-go': to }, el(doc, 'small', {}, label), noteTitle(main, to))));
    }

    // Only an item has its note in the sheet. The overview, a part and a chart are the page
    // itself, so showing one closes the sheet; a part or a chart also scrolls to its place.
    // target is what was clicked; an item reached by its id is placed where placeOf finds it.
    function show(id, { chart = chartOf(main, id), scroll = false, target = null, behavior } = {}) {
      if (chart) setExample(chart, true);
      main.querySelectorAll('[data-note]').forEach(item => {
        item.classList.toggle('is-selected', item.dataset.note === id);
        item.setAttribute('aria-pressed', String(item.dataset.note === id));
      });
      directory.querySelectorAll('.outline a').forEach(link => {
        if (link.getAttribute('href') === `#${chart?.id ?? id}`) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      });
      // The part of what is shown opens in the directory; parts the reader opened stay open.
      const part = (chart ?? partsIn(main).find(p => p.id === id))?.closest('.part');
      if (part) setOutlinePart(directory.querySelector(`.outline a[href="#${part.id}"]`).closest('.to-part'), true);

      const section = [...partsIn(main), ...chartsIn(main)].find(s => s.id === id);
      const shut = id === OVERVIEW || Boolean(section);
      const wasOpen = !sheet.hidden;
      if (!shut && !sheet.contains(doc.activeElement)) opener = doc.activeElement;
      stage.classList.toggle('sheet-open', !shut);
      if (shut) {
        sheet.hidden = true;
        const origin = main.getBoundingClientRect().top - main.scrollTop;
        if (section) main.scrollTo({ top: section.getBoundingClientRect().top - origin - GAP, behavior });
        else if (scroll) main.scrollTop = 0;
        return;
      }
      fill(id, chart);
      const at = target ?? placeOf(main, id, chart);
      if (at) place(at, { afresh: !wasOpen, behavior });
      sheet.hidden = false; // only once placed, so that it opens at its height instead of growing into it
    }

    function go(id, options) {
      env.record(id);
      show(id, options);
    }

    // An item listed below its drawing opens from its row; in the drawing it leads there.
    function use(item) {
      const chart = item.closest('.chart');
      const entry = !item.closest('.listing') && chart?.querySelector(`.listing [data-note="${item.dataset.note}"]`);
      if (entry) reach(entry);
      else go(item.dataset.note, { chart, target: item });
    }

    function reach(entry) {
      if (!sheet.hidden) go(OVERVIEW);
      const origin = main.getBoundingClientRect().top - main.scrollTop;
      main.scrollTo({ top: anchorOf(entry).block.getBoundingClientRect().top - origin - GAP });
      entry.focus({ preventScroll: true });
      entry.classList.remove('is-reached');
      void entry.offsetWidth; // restarts the mark, so a second click shows it again
      entry.classList.add('is-reached');
    }

    // A click on nothing to use in the page: no item, control or link, and not the end of
    // selecting text. It puts the sheet away, as clicking beside a menu closes it.
    function isBlank(target) {
      return Boolean(target.closest('main')) && !target.closest('a, button, summary, input, select, textarea, label, [tabindex]')
        && (doc.getSelection()?.isCollapsed ?? true);
    }

    function close() {
      const back = opener;
      go(OVERVIEW);
      if (back?.isConnected && !back.closest('[hidden]')) back.focus({ preventScroll: true });
    }

    doc.addEventListener('click', event => {
      const item = event.target.closest('main [data-note]');
      const jump = event.target.closest('[data-go]');
      const fold = event.target.closest('.chart[data-example] > :is(h2, h3) > button');
      const part = event.target.closest('.outline .part-name > button')?.closest('.to-part');
      if (item) use(item);
      else if (part) setOutlinePart(part, part.querySelector(':scope > ol').hidden);
      else if (fold) {
        const chart = fold.closest('.chart');
        const open = isFolded(chart);
        setExample(chart, open);
        if (!open && !sheet.hidden && chart.contains(placed)) close(); // its item is gone from view
      } else if (jump) go(jump.dataset.go, { chart: walked }); // previous or next
      else if (event.target.closest('.sheet .close')) close();
      else if (!sheet.hidden && isBlank(event.target)) close();
      else if (event.target.closest('.toggle')) {
        const open = directory.hidden;
        setDirectory(doc, open);
        env.save(OPEN_KEY, String(open));
        placeAgain(); // the charts are now wider or narrower
      } else {
        const link = event.target.closest('a');
        // The browser reports no hash change for a link to the address it is already at.
        if (link && link.getAttribute('href') === env.hash()) show(resolveNote(order, env.hash()), { scroll: true });
        if (env.narrow() && link?.closest('.directory')) setDirectory(doc, false);
      }
    });
    doc.addEventListener('keydown', event => {
      if (event.key === 'Escape' && !sheet.hidden) return close();
      const item = event.target.closest('svg [data-note]');
      if (!item || (event.key !== 'Enter' && event.key !== ' ')) return;
      event.preventDefault();
      use(item);
    });
    env.onHashChange(() => show(resolveNote(order, env.hash()), { scroll: true }));
    env.onResize(placeAgain);
    attachSplitter(doc, areas, env, placeAgain);

    const first = resolveNote(order, env.hash());
    show(first, { behavior: 'instant' });
  }

  return {
    el, findPage, nameOf, lessonsOf, lessonTag, letterTag, partsIn, chartsIn, isPart, sectionsIn, itemsOf, noteOrder, isFolded, setExample,
    neighbours, chartOf, headingOf, titleOf, noteTemplate, noteTitle, crumbOf,
    resolveNote, legendOf, markSkill, membersOf, anchorOf, placeOf, sheetPlan, acrossPlan, pickedOf, skillTag, skillLine, enhanceChart, findShelf, buildShelves, buildTopbar, outlineLinks, setOutlinePart, buildDirectory, buildOverview, buildSheet,
    setDirectory, initialOpen, clampWidth, roomFor, buildSplitter, setDirectoryWidth, attachSplitter, browserEnv, start,
  };
})();

// assets/skills.js is optional: a page that does not load it shows no picks.
if (document.body.dataset.page) {
  Site.start(document, typeof SKILLS === 'undefined' ? COURSE : { ...COURSE, skills: SKILLS }, Site.browserEnv(window));
}
