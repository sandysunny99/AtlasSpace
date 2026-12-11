// AtlasSpace explorer. All file data is untrusted: it only ever reaches the page through textContent / attributes.
const $ = (s, r = document) => r.querySelector(s);
const NS = 'http://www.w3.org/2000/svg';
const ICONS = {
  folder: 'M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h8.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z',
  file: 'M6 3h8l4 4v14H6z|M14 3v4h4', doc: 'M6 3h8l4 4v14H6z|M14 3v4h4|M9 12h6|M9 16h6',
  image: 'M4 5h16v14H4z|M4 16l5-5 4 4 3-3 4 4|M15 9h.01', video: 'M4 6h12v12H4z|M16 10l4-2v8l-4-2',
  audio: 'M9 18V6l10-2v12|M9 18a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z|M19 16a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z',
  archive: 'M4 4h16v4H4z|M5 8v12h14V8|M10 12h4', code: 'M8 8l-4 4 4 4|M16 8l4 4-4 4|M13.5 6l-3 12',
  link: 'M10 14a4 4 0 0 0 5.6 0l3-3a4 4 0 0 0-5.6-5.6l-1 1|M14 10a4 4 0 0 0-5.6 0l-3 3a4 4 0 0 0 5.6 5.6l1-1',
  plus: 'M12 5v14|M5 12h14', x: 'M6 6l12 12|M18 6L6 18', left: 'M15 6l-6 6 6 6', right: 'M9 6l6 6-6 6', up: 'M12 19V5|M6 11l6-6 6 6',
  star: 'M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z', search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14z|M20 20l-4-4',
  list: 'M8 6h12|M8 12h12|M8 18h12|M4 6h.01|M4 12h.01|M4 18h.01', grid: 'M4 4h7v7H4z|M13 4h7v7h-7z|M4 13h7v7H4z|M13 13h7v7h-7z',
  command: 'M9 6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3z', activity: 'M3 12h4l3-8 4 16 3-8h4',
  layers: 'M12 3l9 5-9 5-9-5z|M3 13l9 5 9-5', folderplus: 'M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h8.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z|M12 10v6|M9 13h6',
  drive: 'M3 13h18v6H3z|M5 13l2-8h10l2 8|M17 16h.01', copy: 'M8 8h12v12H8z|M4 16V4h12',
  cut: 'M6 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6z|M6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6z|M8.1 7.9L20 18|M8.1 16.1L20 6',
  trash: 'M4 7h16|M10 11v6|M14 11v6|M6 7l1 13h10l1-13|M9 7V4h6v3', edit: 'M4 20h4L19 9l-4-4L4 16z|M13.5 6.5l4 4',
  undo: 'M9 14L4 9l5-5|M4 9h10a6 6 0 0 1 0 12h-3', info: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z|M12 11v5|M12 8h.01',
  lock: 'M6 11h12v9H6z|M8 11V8a4 4 0 0 1 8 0v3', cloud: 'M7 18a4 4 0 0 1-.6-8A6 6 0 0 1 18 9.5 4.5 4.5 0 0 1 17.5 18z',
  alert: 'M12 4l9 16H3z|M12 10v4|M12 17h.01', menu: 'M4 6h16|M4 12h16|M4 18h16', refresh: 'M20 11a8 8 0 1 0-2.3 5.7|M20 4v7h-7',
  bars: 'M5 20V10|M12 20V4|M19 20v-7', paste: 'M8 4h8v3H8z|M16 5h3v16H5V5h3', check: 'M5 12l5 5 9-10', move: 'M5 12h14|M13 6l6 6-6 6',
};
const CAT_ICON = { Folder: 'folder', Documents: 'doc', Images: 'image', Video: 'video', Audio: 'audio', Archives: 'archive', Installers: 'archive', Code: 'code' };

function icon(name, cls = '') {
  const s = document.createElementNS(NS, 'svg');
  s.setAttribute('class', 'i ' + cls); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true');
  for (const d of (ICONS[name] || ICONS.file).split('|')) { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); s.append(p); }
  return s;
}
function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'class') e.className = v;
    else if (k === 'style') e.style.cssText = v;  // CSSOM, allowed by the strict CSP (style attributes are not)
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) e.append(k instanceof Node ? k : String(k));
  return e;
}
const entryIcon = (e, cls = '') => icon(e.type === 'link' ? 'link' : e.type === 'dir' ? 'folder' : CAT_ICON[e.category] || 'file', 'ico ' + (e.type === 'link' ? 'link' : e.type === 'dir' ? 'dir' : '') + ' ' + cls);
const fmtSize = n => n < 1024 ? n + ' B' : n < 1048576 ? (n / 1024).toFixed(1) + ' KB' : n < 1073741824 ? (n / 1048576).toFixed(1) + ' MB' : (n / 1073741824).toFixed(2) + ' GB';
const fmtDate = t => { const d = new Date(t * 1000), p = x => String(x).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`; };
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
const parentOf = p => p.includes('/') ? p.slice(0, p.lastIndexOf('/')) : '';
const baseName = p => p.slice(p.lastIndexOf('/') + 1);
const store = { get: (k, d) => { try { return JSON.parse(localStorage.getItem('atlasspace.' + k)) ?? d; } catch { return d; } }, set: (k, v) => localStorage.setItem('atlasspace.' + k, JSON.stringify(v)) };

// ---------- API ----------
const S = { csrf: '', roots: [], favs: [], trash: false, tabs: [], active: 0, clip: null, recent: store.get('recent', []), tree: new Map(), open: new Set(store.get('treeOpen', [])), journal: [], jobs: [], seenJobs: new Set() };
class ApiError extends Error { constructor(status, msg) { super(msg); this.status = status; } }
async function api(path, params = {}) {
  const r = await fetch('/api/' + path + '?' + new URLSearchParams(params), { credentials: 'same-origin' });
  const j = await r.json().catch(() => ({ error: 'Unexpected response' }));
  if (!r.ok) throw new ApiError(r.status, j.error || 'Request failed');
  return j;
}
async function post(path, body) {
  const r = await fetch('/api/' + path, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-AtlasSpace-CSRF': S.csrf }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({ error: 'Unexpected response' }));
  if (!r.ok) throw new ApiError(r.status, j.error || 'Request failed');
  return j;
}
const rawUrl = (root, path) => '/api/raw?' + new URLSearchParams({ root, path });

// ---------- tabs ----------
const T = () => S.tabs[S.active];
function newTab(root = S.roots[0]?.id ?? '0', path = '') {
  S.tabs.push({ root, path, back: [], fwd: [], view: store.get('view', 'list'), sort: 'name', dir: 1, kind: '', hidden: false, filter: '', entries: [], sel: new Set(), cursor: 0, anchor: 0, search: null, loading: false, error: null, limit: 2000 });
  S.active = S.tabs.length - 1;
  return load(T());
}
function saveTabs() { store.set('tabs', { active: S.active, tabs: S.tabs.map(t => ({ root: t.root, path: t.path })) }); }
function rootName(id) { return S.roots.find(r => r.id === id)?.name ?? '?'; }

async function go(root, path, { push = true, tab = T() } = {}) {
  if (push && (tab.root !== root || tab.path !== path)) { tab.back.push({ root: tab.root, path: tab.path }); tab.fwd = []; }
  tab.root = root; tab.path = path; tab.sel.clear(); tab.cursor = 0; tab.anchor = 0; tab.search = null; tab.filter = ''; tab.limit = 2000;
  $('#q').value = '';
  S.recent = [{ root, path }, ...S.recent.filter(r => !(r.root === root && r.path === path))].slice(0, 8);
  store.set('recent', S.recent);
  await load(tab);
}
async function load(tab = T(), keepSel = false) {
  tab.loading = true; tab.error = null;
  const slow = setTimeout(() => tab === T() && render(), 150);
  try {
    const res = await api('list', { root: tab.root, path: tab.path });
    tab.entries = res.entries; tab.truncated = res.truncated; tab.unreadable = res.unreadable;
    if (keepSel) { const have = new Set(res.entries.map(e => e.path)); tab.sel = new Set([...tab.sel].filter(p => have.has(p))); }
  } catch (e) { tab.entries = []; tab.error = e; }
  clearTimeout(slow); tab.loading = false;
  expandTo(tab.root, tab.path);
  saveTabs();
  if (tab === T()) render();
}

const COLL = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' }), cmp = COLL.compare;
// Memoised per tab: the same entries, filter and sort give the same array (big folders were re-sorted on every keypress).
function visible(tab = T()) {
  if (tab.search) return tab.search.results;
  const key = [tab.filter, tab.kind, tab.hidden, tab.sort, tab.dir].join('\u0000');
  if (tab._vis?.entries === tab.entries && tab._vis.key === key) return tab._vis.list;
  const f = tab.filter.toLowerCase();
  const list = tab.entries.filter(e => (tab.hidden || !e.hidden) && (!tab.kind || (tab.kind === 'Folder' ? e.type !== 'file' : e.category === tab.kind)) && (!f || e.name.toLowerCase().includes(f)));
  const k = tab.sort, d = tab.dir;
  list.sort((a, b) => ((b.type !== 'file') - (a.type !== 'file')) || d * (k === 'name' ? cmp(a.name, b.name) : k === 'category' ? cmp(a.category, b.category) || cmp(a.name, b.name) : (a[k] - b[k]) || cmp(a.name, b.name)));
  tab._vis = { entries: tab.entries, key, list };
  return list;
}
const selected = (tab = T()) => visible(tab).filter(e => tab.sel.has(e.path));

// ---------- render ----------
function render() { renderTabs(); renderSide(); renderBar(); renderFiles(); renderInspector(); renderStatus(); }

function renderTabs() {
  $('#tabs').replaceChildren(...S.tabs.map((t, i) => {
    const label = t.path ? baseName(t.path) : rootName(t.root);
    const b = h('div', { class: 'tab', role: 'tab', 'aria-selected': String(i === S.active), tabindex: i === S.active ? 0 : -1, title: rootName(t.root) + (t.path ? '/' + t.path : ''),
      onclick: () => { S.active = i; saveTabs(); render(); }, onauxclick: e => e.button === 1 && closeTab(i) },
    icon(t.path ? 'folder' : 'drive'), h('span', { class: 'tl' }, label),
    S.tabs.length > 1 && h('span', { class: 'tx', role: 'button', 'aria-label': 'Close tab', onclick: e => { e.stopPropagation(); closeTab(i); } }, icon('x')));
    return b;
  }));
}
function closeTab(i) {
  if (S.tabs.length < 2) return;
  S.tabs.splice(i, 1);
  S.active = Math.min(S.active - (i < S.active ? 1 : 0), S.tabs.length - 1);
  saveTabs(); render();
}

function navItem(ic, label, on, click, title, drop) {
  const b = h('button', { class: 'navlink' + (on ? ' on' : ''), onclick: click, title }, icon(ic), h('span', {}, label));
  if (drop) dropTarget(b, drop.root, drop.path);
  return h('li', {}, b);
}
function renderSide() {
  const t = T();
  $('#roots').replaceChildren(...S.roots.map(r => navItem('drive', r.name, t.root === r.id && !t.path, () => go(r.id, ''), r.path, { root: r.id, path: '' })));
  $('#favs').replaceChildren(...(S.favs.length ? S.favs.map(f => navItem('star', f.path ? baseName(f.path) : rootName(f.root), t.root === f.root && t.path === f.path, () => go(f.root, f.path), rootName(f.root) + '/' + f.path, f))
    : [h('li', { class: 'empty' }, 'Star a folder to pin it here.')]));
  const rec = S.recent.filter(r => !(r.root === t.root && r.path === t.path)).slice(0, 5);
  $('#recent').replaceChildren(...(rec.length ? rec.map(r => navItem('folder', r.path ? baseName(r.path) : rootName(r.root), false, () => go(r.root, r.path), rootName(r.root) + '/' + r.path))
    : [h('li', { class: 'empty' }, 'Folders you open appear here.')]));
  renderTree();
}

// folder tree: lazy, children cached per root:path
const tkey = (root, path) => root + ':' + path;
async function treeKids(root, path) {
  const k = tkey(root, path);
  if (!S.tree.has(k)) {
    try { S.tree.set(k, (await api('list', { root, path })).entries.filter(e => e.type === 'dir' && !e.hidden).map(e => e.name).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }))); }
    catch { S.tree.set(k, []); }
  }
  return S.tree.get(k);
}
function expandTo(root, path) {  // open every ancestor so the current folder is visible in the tree
  let p = '';
  S.open.add(tkey(root, ''));
  for (const part of path.split('/').filter(Boolean).slice(0, -1)) { p = p ? p + '/' + part : part; S.open.add(tkey(root, p)); }
}
let treeToken = 0;
async function renderTree() {
  const my = ++treeToken, t = T(), out = [];
  async function walk(root, path, depth, label) {
    const k = tkey(root, path), isOpen = S.open.has(k), on = t.root === root && t.path === path;
    const kids = isOpen ? await treeKids(root, path) : null;
    const tw = h('span', { class: 'tw' + (isOpen ? ' open' : '') }, icon('right'));
    const node = h('div', { class: 'tnode' + (on ? ' on' : ''), role: 'treeitem', 'aria-expanded': String(isOpen), 'aria-selected': String(on), style: `padding-left:${4 + depth * 14}px`, title: label,
      onclick: e => { if (e.target.closest('.tw')) { isOpen ? S.open.delete(k) : S.open.add(k); store.set('treeOpen', [...S.open]); renderTree(); } else go(root, path); } },
    tw, icon(depth ? 'folder' : 'drive', 'ico ' + (depth ? 'dir' : '')), h('span', { class: 'tn' }, label));
    dropTarget(node, root, path);
    out.push(node);
    if (kids) for (const name of kids.slice(0, 300)) await walk(root, path ? path + '/' + name : name, depth + 1, name);
  }
  for (const r of S.roots) await walk(r.id, '', 0, r.name);
  if (my === treeToken) $('#tree').replaceChildren(...out);
}

function renderBar() {
  const t = T();
  $('#back').disabled = !t.back.length; $('#fwd').disabled = !t.fwd.length; $('#up').disabled = !t.path && !t.search;
  const crumbs = [{ label: rootName(t.root), path: '' }];
  let acc = '';
  for (const part of t.path.split('/').filter(Boolean)) { acc = acc ? acc + '/' + part : part; crumbs.push({ label: part, path: acc }); }
  if (t.search) crumbs.push({ label: `Search: “${t.search.q}”`, path: null });
  $('#crumbs').replaceChildren(...crumbs.map(c => {
    const b = h('button', { onclick: () => c.path != null && go(t.root, c.path), title: c.label }, c.label);
    if (c.path != null) dropTarget(b, t.root, c.path);
    return h('li', {}, b);
  }));
  const fav = S.favs.some(f => f.root === t.root && f.path === t.path);
  $('#star').setAttribute('aria-pressed', String(fav));
  $('#vList').setAttribute('aria-pressed', String(t.view === 'list')); $('#vGrid').setAttribute('aria-pressed', String(t.view === 'grid'));
  $('#sort').value = t.sort; $('#kind').value = t.kind; $('#hidden').checked = t.hidden;
}

function stateView(ic, title, text, action, cls = '') {
  return h('div', { class: 'state ' + cls }, icon(ic), h('b', {}, title), text && h('div', {}, text), action);
}
// Big folders in list view draw only the rows on screen (fixed 32 px rows), so 50k items scroll smoothly.
const ROW = 32, VIRT_MIN = 400;
let virt = null;
function vdraw() {
  if (!virt) return;
  const box = $('#files'), { pad, cell, n } = virt;
  const top = box.scrollTop - pad.offsetTop, first = Math.max(0, Math.floor(top / ROW) - 10), last = Math.min(n, first + Math.ceil(box.clientHeight / ROW) + 20);
  if (virt.first === first && virt.last === last) return;
  virt.first = first; virt.last = last;
  const rows = [];
  for (let i = first; i < last; i++) { const el = cell(i); el.classList.add('vrow'); el.style.top = i * ROW + 'px'; rows.push(el); }
  pad.replaceChildren(...rows);
}
function ensureVisible(i) {
  const box = $('#files');
  if (!virt) return $('#it' + i)?.scrollIntoView({ block: 'nearest' });
  const y = virt.pad.offsetTop + i * ROW, head = 30;
  if (y - head < box.scrollTop) box.scrollTop = y - head;
  else if (y + ROW > box.scrollTop + box.clientHeight) box.scrollTop = y + ROW - box.clientHeight + 8;
  vdraw();
}
function renderFiles() {
  const t = T(), box = $('#files');
  virt = null;
  box.classList.toggle('gridmode', t.view === 'grid');
  if (t.loading && !t.entries.length) return box.replaceChildren(...Array.from({ length: 8 }, () => h('div', { class: 'skel' })));
  if (t.error) return box.replaceChildren(stateView(t.error.status === 403 ? 'lock' : 'alert', t.error.status === 403 ? 'Access denied' : 'Could not open this folder', t.error.message,
    h('button', { class: 'btn', onclick: () => load() }, icon('refresh'), 'Try again'), 'err'));
  const list = visible(t);
  if (t.search?.loading) return box.replaceChildren(stateView('search', 'Searching subfolders…', `Looking for “${t.search.q}”`));
  if (!list.length) {
    const txt = t.search ? `Nothing named like “${t.search.q}” under this folder.` : t.filter || t.kind ? 'No items match the filter.' : 'This folder is empty.';
    return box.replaceChildren(stateView(t.search ? 'search' : 'folder', t.search ? 'No results' : t.filter || t.kind ? 'No matches' : 'Empty folder', txt));
  }
  t.cursor = Math.min(t.cursor, list.length - 1);
  // shortcut: grid view renders up to 2000 cards then "show all"; virtualize the grid too if big image folders are slow
  const shown = t.view === 'list' && list.length > VIRT_MIN ? list : list.slice(0, t.limit);
  const cell = (e, i) => {
    const attrs = { role: 'option', 'aria-selected': String(t.sel.has(e.path)), id: 'it' + i, 'data-i': i, draggable: e.type !== 'link' ? 'true' : null, title: e.name };
    if (t.view === 'grid') {
      const vis = e.type === 'file' && e.category === 'Images' && !e.sensitive && !e.cloud && e.size < 8 << 20
        ? h('img', { class: 'thumb', src: rawUrl(e.root, e.path), alt: '', loading: 'lazy' }) : entryIcon(e);
      return h('div', { ...attrs, class: 'card' + (i === t.cursor ? ' cursor' : '') }, vis, h('div', { class: 'nm' }, e.name),
        h('div', { class: 'sub' }, e.type === 'file' ? fmtSize(e.size) : e.type === 'link' ? 'link' : 'folder'));
    }
    const badges = [e.type === 'link' && h('span', { class: 'badge warn', title: 'Links and junctions are not followed' }, 'link'),
      e.cloud && h('span', { class: 'badge', title: 'Online-only: not downloaded' }, 'online'), e.readonly && h('span', { class: 'badge' }, 'read-only'),
      e.sensitive && h('span', { class: 'badge warn', title: 'Name looks sensitive: preview off' }, 'private')];
    return h('div', { ...attrs, class: 'row' + (i === t.cursor ? ' cursor' : '') },
      h('div', { class: 'nm' }, entryIcon(e), h('span', {}, e.name), ...badges),
      h('div', { class: 'meta' }, t.search ? (parentOf(e.path) || rootName(e.root)) : fmtDate(e.mtime)),
      h('div', { class: 'meta num' }, e.type === 'file' ? fmtSize(e.size) : '—'),
      h('div', { class: 'meta' }, e.type === 'dir' ? 'Folder' : e.type === 'link' ? 'Link' : (e.ext || e.category).toUpperCase()));
  };
  const head = t.view === 'list' && h('div', { class: 'lhead', role: 'presentation' }, ...[['name', 'Name'], ['mtime', t.search ? 'Folder' : 'Modified'], ['size', 'Size'], ['category', 'Type']].map(([k, l], j) =>
    h('button', { class: (t.sort === k ? 'on ' : '') + (j === 2 ? 'num' : ''), onclick: () => { t.dir = t.sort === k ? -t.dir : 1; t.sort = k; render(); }, 'aria-label': 'Sort by ' + l }, l, t.sort === k ? (t.dir > 0 ? ' ↑' : ' ↓') : '')));
  if (t.view === 'list' && list.length > VIRT_MIN) {
    const pad = h('div', { class: 'vpad', role: 'presentation', style: `height:${list.length * ROW}px` });
    box.replaceChildren(head, pad);
    virt = { pad, n: list.length, cell: i => cell(list[i], i) };
    vdraw();
    if (!$('#it' + t.cursor)) box.removeAttribute('aria-activedescendant'); else box.setAttribute('aria-activedescendant', 'it' + t.cursor);
    return;
  }
  const items = shown.map(cell);
  const more = list.length > shown.length && h('div', { class: 'state' }, h('button', { class: 'btn', onclick: () => { t.limit = Infinity; renderFiles(); } }, `Show all ${list.length} items`));
  box.replaceChildren(...[head, t.view === 'grid' ? h('div', { class: 'grid' }, ...items) : items, more].flat().filter(Boolean));
  box.setAttribute('aria-activedescendant', 'it' + t.cursor);
}

function renderStatus() {
  const t = T(), list = visible(t), sel = selected(t);
  const size = sel.filter(e => e.type === 'file').reduce((a, e) => a + e.size, 0);
  $('#status').replaceChildren(...[
    h('span', {}, t.search ? `${plural(list.length, 'result')}${t.search.partial ? ' (stopped early, narrow the search)' : ''}` : plural(list.length, 'item')),
    sel.length ? h('span', {}, `${sel.length} selected${size ? ' · ' + fmtSize(size) : ''}`) : null,
    t.truncated ? h('span', {}, 'Folder has more items than shown') : null,
    t.unreadable ? h('span', {}, plural(t.unreadable, 'unreadable item')) : null,
    S.clip ? h('span', {}, `${S.clip.op === 'copy' ? 'Copied' : 'Cut'}: ${plural(S.clip.items.length, 'item')} · Ctrl+V to paste`) : null].filter(Boolean));
}

// ---------- inspector ----------
let inspToken = 0;
async function renderInspector() {
  const my = ++inspToken, t = T(), sel = selected(t), box = $('#insp');
  if (sel.length > 1) {
    const files = sel.filter(e => e.type === 'file');
    return box.replaceChildren(h('h2', {}, 'Selection'), h('div', { class: 'hero' }, icon('copy')), h('p', { class: 'title' }, plural(sel.length, 'item')),
      h('div', { class: 'kind' }, `${plural(files.length, 'file')}, ${plural(sel.length - files.length, 'folder')} · ${fmtSize(files.reduce((a, e) => a + e.size, 0))} in files`),
      actionsFor(sel));
  }
  const e = sel[0];
  if (!e) {
    if (t.error) return box.replaceChildren(h('h2', {}, 'Folder'), h('div', { class: 'note' }, t.error.message));
    const name = t.path ? baseName(t.path) : rootName(t.root);
    const folders = t.entries.filter(x => x.type === 'dir').length;
    return box.replaceChildren(h('h2', {}, 'This folder'), h('div', { class: 'hero' }, icon(t.path ? 'folder' : 'drive')), h('p', { class: 'title' }, name),
      h('div', { class: 'kind' }, `${plural(t.entries.length - folders, 'file')}, ${plural(folders, 'folder')}`),
      h('div', { class: 'actions' }, h('button', { class: 'btn', onclick: () => measure(t.root, t.path) }, icon('bars'), 'Measure size'),
        h('button', { class: 'btn', onclick: toggleFav }, icon('star'), S.favs.some(f => f.root === t.root && f.path === t.path) ? 'Unfavorite' : 'Favorite')),
      h('div', { id: 'measure' }));
  }
  const hero = h('div', { class: 'hero' }, entryIcon(e));
  const notes = [];
  if (e.type === 'link') notes.push('This is a link or junction. AtlasSpace shows it but never follows it, so it cannot lead outside your approved folders.');
  if (e.cloud) notes.push('Online-only file. AtlasSpace does not open it, so it is not downloaded.');
  if (e.sensitive) notes.push('The name looks sensitive (for example a statement or ID), so the preview is off.');
  box.replaceChildren(h('h2', {}, e.type === 'dir' ? 'Folder' : e.type === 'link' ? 'Link' : 'File'), hero, h('p', { class: 'title' }, e.name),
    h('div', { class: 'kind' }, e.type === 'file' ? `${(e.ext || 'no extension').toUpperCase()} · ${e.category}` : e.type === 'dir' ? 'Folder' : 'Link (not followed)'),
    ...notes.map(n => h('div', { class: 'note' }, n)),
    h('dl', { class: 'props' },
      h('dt', {}, 'Size'), h('dd', {}, e.type === 'file' ? `${fmtSize(e.size)} (${e.size.toLocaleString()} bytes)` : '—'),
      h('dt', {}, 'Modified'), h('dd', {}, fmtDate(e.mtime)), h('dt', {}, 'Created'), h('dd', {}, fmtDate(e.ctime)),
      h('dt', {}, 'Location'), h('dd', {}, rootName(e.root) + (parentOf(e.path) ? '/' + parentOf(e.path) : '')),
      h('dt', {}, 'Attributes'), h('dd', {}, [e.readonly && 'read-only', e.hidden && 'hidden', e.cloud && 'online-only'].filter(Boolean).join(', ') || 'none')),
    actionsFor([e]), h('div', { id: 'measure' }));
  if (e.type === 'dir') return;
  if (e.type !== 'file' || e.sensitive || e.cloud) return;
  try {
    const p = await api('preview', { root: e.root, path: e.path });
    if (my !== inspToken) return;
    if (p.kind === 'image') hero.replaceChildren(h('img', { src: rawUrl(e.root, e.path), alt: 'Preview of ' + e.name }));
    else if (p.kind === 'text') hero.replaceChildren(h('pre', {}, p.text + (p.truncated ? '\n…' : '')));
  } catch (err) { if (my === inspToken) hero.replaceChildren(h('div', { class: 'note' }, err.message)); }
}
function actionsFor(items) {
  const one = items.length === 1 ? items[0] : null, links = items.some(e => e.type === 'link');
  return h('div', { class: 'actions' },
    one?.type === 'dir' && h('button', { class: 'btn primary', onclick: () => go(one.root, one.path) }, 'Open'),
    one?.type === 'file' && !one.cloud && h('button', { class: 'btn primary', onclick: () => openFile(one) }, 'Open'),
    one && !links && h('button', { class: 'btn', onclick: () => renameDlg(one) }, icon('edit'), 'Rename'),
    !links && h('button', { class: 'btn', onclick: () => transferDlg('copy', items) }, icon('copy'), 'Copy to…'),
    !links && h('button', { class: 'btn', onclick: () => transferDlg('move', items) }, icon('move'), 'Move to…'),
    one?.type === 'dir' && h('button', { class: 'btn', onclick: () => measure(one.root, one.path) }, icon('bars'), 'Measure'),
    !links && S.trash && h('button', { class: 'btn danger', onclick: () => trashDlg(items) }, icon('trash'), 'Recycle'));
}
async function measure(root, path) {
  const box = $('#measure'); if (!box) return;
  box.replaceChildren(h('div', { class: 'skel' }));
  try {
    const r = await api('size', { root, path });
    const max = Math.max(1, ...r.children.map(c => c.size));
    box.replaceChildren(h('h2', {}, 'Size'), h('p', { class: 'title' }, fmtSize(r.size)),
      h('div', { class: 'kind' }, `${plural(r.files, 'file')} in ${plural(r.folders, 'folder')}${r.partial ? ' · stopped early (very large folder), so this is a minimum' : ''}`),
      h('div', { class: 'bars' }, ...r.children.slice(0, 12).map(c => h('div', { class: 'barrow' }, h('span', { class: 'bn' }, c.name), h('span', { class: 'bv' }, fmtSize(c.size)),
        h('div', { class: 'track' }, h('div', { class: 'fill', style: `width:${Math.max(1, (100 * c.size) / max).toFixed(1)}%` }))))));
  } catch (e) { box.replaceChildren(h('div', { class: 'note' }, e.message)); }
}

// ---------- operations ----------
function toast(msg, { err = false, action = null, ms = 6000 } = {}) {
  const el = h('div', { class: 'toast' + (err ? ' err' : ''), role: err ? 'alert' : 'status' }, msg, action && h('button', { onclick: () => { action.fn(); el.remove(); } }, action.label));
  $('#toasts').append(el); setTimeout(() => el.remove(), ms);
}
const fail = e => toast(e.message || String(e), { err: true });
async function refresh() { S.tree.clear(); await Promise.all(S.tabs.map(t => load(t, true))); renderSide(); }

let lastFocus = null;
function dialog(build) {
  return new Promise(resolve => {
    lastFocus = document.activeElement;
    const m = $('#modal');
    const close = v => { m.hidden = true; m.replaceChildren(); document.removeEventListener('keydown', esc, true); lastFocus?.focus?.(); resolve(v); };
    const esc = e => { if (e.key === 'Escape') { e.stopPropagation(); close(null); } };
    const d = h('div', { class: 'dialog', role: 'dialog', 'aria-modal': 'true' });
    build(d, close);
    m.replaceChildren(d); m.hidden = false;
    m.onclick = e => { if (e.target === m) close(null); };
    document.addEventListener('keydown', esc, true);
    (d.querySelector('input') || d.querySelector('.primary') || d.querySelector('button'))?.focus();
  });
}
function renameDlg(e) {
  return dialog((d, close) => {
    const inp = h('input', { type: 'text', value: e.name, 'aria-label': 'New name' }), err = h('div', { class: 'err', role: 'alert' });
    const ok = async () => {
      try { await post('rename', { root: e.root, path: e.path, name: inp.value }); close(true); T().sel = new Set([parentOf(e.path) ? parentOf(e.path) + '/' + inp.value : inp.value]); await refresh(); }
      catch (x) { err.textContent = x.message; }
    };
    inp.addEventListener('keydown', k => k.key === 'Enter' && ok());
    d.append(h('h2', {}, 'Rename'), inp, err, h('div', { class: 'row2' }, h('button', { class: 'btn', onclick: () => close(null) }, 'Cancel'), h('button', { class: 'btn primary', onclick: ok }, 'Rename')));
    const dot = e.type === 'file' ? e.name.lastIndexOf('.') : -1;
    setTimeout(() => { inp.focus(); inp.setSelectionRange(0, dot > 0 ? dot : e.name.length); });
  });
}
async function mkdirDlg() {
  const t = T();
  try { const r = await post('mkdir', { root: t.root, path: t.path, name: 'New folder' }); await refresh(); const p = t.path ? t.path + '/' + r.name : r.name; t.sel = new Set([p]); render(); const e = selected()[0]; if (e) renameDlg(e); }
  catch (e) { fail(e); }
}
function trashDlg(items) {
  if (!S.trash) return toast('The Recycle Bin is only available on Windows.', { err: true });
  return dialog((d, close) => {
    const ok = async () => {
      close(true);
      try { const r = await post('trash', { root: items[0].root, items: items.map(e => e.path), confirm: true }); watch(r.job); } catch (e) { fail(e); }
    };
    d.append(h('h2', {}, `Send ${plural(items.length, 'item')} to the Recycle Bin?`),
      h('p', {}, 'You can restore them from the Windows Recycle Bin. If Windows cannot recycle an item (for example it is too large), Windows asks before deleting it.'),
      h('ul', {}, ...items.slice(0, 12).map(e => h('li', {}, e.name)), items.length > 12 && h('li', {}, `and ${items.length - 12} more`)),
      h('div', { class: 'row2' }, h('button', { class: 'btn', onclick: () => close(null) }, 'Cancel'), h('button', { class: 'btn primary', onclick: ok }, 'Recycle')));
  });
}
// folder picker for "Copy to / Move to"
function transferDlg(op, items) {
  const src = { root: items[0].root };
  let cur = { root: T().root, path: T().path };
  return dialog((d, close) => {
    const pick = h('div', { class: 'picker', role: 'listbox', 'aria-label': 'Destination folders' });
    const draw = async () => {
      const crumb = h('div', { class: 'pcrumb' }, rootName(cur.root) + (cur.path ? '/' + cur.path : ''));
      let kids = [];
      try { kids = await treeKids(cur.root, cur.path); } catch { /* empty */ }
      pick.replaceChildren(crumb,
        ...(cur.path ? [h('button', { class: 'navlink', onclick: () => { cur.path = parentOf(cur.path); draw(); } }, icon('up'), h('span', {}, '..'))]
          : S.roots.filter(r => r.id !== cur.root).map(r => h('button', { class: 'navlink', onclick: () => { cur = { root: r.id, path: '' }; draw(); } }, icon('drive'), h('span', {}, r.name)))),
        ...kids.map(n => h('button', { class: 'navlink', onclick: () => { cur.path = cur.path ? cur.path + '/' + n : n; draw(); } }, icon('folder', 'ico dir'), h('span', {}, n))));
    };
    draw();
    d.append(h('h2', {}, `${op === 'copy' ? 'Copy' : 'Move'} ${plural(items.length, 'item')} to…`), pick,
      h('div', { class: 'row2' }, h('button', { class: 'btn', onclick: () => close(null) }, 'Cancel'),
        h('button', { class: 'btn primary', onclick: () => { close(true); transfer(op, src.root, items.map(e => e.path), cur.root, cur.path); } }, op === 'copy' ? 'Copy here' : 'Move here')));
  });
}
async function transfer(op, root, items, destRoot, dest) {
  try {
    const plan = await post('plan', { op, root, items, dest_root: destRoot, dest });
    if (plan.problems.length === items.length) return toast(plan.problems[0].error, { err: true });
    let conflict = 'skip';
    if (plan.conflicts.length) {
      conflict = await dialog((d, close) => d.append(h('h2', {}, `${plural(plan.conflicts.length, 'name')} already exist${plan.conflicts.length === 1 ? 's' : ''} there`),
        h('p', {}, 'AtlasSpace never overwrites. Skip these items, or keep both by adding a number to the new copy.'),
        h('ul', {}, ...plan.conflicts.slice(0, 12).map(n => h('li', {}, n))),
        h('div', { class: 'row2' }, h('button', { class: 'btn', onclick: () => close(null) }, 'Cancel'), h('button', { class: 'btn', onclick: () => close('skip') }, 'Skip'),
          h('button', { class: 'btn primary', onclick: () => close('keep_both') }, 'Keep both'))));
      if (!conflict) return;
    }
    const r = await post(op, { root, items, dest_root: destRoot, dest, conflict });
    if (op === 'move' && S.clip?.op === 'move') S.clip = null;
    watch(r.job);
  } catch (e) { fail(e); }
}
function paste(destRoot, dest) {
  if (!S.clip) return;
  transfer(S.clip.op === 'copy' ? 'copy' : 'move', S.clip.root, S.clip.items, destRoot, dest);
}
function clip(op) {
  const sel = selected().filter(e => e.type !== 'link');
  if (!sel.length) return;
  S.clip = { op, root: sel[0].root, items: sel.map(e => e.path) };
  toast(`${op === 'copy' ? 'Copied' : 'Cut'} ${plural(sel.length, 'item')}. Open a folder and press Ctrl+V.`, { ms: 3000 });
  renderStatus();
}
async function toggleFav() {
  const t = T(), on = !S.favs.some(f => f.root === t.root && f.path === t.path);
  try { S.favs = (await post('favorite', { root: t.root, path: t.path, on })).favorites; render(); } catch (e) { fail(e); }
}
async function undoOp(id, needConfirm) {
  if (needConfirm) {
    const ok = await dialog((d, close) => d.append(h('h2', {}, 'Undo this copy?'), h('p', {}, 'The copies (or new folder) go to the Recycle Bin. The originals are not touched.'),
      h('div', { class: 'row2' }, h('button', { class: 'btn', onclick: () => close(null) }, 'Cancel'), h('button', { class: 'btn primary', onclick: () => close(true) }, 'Undo'))));
    if (!ok) return;
  }
  try { await post('undo', { op: id, confirm: !!needConfirm }); toast('Undone.', { ms: 2500 }); await refresh(); loadJournal(); } catch (e) { fail(e); }
}
async function undoLast() {
  await loadJournal();
  const last = S.journal.find(j => j.undoable);
  if (!last) return toast('Nothing to undo.', { ms: 2500 });
  undoOp(last.id, last.op === 'copy' || last.op === 'mkdir');
}

// ---------- jobs and activity ----------
let polling = null;
function watch(jobId) { S.seenJobs.add(jobId); if (!polling) poll(); }
async function poll() {
  polling = true;
  try {
    S.jobs = (await api('jobs')).jobs;
    renderJobs();
    for (const j of S.jobs) {
      if (S.seenJobs.has(j.id) && j.state !== 'running') {
        S.seenJobs.delete(j.id);
        const undoable = j.op_id && (j.kind === 'move' || j.kind === 'copy');
        const msg = j.state === 'failed' ? `${j.label} failed: ${j.message}` : `${j.label}: ${j.state}${j.errors.length ? ` (${plural(j.errors.length, 'item')} skipped, see Activity)` : ''}`;
        toast(msg, { err: j.state === 'failed', action: undoable ? { label: 'Undo', fn: () => undoOp(j.op_id, j.kind === 'copy') } : null });
        await refresh(); loadJournal();
      }
    }
  } catch (e) { fail(e); }
  if (S.jobs.some(j => j.state === 'running') || S.seenJobs.size) setTimeout(poll, 500); else polling = null;
}
function renderJobs() {
  $('#jobs').replaceChildren(...S.jobs.slice(0, 8).map(j => {
    const pct = j.bytes_total ? (100 * j.bytes_done) / j.bytes_total : j.items_total ? (100 * j.items_done) / j.items_total : j.state === 'running' ? 0 : 100;
    return h('div', { class: 'job ' + (j.state === 'failed' ? 'failed' : '') },
      h('div', {}, h('div', { class: 'jl' }, j.label), h('div', { class: 'js' }, j.state === 'running' ? `${j.current || 'starting'} · ${j.bytes_total ? fmtSize(j.bytes_done) + ' of ' + fmtSize(j.bytes_total) : j.items_done + ' of ' + j.items_total}` : j.message || j.state)),
      j.state === 'running' ? h('button', { class: 'btn', onclick: () => post('cancel', { job: j.id }).catch(fail) }, 'Cancel') : h('span', { class: 'js' }, j.state),
      h('div', { class: 'track', role: 'progressbar', 'aria-valuenow': Math.round(pct), 'aria-valuemin': 0, 'aria-valuemax': 100, 'aria-label': j.label }, h('div', { class: 'fill', style: `width:${pct.toFixed(1)}%` })),
      j.errors.length ? h('ul', {}, ...j.errors.slice(0, 6).map(x => h('li', {}, `${x.name}: ${x.error}`))) : null);
  }));
}
async function loadJournal() {
  try { S.journal = (await api('journal')).journal; } catch { return; }
  $('#journal').replaceChildren(...(S.journal.length ? S.journal.slice(0, 50).map(j => h('li', { class: j.undone ? 'undone' : '' },
    h('span', { class: 'jt' }, fmtDate(j.time).slice(5)), h('span', { class: 'jo' }, j.op), h('span', { class: 'jn', title: j.names.join(', ') }, j.names.join(', ') + (j.count > j.names.length ? ` +${j.count - j.names.length}` : '')),
    j.undoable ? h('button', { class: 'btn', onclick: () => undoOp(j.id, j.op === 'copy' || j.op === 'mkdir') }, icon('undo'), 'Undo') : h('span', { class: 'jt' }, j.undone ? 'undone' : j.op === 'trash' ? 'in Recycle Bin' : '')))
    : [h('li', {}, h('span', { class: 'jn' }, 'No operations yet.'))]));
}
function toggleActivity(force) {
  const a = $('#activity'), show = force ?? a.hidden;
  a.hidden = !show; $('#actBtn').setAttribute('aria-pressed', String(show));
  if (show) { loadJournal(); poll(); }
}

// ---------- selection, keyboard, mouse ----------
function setCursor(i, { extend = false, toggle = false } = {}) {
  const t = T(), list = visible(t);
  if (!list.length) return;
  i = Math.max(0, Math.min(list.length - 1, i));
  if (extend) { const [a, b] = [Math.min(t.anchor, i), Math.max(t.anchor, i)]; t.sel = new Set(list.slice(a, b + 1).map(e => e.path)); }
  else if (toggle) { const p = list[i].path; t.sel.has(p) ? t.sel.delete(p) : t.sel.add(p); t.anchor = i; }
  else { t.sel = new Set([list[i].path]); t.anchor = i; }
  t.cursor = i;
  paintSel(); renderInspector(); renderStatus();
  ensureVisible(i);
}
// update selection in place: rebuilding the rows would break double-click and lose hover state
function paintSel() {
  const t = T(), list = visible(t);
  for (const el of $('#files').querySelectorAll('[data-i]')) {
    const i = +el.dataset.i;
    el.setAttribute('aria-selected', String(!!list[i] && t.sel.has(list[i].path)));
    el.classList.toggle('cursor', i === t.cursor);
  }
  if ($('#it' + t.cursor)) $('#files').setAttribute('aria-activedescendant', 'it' + t.cursor);
}
function openEntry(e) {
  if (e.type === 'dir') go(e.root, e.path);
  else if (e.type === 'link') toast('Links and junctions are not followed.', { ms: 3000 });
  else openFile(e);
}
// Hand a document or media file to its Windows app. The server allows only passive types; the first open of each type asks first.
async function openFile(e) {
  let info;
  try { info = await api('opener', { root: e.root, path: e.path }); } catch (x) { return fail(x); }
  if (!info.allowed) { T().sel = new Set([e.path]); renderInspector(); return toast(info.reason, { ms: 5000 }); }
  const ext = (e.ext || '').toLowerCase(), app = info.app || 'its default Windows app';
  const trusted = JSON.parse(sessionStorage.getItem('atlasspace.openok') || '[]');
  if (!trusted.includes(ext)) {
    const ok = await dialog((d, close) => {
      const again = h('input', { type: 'checkbox', id: 'openagain' });
      d.append(h('h2', {}, `Open “${e.name}”?`),
        h('p', {}, `It opens in ${app}. AtlasSpace opens only documents, pictures, audio and video, never programs, scripts or macro files.`),
        h('label', { class: 'chk' }, again, `Don't ask again for .${ext} files until I close this tab`),
        h('div', { class: 'row2' }, h('button', { class: 'btn', onclick: () => close(null) }, 'Cancel'),
          h('button', { class: 'btn primary', onclick: () => close({ again: again.checked }) }, 'Open')));
    });
    if (!ok) return;
    if (ok.again) sessionStorage.setItem('atlasspace.openok', JSON.stringify([...trusted, ext]));
  }
  try { await post('open', { root: e.root, path: e.path, confirm: true }); toast(`Opened ${e.name} in ${app}.`, { ms: 3000 }); } catch (x) { fail(x); }
}
function gridCols() { const g = $('#files .grid'); return g ? getComputedStyle(g).gridTemplateColumns.split(' ').length : 1; }

let vraf = 0;
$('#files').addEventListener('scroll', () => { if (virt && !vraf) vraf = requestAnimationFrame(() => { vraf = 0; vdraw(); }); }, { passive: true });
$('#files').addEventListener('click', e => {
  const el = e.target.closest('[data-i]');
  if (!el) { if (e.target.closest('.lhead,button')) return; T().sel.clear(); paintSel(); renderInspector(); renderStatus(); return; }
  setCursor(+el.dataset.i, { extend: e.shiftKey, toggle: e.ctrlKey || e.metaKey });
  $('#files').focus({ preventScroll: true });
});
$('#files').addEventListener('dblclick', e => { const el = e.target.closest('[data-i]'); if (el) openEntry(visible()[+el.dataset.i]); });
$('#files').addEventListener('keydown', e => {
  const t = T(), list = visible(t), cols = t.view === 'grid' ? gridCols() : 1, mod = e.ctrlKey || e.metaKey;
  const move = d => { e.preventDefault(); setCursor(t.cursor + d, { extend: e.shiftKey }); };
  if (e.key === 'ArrowDown') move(cols);
  else if (e.key === 'ArrowUp') move(-cols);
  else if (e.key === 'ArrowRight' && cols > 1) move(1);
  else if (e.key === 'ArrowLeft' && cols > 1) move(-1);
  else if (e.key === 'Home') move(-t.cursor);
  else if (e.key === 'End') move(list.length);
  else if (e.key === 'PageDown') move(10 * cols);
  else if (e.key === 'PageUp') move(-10 * cols);
  else if (e.key === ' ' ) { e.preventDefault(); setCursor(t.cursor, { toggle: true }); }
  else if (e.key === 'Enter' && list[t.cursor]) { e.preventDefault(); openEntry(list[t.cursor]); }
  else if (e.key === 'F2' && selected().length === 1) { e.preventDefault(); renameDlg(selected()[0]); }
  else if (e.key === 'Delete' && selected().length) { e.preventDefault(); trashDlg(selected()); }
  else if (mod && e.key.toLowerCase() === 'a') { e.preventDefault(); t.sel = new Set(list.map(x => x.path)); paintSel(); renderInspector(); renderStatus(); }
  else if (mod && e.key.toLowerCase() === 'c') { e.preventDefault(); clip('copy'); }
  else if (mod && e.key.toLowerCase() === 'x') { e.preventDefault(); clip('move'); }
  else if (mod && e.key.toLowerCase() === 'v') { e.preventDefault(); paste(t.root, t.path); }
  else if (e.key === 'Escape') { t.sel.clear(); paintSel(); renderInspector(); renderStatus(); }
  else if (e.key === 'ContextMenu' || (e.shiftKey && e.key === 'F10')) { e.preventDefault(); const r = $('#it' + t.cursor)?.getBoundingClientRect(); if (list[t.cursor] && !t.sel.has(list[t.cursor].path)) setCursor(t.cursor); showMenu(r ? r.left + 40 : 200, r ? r.bottom : 200, !!list[t.cursor]); }
  else if (!mod && !e.altKey && e.key.length === 1 && /\S/.test(e.key)) { // type-ahead
    const now = Date.now(); typed = now - typedAt > 800 ? e.key : typed + e.key; typedAt = now;
    const i = list.findIndex(x => x.name.toLowerCase().startsWith(typed.toLowerCase())); if (i >= 0) setCursor(i);
  }
});
let typed = '', typedAt = 0;

document.addEventListener('keydown', e => {
  if (!$('#modal').hidden || !$('#palette').hidden) return;
  const mod = e.ctrlKey || e.metaKey, k = e.key.toLowerCase(), inField = e.target.matches('input, select, textarea');
  if (mod && k === 'k') { e.preventDefault(); openPalette(); }
  else if (mod && k === 't') { e.preventDefault(); newTab(T().root, T().path); }
  else if (mod && k === 'w') { e.preventDefault(); closeTab(S.active); }
  else if (mod && e.key === 'Tab') { e.preventDefault(); S.active = (S.active + (e.shiftKey ? S.tabs.length - 1 : 1)) % S.tabs.length; render(); }
  else if (mod && k === 'f') { e.preventDefault(); $('#q').focus(); $('#q').select(); }
  else if (mod && k === '1') { e.preventDefault(); setView('list'); }
  else if (mod && k === '2') { e.preventDefault(); setView('grid'); }
  else if (mod && k === 'j') { e.preventDefault(); toggleActivity(); }
  else if (mod && e.shiftKey && k === 's') { e.preventDefault(); insights('storage'); }
  else if (mod && e.shiftKey && k === 'd') { e.preventDefault(); insights('dups'); }
  else if (mod && k === 'b') { e.preventDefault(); toggleSide(); }
  else if (mod && k === 'i') { e.preventDefault(); $('#app').classList.toggle('noinsp'); }
  else if (mod && e.shiftKey && k === 'n') { e.preventDefault(); mkdirDlg(); }
  else if (mod && k === 'z' && !inField) { e.preventDefault(); undoLast(); }
  else if (e.altKey && e.key === 'ArrowLeft') { e.preventDefault(); history(-1); }
  else if (e.altKey && e.key === 'ArrowRight') { e.preventDefault(); history(1); }
  else if (e.key === 'Backspace' && !inField) { e.preventDefault(); goUp(); }
  else if (e.key === 'F5') { e.preventDefault(); refresh(); }
});
function history(dir) {
  const t = T(), from = dir < 0 ? t.back : t.fwd, to = dir < 0 ? t.fwd : t.back;
  if (!from.length) return;
  to.push({ root: t.root, path: t.path });
  const p = from.pop(); go(p.root, p.path, { push: false });
}
function goUp() { const t = T(); if (t.search) { t.search = null; $('#q').value = ''; return render(); } if (t.path) go(t.root, parentOf(t.path)); }
function setView(v) { T().view = v; store.set('view', v); render(); }
function toggleSide() { const a = $('#app'); if (document.body.clientWidth <= 860) a.classList.toggle('showside'); else a.classList.toggle('noside'); }

// context menu
function showMenu(x, y, onItem) {
  const t = T(), sel = selected(t), one = sel.length === 1 ? sel[0] : null, links = sel.some(e => e.type === 'link'), m = $('#menu');
  const item = (ic, label, fn, { kbd, danger, disabled } = {}) => h('button', { role: 'menuitem', class: danger ? 'danger' : '', disabled, onclick: () => { hideMenu(); fn(); } }, icon(ic), label, kbd && h('kbd', {}, kbd));
  const entries = onItem && sel.length ? [
    one?.type === 'dir' && item('folder', 'Open', () => go(one.root, one.path), { kbd: 'Enter' }),
    one?.type === 'file' && !one.cloud && item('file', 'Open in its app', () => openFile(one), { kbd: 'Enter' }),
    one?.type === 'dir' && item('plus', 'Open in new tab', () => newTab(one.root, one.path)),
    !links && item('copy', 'Copy', () => clip('copy'), { kbd: 'Ctrl C' }),
    !links && item('cut', 'Cut', () => clip('move'), { kbd: 'Ctrl X' }),
    one?.type === 'dir' && S.clip && item('paste', 'Paste into folder', () => paste(one.root, one.path)),
    h('hr'),
    !links && item('copy', 'Copy to…', () => transferDlg('copy', sel)),
    !links && item('move', 'Move to…', () => transferDlg('move', sel)),
    one && !links && item('edit', 'Rename', () => renameDlg(one), { kbd: 'F2' }),
    one?.type === 'dir' && item('bars', 'Measure size', () => { renderInspector().then(() => measure(one.root, one.path)); }),
    !links && S.trash && h('hr'), !links && S.trash && item('trash', 'Send to Recycle Bin', () => trashDlg(sel), { kbd: 'Del', danger: true }),
  ] : [
    item('paste', 'Paste', () => paste(t.root, t.path), { kbd: 'Ctrl V', disabled: !S.clip }),
    item('folderplus', 'New folder', mkdirDlg, { kbd: 'Ctrl Shift N' }),
    item('refresh', 'Refresh', refresh, { kbd: 'F5' }),
    item('check', 'Select all', () => { t.sel = new Set(visible(t).map(e => e.path)); render(); }, { kbd: 'Ctrl A' }),
    item('bars', 'Measure this folder', () => { t.sel.clear(); renderInspector().then(() => measure(t.root, t.path)); }),
  ];
  m.replaceChildren(...entries.filter(Boolean));
  m.hidden = false;
  const r = m.getBoundingClientRect();
  m.style.left = Math.min(x, innerWidth - r.width - 8) + 'px'; m.style.top = Math.min(y, innerHeight - r.height - 8) + 'px';
  m.querySelector('button:not(:disabled)')?.focus();
}
function hideMenu() { $('#menu').hidden = true; }
$('#files').addEventListener('contextmenu', e => {
  e.preventDefault();
  const el = e.target.closest('[data-i]');
  if (el && !T().sel.has(visible()[+el.dataset.i].path)) setCursor(+el.dataset.i);
  if (!el) { T().sel.clear(); render(); }
  showMenu(e.clientX, e.clientY, !!el);
});
document.addEventListener('click', e => { if (!e.target.closest('#menu')) hideMenu(); });
$('#menu').addEventListener('keydown', e => {
  const items = [...$('#menu').querySelectorAll('button:not(:disabled)')], i = items.indexOf(document.activeElement);
  if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length].focus(); }
  else if (e.key === 'ArrowUp') { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
  else if (e.key === 'Escape') { hideMenu(); $('#files').focus(); }
});

// drag and drop (Ctrl = copy)
$('#files').addEventListener('dragstart', e => {
  const el = e.target.closest('[data-i]'); if (!el) return;
  const t = T(), it = visible(t)[+el.dataset.i];
  if (!t.sel.has(it.path)) setCursor(+el.dataset.i);
  const items = selected(t).filter(x => x.type !== 'link').map(x => x.path);
  e.dataTransfer.setData('application/x-atlasspace', JSON.stringify({ root: t.root, items }));
  e.dataTransfer.effectAllowed = 'copyMove';
});
function dropTarget(el, root, path) {
  el.addEventListener('dragover', e => { if (e.dataTransfer.types.includes('application/x-atlasspace')) { e.preventDefault(); e.dataTransfer.dropEffect = e.ctrlKey ? 'copy' : 'move'; el.classList.add('on'); } });
  el.addEventListener('dragleave', () => el.classList.remove('on'));
  el.addEventListener('drop', e => {
    e.preventDefault(); el.classList.remove('on');
    const d = JSON.parse(e.dataTransfer.getData('application/x-atlasspace') || 'null');
    if (d?.items?.length) transfer(e.ctrlKey ? 'copy' : 'move', d.root, d.items, root, path);
  });
}
$('#files').addEventListener('dragover', e => {
  const el = e.target.closest('[data-i]'), it = el && visible()[+el.dataset.i];
  if (it?.type === 'dir' && e.dataTransfer.types.includes('application/x-atlasspace')) { e.preventDefault(); e.dataTransfer.dropEffect = e.ctrlKey ? 'copy' : 'move'; }
});
$('#files').addEventListener('drop', e => {
  const el = e.target.closest('[data-i]'), it = el && visible()[+el.dataset.i];
  if (it?.type !== 'dir') return;
  e.preventDefault();
  const d = JSON.parse(e.dataTransfer.getData('application/x-atlasspace') || 'null');
  if (d?.items?.length && !d.items.includes(it.path)) transfer(e.ctrlKey ? 'copy' : 'move', d.root, d.items, it.root, it.path);
});

// ---------- insights: storage and duplicates (needs the index) ----------
async function waitJob(id) {
  watch(id);
  for (;;) {
    await new Promise(r => setTimeout(r, 300));
    const j = (await api('jobs')).jobs.find(x => x.id === id);
    if (!j || j.state !== 'running') return j;
  }
}
const ago = t => { const s = Date.now() / 1000 - t; return s < 90 ? 'just now' : s < 5400 ? Math.round(s / 60) + ' min ago' : s < 129600 ? Math.round(s / 3600) + ' h ago' : Math.round(s / 86400) + ' days ago'; };
function insights(tabName = 'storage') {
  const t = T(), scope = { root: t.root, path: t.path };
  const where = rootName(scope.root) + (scope.path ? '/' + scope.path : '');
  return dialog((d, close) => {
    d.classList.add('insights');
    d.setAttribute('aria-label', 'Insights');
    const body = h('div', { class: 'ibody' }), status = h('div', { class: 'istatus' });
    const tabs = h('div', { class: 'seg', role: 'tablist' });
    const goTo = (path) => { close(null); go(scope.root, parentOf(path)).then(() => { T().sel = new Set([path]); T().cursor = path; render(); }); };
    const fileRow = (f, extra) => h('button', { class: 'irow', onclick: () => goTo(f.rel), title: f.rel }, entryIcon({ type: 'file', category: f.category }), h('span', { class: 'in' }, f.name), h('span', { class: 'ip' }, parentOf(f.rel) || '/'), h('span', { class: 'iv' }, extra));
    const bars = (rows, total, label) => h('div', { class: 'bars' }, ...rows.map(r => h('div', { class: 'barrow' }, h('span', { class: 'bn' }, label(r)), h('span', { class: 'bv' }, fmtSize(r.size || 0)),
      h('div', { class: 'track' }, h('div', { class: 'fill', style: `width:${Math.max(0.5, (100 * (r.size || 0)) / Math.max(1, total)).toFixed(1)}%` })))));
    const reindex = async () => {
      body.replaceChildren(h('div', { class: 'state' }, h('div', { class: 'skel' }), h('p', {}, `Indexing ${rootName(scope.root)}… Only names, sizes and dates are read; files that may be duplicates are hashed.`)));
      try { const j = await waitJob((await post('index', { root: scope.root })).job); if (j?.state !== 'done') throw new Error(j?.message || 'Indexing stopped.'); draw(); } catch (e) { body.replaceChildren(h('div', { class: 'note' }, e.message)); }
    };
    let cur = tabName;
    const draw = async () => {
      tabs.replaceChildren(...[['storage', 'Storage', 'bars'], ['dups', 'Duplicates', 'copy']].map(([k, l, ic]) => h('button', { role: 'tab', 'aria-selected': String(cur === k), 'aria-pressed': String(cur === k), onclick: () => { cur = k; draw(); } }, icon(ic), l)));
      body.replaceChildren(h('div', { class: 'skel' }));
      let r;
      try { r = (await api('index', { root: scope.root })).info && await api(cur === 'storage' ? 'storage' : 'duplicates', scope); }
      catch (e) { body.replaceChildren(h('div', { class: 'note' }, e.message)); return; }
      if (!r) {
        status.replaceChildren('Not indexed yet');
        body.replaceChildren(h('div', { class: 'state' }, icon('bars'), h('h3', {}, `${rootName(scope.root)} has not been indexed`),
          h('p', {}, 'Indexing reads file names, sizes and dates, and hashes only files that could be duplicates. Nothing is changed. Online-only OneDrive files are never downloaded.'),
          h('button', { class: 'btn primary', onclick: reindex }, icon('refresh'), 'Index now')));
        return;
      }
      status.replaceChildren(`Indexed ${ago(r.info.indexed_at)} · ${plural(r.info.files, 'file')} in ${rootName(scope.root)} · `, h('button', { class: 'linkbtn', onclick: reindex }, 'Re-index'));
      if (cur === 'storage') {
        if (!r.files) { body.replaceChildren(h('div', { class: 'state' }, h('p', {}, 'No files here.'))); return; }
        body.replaceChildren(
          h('div', { class: 'kpis' }, h('div', {}, h('b', {}, fmtSize(r.size)), h('span', {}, 'in this folder')), h('div', {}, h('b', {}, r.files.toLocaleString()), h('span', {}, 'files')), h('div', {}, h('b', {}, String(r.categories.length)), h('span', {}, 'kinds'))),
          h('div', { class: 'icols' },
            h('section', {}, h('h3', {}, 'Where the space goes'), bars(r.children.slice(0, 14), r.size, c => h('button', { class: 'linkbtn', onclick: () => c.dir ? (close(null), go(scope.root, (scope.path ? scope.path + '/' : '') + c.name)) : goTo((scope.path ? scope.path + '/' : '') + c.name) }, c.dir ? '▸ ' + c.name : c.name))),
            h('section', {}, h('h3', {}, 'By kind'), bars(r.categories, r.size, c => `${c.category} · ${c.n.toLocaleString()}`))),
          h('div', { class: 'icols' },
            h('section', {}, h('h3', {}, 'Largest files'), h('div', { class: 'ilist' }, ...r.largest.slice(0, 15).map(f => fileRow(f, fmtSize(f.size))))),
            h('section', {}, h('h3', {}, 'Oldest files'), h('div', { class: 'ilist' }, ...r.oldest.slice(0, 15).map(f => fileRow(f, fmtDate(f.mtime).slice(0, 10)))))));
      } else {
        if (!r.groups.length) { body.replaceChildren(h('div', { class: 'state' }, icon('check'), h('h3', {}, 'No duplicates found here'), h('p', {}, 'Only identical contents count. Empty files, online-only files and files with sensitive names are not compared.'))); return; }
        const groups = r.groups.map(g => {
          const keep = { v: [...g.items].sort((a, b) => a.mtime - b.mtime)[0].path };  // default: keep the oldest copy
          const drop = new Set(g.items.map(i => i.path).filter(p => p !== keep.v));
          const btn = h('button', { class: 'btn danger' });
          const list = h('div', { class: 'ilist' });
          const paint = () => {
            list.replaceChildren(...g.items.map(i => h('div', { class: 'drow' + (i.path === keep.v ? ' keep' : '') },
              h('label', { class: 'kp', title: 'Keep this copy' }, h('input', { type: 'radio', name: 'k' + g.sha, checked: i.path === keep.v, onchange: () => { keep.v = i.path; drop.delete(i.path); g.items.forEach(x => x.path !== keep.v && drop.add(x.path)); paint(); } }), i.path === keep.v ? 'Keep' : ''),
              i.path === keep.v ? h('span', {}) : h('input', { type: 'checkbox', checked: drop.has(i.path), 'aria-label': 'Recycle ' + i.path, onchange: e => { e.target.checked ? drop.add(i.path) : drop.delete(i.path); paint(); } }),
              h('button', { class: 'linkbtn in', onclick: () => goTo(i.path), title: i.path }, i.path), h('span', { class: 'iv' }, fmtDate(i.mtime).slice(0, 10)))));
            btn.replaceChildren(icon('trash'), drop.size ? `Recycle ${plural(drop.size, 'copy').replace('copys', 'copies')}` : 'Nothing selected');
            btn.disabled = !drop.size || !S.trash;
          };
          btn.onclick = async () => {
            if (btn.dataset.armed !== '1') { btn.dataset.armed = '1'; btn.replaceChildren(icon('alert'), `Confirm: recycle ${drop.size}, keep 1`); return; }
            btn.disabled = true;
            try {
              const j = await waitJob((await post('dedupe', { root: scope.root, sha: g.sha, keep: keep.v, items: [...drop], confirm: true })).job);
              if (j?.state === 'failed') throw new Error(j.message);
              toast(`Recycled ${plural(drop.size, 'duplicate')}; kept ${baseName(keep.v)}.`); draw();
            } catch (e) { fail(e); delete btn.dataset.armed; paint(); }
          };
          paint();
          return h('section', { class: 'dgroup' }, h('div', { class: 'dhead' }, h('b', {}, `${g.items.length} × ${fmtSize(g.size)}`), h('span', {}, `${fmtSize(g.wasted)} recoverable`), btn), list);
        });
        body.replaceChildren(h('div', { class: 'kpis' }, h('div', {}, h('b', {}, fmtSize(r.wasted)), h('span', {}, 'recoverable')), h('div', {}, h('b', {}, r.group_count.toLocaleString()), h('span', {}, 'duplicate groups'))),
          h('p', { class: 'hint' }, 'Same contents, checked by hash. The oldest copy is kept by default. Before anything is recycled, every copy is checked again; if one changed, nothing happens.' + (S.trash ? '' : ' The Recycle Bin is only available on Windows.')),
          ...groups, ...(r.group_count > r.groups.length ? [h('p', { class: 'hint' }, `Showing the ${r.groups.length} groups that free the most space.`)] : []));
      }
    };
    d.append(h('div', { class: 'ihead' }, h('div', {}, h('h2', {}, 'Insights'), h('div', { class: 'ip' }, where)), tabs, h('button', { class: 'ibtn', 'aria-label': 'Close', onclick: () => close(null) }, icon('x'))), status, body);
    draw();
  });
}

// ---------- spatial view (app/index.html with live data from this server) ----------
async function spatialOpen() {
  let info;
  try { info = (await api('spatial')).info; } catch (e) { return fail(e); }
  const build = async close => {
    close(null);
    toast('Building the spatial view. Only names, sizes and dates are read; possible duplicates are hashed.', { ms: 4000 });
    try { const j = await waitJob((await post('spatial', {})).job); if (j?.state !== 'done') throw new Error(j?.message || 'Building stopped.'); location.href = 'index.html?live=1'; }
    catch (e) { fail(e); }
  };
  dialog((d, close) => d.append(h('h2', {}, 'Spatial view'),
    h('p', {}, info ? `Built ${ago(info.built_at)} from ${info.files.toLocaleString()} files in your locations. Rebuild it to include recent changes.`
      : 'The 3D landscape, knowledge network and reports for all your locations. Building it reads file names, sizes and dates, and hashes only files that could be duplicates. Nothing is changed.'),
    h('div', { class: 'row2' }, h('button', { class: 'btn', onclick: () => close(null) }, 'Cancel'),
      info && h('button', { class: 'btn', onclick: () => build(close) }, icon('refresh'), 'Rebuild'),
      info ? h('button', { class: 'btn primary', onclick: () => { close(null); location.href = 'index.html?live=1'; } }, 'Open')
        : h('button', { class: 'btn primary', onclick: () => build(close) }, 'Build'))));
}
// "Show in explorer" in the spatial view leaves the absolute path here (same tab, never in the URL).
async function revealFromSpatial() {
  let abs = null;
  try { abs = sessionStorage.getItem('atlasspace.reveal'); sessionStorage.removeItem('atlasspace.reveal'); } catch { /* storage blocked */ }
  if (!abs) return;
  try {
    const { root, path } = await api('locate', { abs });
    const st = await api('stat', { root, path });
    if (st.type === 'dir') return go(root, path);
    await go(root, parentOf(path));
    const t = T(), i = visible(t).findIndex(e => e.path === path);
    if (i >= 0) setCursor(i);
  } catch (e) { toast(`Could not show it here: ${e.message}`, { err: true }); }
}

// ---------- command palette ----------
const COMMANDS = () => {
  const t = T(), sel = selected(t);
  return [
    ['New folder', 'folderplus', mkdirDlg, 'Ctrl Shift N'], ['New tab', 'plus', () => newTab(t.root, t.path), 'Ctrl T'], ['Close tab', 'x', () => closeTab(S.active), 'Ctrl W'],
    ['List view', 'list', () => setView('list'), 'Ctrl 1'], ['Grid view', 'grid', () => setView('grid'), 'Ctrl 2'],
    ['Toggle sidebar', 'menu', toggleSide, 'Ctrl B'], ['Toggle inspector', 'info', () => $('#app').classList.toggle('noinsp'), 'Ctrl I'], ['Activity and history', 'activity', () => toggleActivity(true), 'Ctrl J'],
    ['Storage insights', 'bars', () => insights('storage'), 'Ctrl Shift S'], ['Find duplicates', 'copy', () => insights('dups'), 'Ctrl Shift D'],
    ['Undo last operation', 'undo', undoLast, 'Ctrl Z'], ['Refresh', 'refresh', refresh, 'F5'], ['Measure this folder', 'bars', () => { t.sel.clear(); renderInspector().then(() => measure(t.root, t.path)); }, ''],
    [S.favs.some(f => f.root === t.root && f.path === t.path) ? 'Remove from favorites' : 'Add folder to favorites', 'star', toggleFav, ''],
    ['Show hidden items', 'search', () => { t.hidden = !t.hidden; render(); }, ''], ['Search subfolders…', 'search', () => $('#q').focus(), 'Ctrl F'],
    ['Open spatial view', 'layers', spatialOpen, ''],
    ...(sel.length ? [['Copy selection to…', 'copy', () => transferDlg('copy', sel), ''], ['Move selection to…', 'move', () => transferDlg('move', sel), '']] : []),
    ...S.roots.map(r => ['Go to ' + r.name, 'drive', () => go(r.id, ''), '']),
    ...S.favs.map(f => ['Go to ★ ' + (f.path ? baseName(f.path) : rootName(f.root)), 'star', () => go(f.root, f.path), '']),
    ...t.entries.filter(e => e.type === 'dir').slice(0, 200).map(e => ['Open ' + e.name, 'folder', () => go(e.root, e.path), '']),
  ].map(([label, ic, fn, key]) => ({ label, ic, fn, key }));
};
let pal = { list: [], i: 0 };
function openPalette() {
  lastFocus = document.activeElement;
  $('#palette').hidden = false; $('#pq').value = ''; drawPalette(); $('#pq').focus();
}
function closePalette() { $('#palette').hidden = true; lastFocus?.focus?.(); }
function drawPalette() {
  const q = $('#pq').value.toLowerCase().trim();
  const words = q.split(/\s+/).filter(Boolean);
  pal.list = COMMANDS().filter(c => words.every(w => c.label.toLowerCase().includes(w))).slice(0, 40);
  pal.i = Math.min(pal.i, Math.max(0, pal.list.length - 1));
  $('#plist').replaceChildren(...(pal.list.length ? pal.list.map((c, i) => h('li', { role: 'option', 'aria-selected': String(i === pal.i), id: 'pc' + i, onclick: () => runPal(i), onmousemove: () => { if (pal.i !== i) { pal.i = i; drawPalette(); } } },
    icon(c.ic), c.label, c.key && h('span', { class: 'pk' }, c.key))) : [h('li', {}, 'No matching command')]));
  $('#pq').setAttribute('aria-activedescendant', 'pc' + pal.i);
  $('#pc' + pal.i)?.scrollIntoView({ block: 'nearest' });
}
function runPal(i) { const c = pal.list[i]; closePalette(); c?.fn(); }
$('#pq').addEventListener('input', () => { pal.i = 0; drawPalette(); });
$('#pq').addEventListener('keydown', e => {
  if (e.key === 'ArrowDown') { e.preventDefault(); pal.i = Math.min(pal.i + 1, pal.list.length - 1); drawPalette(); }
  else if (e.key === 'ArrowUp') { e.preventDefault(); pal.i = Math.max(pal.i - 1, 0); drawPalette(); }
  else if (e.key === 'Enter') { e.preventDefault(); runPal(pal.i); }
  else if (e.key === 'Escape') { e.preventDefault(); closePalette(); }
});
$('#palette').addEventListener('click', e => { if (e.target.id === 'palette') closePalette(); });

// ---------- toolbar wiring ----------
$('#back').onclick = () => history(-1); $('#fwd').onclick = () => history(1); $('#up').onclick = goUp;
$('#star').onclick = toggleFav; $('#mkdir').onclick = mkdirDlg; $('#newTab').onclick = () => newTab(T().root, T().path);
$('#spatialBtn').onclick = spatialOpen; $('#cmdBtn').onclick = openPalette; $('#insBtn').onclick = () => insights(); $('#actBtn').onclick = () => toggleActivity(); $('#actClose').onclick = () => toggleActivity(false);
$('#sideBtn').onclick = toggleSide; $('#inspBtn').onclick = () => $('#app').classList.toggle('noinsp');
$('#vList').onclick = () => setView('list'); $('#vGrid').onclick = () => setView('grid');
$('#sort').onchange = e => { T().sort = e.target.value; T().dir = 1; render(); };
$('#kind').onchange = e => { T().kind = e.target.value; render(); };
$('#hidden').onchange = e => { T().hidden = e.target.checked; render(); };
$('#q').addEventListener('input', e => { const t = T(); if (t.search) return; t.filter = e.target.value; t.cursor = 0; renderFiles(); renderStatus(); });
$('#q').addEventListener('keydown', async e => {
  const t = T();
  if (e.key === 'Escape') { e.target.value = ''; t.filter = ''; t.search = null; render(); $('#files').focus(); }
  else if (e.key === 'ArrowDown') { e.preventDefault(); $('#files').focus(); setCursor(0); }
  else if (e.key === 'Enter' && e.target.value.trim()) {
    const q = e.target.value.trim();
    t.filter = ''; t.search = { q, results: [], loading: true }; t.sel.clear(); render();
    try { const r = await api('search', { root: t.root, path: t.path, q }); if (t.search?.q === q) { t.search = { q, results: r.results, partial: r.partial }; } }
    catch (x) { t.search = null; fail(x); }
    if (t === T()) render();
  }
});

// resizable panels (pointer and keyboard)
for (const [id, v, sign, min, max] of [['#splitL', '--side', 1, 180, 420], ['#splitR', '--insp', -1, 240, 560]]) {
  const el = $(id), app = $('#app');
  const set = px => { px = Math.max(min, Math.min(max, px)); app.style.setProperty(v, px + 'px'); store.set(v, px); };
  const cur = () => parseFloat(getComputedStyle(app).getPropertyValue(v));
  const saved = store.get(v, null); if (saved) set(saved);
  el.addEventListener('pointerdown', e => {
    const x0 = e.clientX, w0 = cur(); el.setPointerCapture(e.pointerId); el.classList.add('drag');
    const mv = m => set(w0 + sign * (m.clientX - x0));
    el.addEventListener('pointermove', mv);
    el.addEventListener('pointerup', () => { el.removeEventListener('pointermove', mv); el.classList.remove('drag'); }, { once: true });
  });
  el.addEventListener('keydown', e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); set(cur() + (e.key === 'ArrowRight' ? 16 : -16) * sign); } });
}
for (const el of document.querySelectorAll('[data-icon]')) el.prepend(icon(el.dataset.icon));
addEventListener('focus', () => { if (S.tabs.length && !T().loading) load(T(), true); });

// ---------- start ----------
(async function start() {
  try {
    const s = await api('session');
    Object.assign(S, { csrf: s.csrf, roots: s.roots, favs: s.favorites, trash: s.trash });
  } catch (e) {
    $('#files').replaceChildren(stateView('lock', 'Not signed in', 'Open the launch link that the AtlasSpace server printed in its terminal. It signs this browser in for the session.'));
    return;
  }
  const saved = store.get('tabs', null);
  const ok = r => S.roots.some(x => x.id === r.root);
  if (saved?.tabs?.length && saved.tabs.every(ok)) {
    for (const t of saved.tabs) S.tabs.push({ root: t.root, path: t.path, back: [], fwd: [], view: store.get('view', 'list'), sort: 'name', dir: 1, kind: '', hidden: false, filter: '', entries: [], sel: new Set(), cursor: 0, anchor: 0, search: null, loading: false, error: null, limit: 2000 });
    S.active = Math.min(saved.active || 0, S.tabs.length - 1);
    await load(T());
    S.tabs.forEach((t, i) => i !== S.active && load(t));
  } else await newTab();
  $('#files').focus();
  await revealFromSpatial();
  window.__atlasspace = { ready: true };
})();
