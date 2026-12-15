// Justified case study text, set with fast-justify (Knuth–Plass line breaking, the way TeX sets a book page).
// A progressive enhancement: the page is complete without it. If the library does not load, the font is not
// ready, a column is too narrow or anything fails, the paragraph keeps its original ragged text.
//
// How a paragraph is set: the plain text is kept aside; the library picks the line breaks for the column width;
// each line becomes an inline <span class="jl"> with its own word-spacing (and a hair of letter-spacing), joined by
// a normal space. Words are never broken across lines: no hyphenation, and a word that has its own hyphen
// ("insurance-covered") stays whole (Ling, Dec 14: "hyphens make it hard to read"). Both TLDR and Dive in
// are set upfront, so the switch's crossfade measures final heights. A resize re-sets the column; a font that finishes loading late re-sets all.
//
// Limits (Ling, Dec 14: a squeezed line reads as crowded): word gaps never go under 80% of a normal space, letters
// move at most 0.5px either way, and no line, the last one included, runs past the column. The final sub-pixel correction
// keeps to the same 80% floor: a line within 1px of the edge stops at the limit, a line further off goes back to ragged. If the best breaks break a
// limit, the paragraph is tried with one more line; if that fails too, it stays ragged. Gaps never open past the ceiling
// (150% for intro-size text, 170% for summary-size text, see CEIL); a gap over 150% still counts as loose. A block marked data-pull="N" (the homepage intro and summaries) may pull its right edge
// in by up to N px, to the widest width where none of its paragraphs has a loose line; all its paragraphs share it.
// If no width within N px keeps every line under the ceiling, it may pull in further (EXTEND), just far enough.
import { prepare, addKerning, breakLines, getLineText } from './vendor/fast-justify/index.js';

const state = {
  selector: '.cs-body > p',
  mode: 'wide',          // 'off' | 'wide' (columns at least minWidth) | 'all'
  minWidth: 520,         // px of column: phones (about 350–390px) stay ragged
  hang: true,            // closing punctuation and opening quotes hang a little into the margins
};
const RULE = { shrink: 0.2, letterSpacing: 0.5 };   // see Limits above
const LOOSE = 0.5;                                  // a gap over 150% of a space counts as loose
// Ceiling (Ling, Dec 14: "intro ceiling 150%, summary ceiling 170%", scaled by text size): no word gap opens past it.
// Small text can take wider gaps than large text: 170% at 15.6px and below, 150% at 19.2px and above, in between on a straight line.
const CEIL = { small: [15.6, 0.7], large: [19.2, 0.5] };
const ceilFor = px => { const [a, ca] = CEIL.small, [b, cb] = CEIL.large; return px <= a ? ca : px >= b ? cb : ca + (cb - ca) * (px - a) / (b - a); };
const EXTEND = 0.2;   // a block may pull in past its data-pull, up to a fifth of its column, only as far as the ceiling needs

const ORIG = new WeakMap();   // p → its original text
const SET = new WeakMap();    // p → { key, w, lines, fixed }
const PREP = new Map();       // font | text → prepared paragraph
const seen = new Set();       // every paragraph we have touched, to re-set or restore

const ctx = document.createElement('canvas').getContext('2d');
let ctxFont = '';
const measureFor = (font, ls) => s => { if (ctxFont !== font) { ctx.font = font; ctxFont = font; } return ctx.measureText(s).width + s.length * ls; };

const fontOf = cs => `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
const baseLs = cs => { const v = parseFloat(cs.letterSpacing); return Number.isFinite(v) ? v : 0; };

// the column width a paragraph is set to, also while it is hidden (the other depth of TLDR / Dive in)
const widthOf = p => {
  if (p.offsetParent) return p.clientWidth;
  const host = p.parentElement, box = host && host.parentElement;
  if (!box || !box.offsetParent) return 0;
  const max = parseFloat(getComputedStyle(host).maxWidth);
  return Math.min(box.clientWidth, Number.isFinite(max) ? max : Infinity);
};

const restore = p => {
  if (!ORIG.has(p)) return;
  if (SET.has(p)) { p.textContent = ORIG.get(p); p.classList.remove('jx'); p.style.maxWidth = ''; }
  SET.delete(p);
};

// a word with its own hyphen becomes an unbreakable run, so no line ends inside it
const runsOf = t => {
  const out = [];
  let i = 0;
  for (const x of t.matchAll(/\S*[\p{L}\p{N}][-\u2010][\p{L}\p{N}]\S*/gu)) {
    if (x.index > i) out.push({ text: t.slice(i, x.index) });
    out.push({ text: x[0], kind: 'unbreakable' });
    i = x.index + x[0].length;
  }
  if (i < t.length) out.push({ text: t.slice(i) });
  return out;
};

const prepared = (text, font, ls) => {
  const key = `${font}|${ls}|${text}`;
  let pr = PREP.get(key);
  if (!pr) {
    const m = measureFor(font, ls);
    pr = { pr: addKerning(prepare(runsOf(text), m), m), sp: m(' ') };
    PREP.set(key, pr);
  }
  return [pr, key];
};

// lines within the limits, or null
const fits = (L, w, sp, cap) => L.every(l => l.endOffset === undefined && l.residual > -0.01
  && l.wordSpacing >= -RULE.shrink * sp - 1e-6 && (l.isLast || l.wordSpacing <= cap * sp + 1e-6) && !(l.isLast && l.naturalWidth > w + l.endHang + 0.5));
const solve = (pr, sp, w, bo, cap) => {
  bo = { ...bo, stretch: Math.min(bo.stretch ?? 0.6, cap) };   // tell the line breaker where the ceiling is, so it looks for breaks under it
  const L = breakLines(pr, w, bo).lines;
  if (fits(L, w, sp, cap)) return L;
  try { const L2 = breakLines(pr, w, { ...bo, lineCount: L.length + 1 }).lines; if (fits(L2, w, sp, cap)) return L2; } catch (e) { /* no such setting */ }
  return null;
};
const worstGap = (L, sp) => L.reduce((m, l) => l.isLast ? m : Math.max(m, l.wordSpacing / sp), 0);

const render = (p, pr, lines, base) => {
  const f = document.createDocumentFragment();
  lines.forEach((ln, i) => {
    const s = document.createElement('span');
    s.className = 'jl';
    s.textContent = getLineText(pr, ln);
    if (!ln.isLast) {
      if (ln.wordSpacing) s.style.wordSpacing = ln.wordSpacing.toFixed(3) + 'px';
      if (ln.letterSpacing) s.style.letterSpacing = (base + ln.letterSpacing).toFixed(3) + 'px';
    }
    if (ln.startHang) s.style.marginLeft = (-ln.startHang).toFixed(3) + 'px';
    f.append(s);
    if (i < lines.length - 1) f.append(' ');
  });
  p.replaceChildren(f);
  p.classList.add('jx');
};

const textOf = p => ORIG.get(p).replace(/[ \t\n\r\f]+/g, ' ').trim();
const options = () => {
  const bo = { ...RULE, ...(state.hang ? {} : { hangPunctuation: 0, hangQuotes: 0 }) };
  if (state.letterSpacing !== undefined) bo.letterSpacing = Math.min(state.letterSpacing, RULE.letterSpacing);
  return bo;
};
const isOn = w => w > 0 && (state.mode === 'all' || (state.mode === 'wide' && w >= state.minWidth));
const own = p => {
  if (!ORIG.has(p)) {
    if (p.children.length) return false;    // only plain-text paragraphs
    ORIG.set(p, p.textContent);
  }
  seen.add(p);
  return true;
};
const specOf = p => {
  const cs = getComputedStyle(p), base = baseLs(cs);
  const [{ pr, sp }, key] = prepared(textOf(p), fontOf(cs), base);
  return { p, pr, sp, base, key, cap: ceilFor(parseFloat(cs.fontSize)) };
};

const setOne = p => {
  if (!own(p)) return;
  const w = Math.floor(widthOf(p) * 100) / 100;
  if (!isOn(w)) { if (state.mode === 'off' || w > 0) restore(p); return; }   // w = 0: not laid out, leave as is
  const g = specOf(p), k = `${g.key}|${state.hang ? 1 : 0}`, cur = SET.get(p);
  if (cur && cur.key === k && cur.w === w) return;
  const lines = solve(g.pr, g.sp, w, options(), g.cap);
  if (!lines) { restore(p); return; }
  render(p, g.pr, lines, g.base);
  SET.set(p, { key: k, w, col: w, lines, sp: g.sp, cap: g.cap, fixed: false });
};

// a block that may pull its right edge in: all its paragraphs share the widest width with no loose line
const contentWidth = el => { const cs = getComputedStyle(el); return el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight); };
const setBlock = (host, ps, pull) => {
  ps = ps.filter(own);
  if (!ps.length) return;
  // the column is the narrowest paragraph's own width with no pull-in applied (a paragraph may have a max-width of its own)
  const prev = ps.map(p => p.style.maxWidth);
  ps.forEach(p => { p.style.maxWidth = ''; });
  const col = host.offsetParent ? Math.floor(Math.min(...ps.map(p => p.clientWidth || contentWidth(host))) * 100) / 100 : 0;
  ps.forEach((p, i) => { p.style.maxWidth = prev[i]; });
  if (!isOn(col)) { if (state.mode === 'off' || col > 0) ps.forEach(restore); return; }
  const specs = ps.map(specOf), bo = options();
  const k = `${specs.map(g => g.key).join('||')}|${state.hang ? 1 : 0}|${pull}|${EXTEND}`;
  if (ps.every(p => { const c = SET.get(p); return c && c.key === k && c.col === col; })) return;
  let best = null;
  // within data-pull: the widest width with no loose line, else the least loose; past it (EXTEND), only as far as the ceiling needs
  const reach = Math.max(pull, Math.floor(col * EXTEND));
  for (let d = 0; d <= reach; d++) {
    if (d > pull && best) break;
    const w = Math.floor(col) - d, sets = [];
    let worst = 0;
    for (const g of specs) { const L = solve(g.pr, g.sp, w, bo, g.cap); if (!L) { worst = Infinity; break; } sets.push(L); worst = Math.max(worst, worstGap(L, g.sp)); }
    if (worst === Infinity) continue;
    if (!best || worst < best.worst) best = { w, sets, worst };
    if (worst <= LOOSE) break;
  }
  if (!best) { ps.forEach(restore); return; }
  specs.forEach((g, i) => {
    render(g.p, g.pr, best.sets[i], g.base);
    g.p.style.maxWidth = best.w + 'px';
    SET.set(g.p, { key: k, w: best.w, col, lines: best.sets[i], sp: g.sp, cap: g.cap, fixed: false });
  });
};

// Canvas and the page can differ by a fraction of a pixel per line. On paragraphs that are showing, read where each
// line really ends, then nudge its word spacing so the right edge lands exactly. If a line wrapped or ran far over,
// put the paragraph back to ragged text.
const correct = () => {
  const jobs = [];
  for (const p of seen) {
    const st = SET.get(p);
    if (!st || st.fixed || !p.isConnected || !p.offsetParent) continue;
    const left = p.getBoundingClientRect().left, spans = p.querySelectorAll('.jl');
    if (spans.length !== st.lines.length) { jobs.push({ p, bad: true }); continue; }
    const rows = [];
    let bad = false, prevTop = -Infinity;
    spans.forEach((s, i) => {
      const rs = s.getClientRects(), r = rs[0];
      if (rs.length !== 1 || r.top <= prevTop + 1) bad = true;
      prevTop = r ? r.top : prevTop;
      const ln = st.lines[i];
      if (r && !ln.isLast) rows.push({ s, ln, delta: left + st.w + ln.endHang - r.right });
      if (r && ln.isLast && r.right > left + st.w + ln.endHang + 1) bad = true;   // the last line runs past the column
    });
    jobs.push({ p, st, rows, bad });
  }
  for (const j of jobs) {
    if (j.bad) { restore(j.p); continue; }
    for (const { s, ln, delta } of j.rows) {
      if (Math.abs(delta) > j.st.w * 0.06) { restore(j.p); break; }
      const gaps = (s.textContent.match(/ /g) || []).length;
      if (!gaps || Math.abs(delta) <= 0.2) continue;
      const ws = ln.wordSpacing + delta / gaps;
      const floor = -RULE.shrink * j.st.sp;   // gaps never go under 80%, the correction included
      if (ws < floor && (floor - ws) * gaps > 1) { restore(j.p); break; }   // reaching the edge would squeeze past the limit
      const ceil = j.st.cap * j.st.sp;   // nor over the ceiling
      if (ws > ceil && (ws - ceil) * gaps > 1) { restore(j.p); break; }
      s.style.wordSpacing = Math.min(Math.max(ws, floor), ceil).toFixed(3) + 'px';   // within 1px of the edge: stop at the limit, a hair short
    }
    if (SET.has(j.p)) j.st.fixed = true;
  }
};

let running = false, again = false, queued = false;
const run = async () => {
  if (running) { again = true; return; }
  running = true;
  try {
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    const blocks = new Map();
    for (const p of document.querySelectorAll(state.selector)) {
      const host = p.parentElement && p.parentElement.closest('[data-pull]'), pull = host ? parseInt(host.dataset.pull, 10) : NaN;   // the nearest wrapper that allows a pull-in
      if (pull > 0) { if (!blocks.has(host)) blocks.set(host, []); blocks.get(host).push(p); continue; }
      try { setOne(p); } catch (e) { restore(p); }
    }
    for (const [host, ps] of blocks) { try { setBlock(host, ps, parseInt(host.dataset.pull, 10)); } catch (e) { ps.forEach(restore); } }
    for (const p of seen) if (!p.isConnected) seen.delete(p);
    try { correct(); } catch (e) { /* the set text stays; only the fine nudge is skipped */ }
    document.documentElement.dataset.justify = state.mode;
  } finally {
    running = false;
    if (again) { again = false; schedule(); }
  }
};
const schedule = () => { if (queued) return; queued = true; requestAnimationFrame(() => { queued = false; run(); }); };

export const configure = opts => { Object.assign(state, opts); schedule(); };
export const settings = () => ({ ...state });

export const start = opts => {
  Object.assign(state, opts || {});
  if (!('ResizeObserver' in window)) return;
  const widths = new WeakMap();
  const ro = new ResizeObserver(es => {
    let changed = false;
    for (const e of es) { const w = Math.round(e.contentRect.width); if (widths.get(e.target) !== w) { widths.set(e.target, w); changed = true; } }
    if (changed) schedule();
  });
  const boxes = new Set([...document.querySelectorAll(state.selector)].map(p => p.parentElement && p.parentElement.parentElement).filter(Boolean));
  boxes.forEach(b => ro.observe(b));
  // a font that arrives late changes every width: start over
  if (document.fonts) document.fonts.addEventListener('loadingdone', () => { PREP.clear(); for (const p of seen) { const s = SET.get(p); if (s) s.key = ''; } schedule(); });
  // TLDR ⇄ Dive in shows paragraphs that were set while hidden: give them their fine nudge once they show
  new MutationObserver(() => requestAnimationFrame(() => { try { correct(); } catch (e) {} }))
    .observe(document.documentElement, { attributes: true, attributeFilter: ['data-depth'] });
  schedule();
};
