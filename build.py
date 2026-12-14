"""Build lingdesign.github.io/work from the main site, plus one landing page per company.

    python3 build.py ../lingdesign.github.io

Reads the main site (case studies, assets, homepage) and writes everything GitHub Pages serves into docs/:
  docs/index.html            /work: the industry-neutral landing page
  docs/<page>/index.html     /work/<page>: one per file in pages/, same layout, its own wording
  docs/goals.html ...        case studies, shared by every landing page

Every text edit must match exactly once, so a change on the main site that would leave an edit with
nowhere to land stops the build instead of publishing a half-edited page.
"""
import html, pathlib, re, shutil, sys

from wording import WORK_EDITS, SIDES_EDITS, WORK_INTRO, CASE_EDITS, NOINDEX
import ogimage

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "docs"
BASE_URL = "https://lingdesign.github.io/work/"
CASE_STUDIES = ["goals.html", "provider.html", "monument.html"]
PROJECTS = {"goals": "p1", "provider": "p2", "monument": "p3"}   # article ids on the landing page


class BuildError(Exception):
    pass


def edit_once(text, old, new, where):
    n = text.count(old)
    if n != 1:
        raise BuildError(f"{where}: expected 1 match, found {n}:\n  {old[:90]}")
    return text.replace(old, new)


# ── pages/<name>.txt ─────────────────────────────────────────────────────────

def parse_page(path):
    """key: value lines, '- ' list items under 'lines:', '#' comments. Straight quotes become curly."""
    page, key = {"lines": [], "edits": [], "case-edits": []}, None
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("- "):
            if key not in ("lines", "edits", "case-edits"):
                raise BuildError(f"{path.name}:{n}: a '- ' item outside 'lines:', 'edits:' or 'case-edits:'")
            page[key].append(curly(line[2:].strip()))
            continue
        if ":" not in line:
            raise BuildError(f"{path.name}:{n}: expected 'key: value'")
        key, value = (s.strip() for s in line.split(":", 1))
        if key not in ("lines", "edits", "case-edits"):
            page[key] = curly(value)
    for need in ["headline", "headline2", "hello", "order"]:
        if not page.get(need):
            raise BuildError(f"{path.name}: missing '{need}'")
    page["order"] = [s.strip() for s in page["order"].split(",")]
    if sorted(page["order"]) != sorted(PROJECTS):
        raise BuildError(f"{path.name}: order must list {', '.join(PROJECTS)} once each")
    return page


def curly(s):
    s = re.sub(r"(?<=\w)'", "’", s)
    s = re.sub(r"'(?=\w)", "‘", s)
    return re.sub(r'"(?=\w)', "“", s).replace('"', "”")


# ── the landing pages ────────────────────────────────────────────────────────

def work_page(main_index):
    t = main_index.read_text()
    for old, new in WORK_EDITS:
        t = edit_once(t, old, new, "work landing page")
    if '<ul class="sides-list">' in t:          # the main site before the intro line
        for old, new in SIDES_EDITS:
            t = edit_once(t, old, new, "work landing page")
    else:
        ANCHORS.update(intro_anchors(t))
        t = fill_intro(t, {k: (focus_html(v, "wording.py") if k == "focus" else v) for k, v in WORK_INTRO.items()}, "work landing page")
    return t


# ── the intro line under the headline (README, "Hero intro line") ─────────────

NOT_HELD = re.compile(r"\b(staff|principal|lead|head|director|manager)\b", re.I)          # titles Ling hasn't held at this level
INTRO_MAX = 150                                                                             # characters, so it stays at two lines on a laptop
SHORT_MAX = 115                                                                             # the phone line: three lines on a phone

ANCHORS = {}   # project id → (attributes, balance icon) of the main site's intro links, so /work's links look and behave the same

def intro_anchors(t):
    """The main intro's project links: <a href="#p1" data-peek="…">words<svg …></svg></a> → {"p1": (' data-peek="…"', '<svg …>')}."""
    m = re.search(r'<p class="hero-sub intro">(.*?)</p>', t, re.S)
    found = {a.group(1): (a.group(2), a.group(3)) for a in re.finditer(r'<a href="#(p\d)"([^>]*)>[^<]*(<svg.*?</svg>)</a>', m.group(1), re.S)} if m else {}
    if m and sorted(found) != sorted(PROJECTS.values()): raise BuildError("main site: the intro should link each project once (#p1, #p2, #p3)")
    return found

def focus_html(text, where):
    """'shaping [onboarding](monument), …' → the intro's focus slot, each link with its project's icon and cover peek."""
    def link(m):
        if m.group(2) not in PROJECTS: raise BuildError(f"{where}: focus link '{m.group(2)}' must be one of {', '.join(PROJECTS)}")
        pid = PROJECTS[m.group(2)]; attrs, svg = ANCHORS[pid]
        return f'<a href="#{pid}"{attrs}>{m.group(1)}{svg}</a>'
    return " " + re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, html.escape(text.strip().rstrip("."), quote=False))

def fill_intro(t, slots, where):
    slots = dict(slots); auto = slots.pop("_short_auto", False)
    """Swap the text of each <span data-slot="..."> (title, field and focus in the intro line; place in the home page's top bar).
    An empty value empties the slot: its space or comma goes too, and an empty place hides the pin with it."""
    for key, value in slots.items():
        t, n = re.subn(rf'<span data-slot="{key}">.*?</span>', (lambda m, v=value: f'<span data-slot="{key}">{v}</span>'), t, count=1, flags=re.S)
        if n != 1 and key != "focus-short": raise BuildError(f"{where}: intro slot '{key}' not found")   # focus-short: only once the main site has it
    m = re.search(r'<p class="hero-sub intro">(.*?)</p>', t, re.S)
    full = re.sub(r'<span data-slot="focus-short">.*?</span>', "", m.group(1), flags=re.S)
    short = re.sub(r'<span data-slot="focus">.*?</span>', "", m.group(1), flags=re.S)
    for name, part, cap in (("intro line", full, INTRO_MAX),) + (() if auto else (("phone intro line", short, SHORT_MAX),)):
        text = " ".join(re.sub(r"<[^>]+>", "", re.sub(r"<svg.*?</svg>", "", part, flags=re.S)).split())
        if len(text) > cap: raise BuildError(f"{where}: {name} is {len(text)} characters, keep it under {cap}:\n  {text}")
    return t

def intro_slots(page, where):
    """title / field / place / focus from pages/<name>.txt, as HTML for fill_intro. Missing keys keep /work's defaults."""
    esc = lambda s: html.escape(s, quote=False)
    none = lambda v: v.strip().lower() in ("none", "-", "")
    slots = {}
    if "title" in page:
        if NOT_HELD.search(page["title"]): raise BuildError(f"{where}: title '{page['title']}' claims a level Ling hasn't held; use 'Product designer'")
        slots["title"] = esc(page["title"])
    if "field" in page:
        slots["field"] = "" if none(page["field"]) else " " + esc(page["field"])
    if page.get("location", "").strip().lower() == "hide":
        slots["place"] = ""
    if "place" in page:
        slots["place"] = "" if none(page["place"]) else esc(page["place"])
    if "focus" in page:
        slots["focus"] = focus_html(page["focus"], where)
    if "focus-short" in page:   # phones: plain words, no links; without it phones show the focus line's words
        slots["focus-short"] = "" if none(page["focus-short"]) else " " + html.escape(page["focus-short"].strip().rstrip("."), quote=False)
    elif "focus" in page:
        slots["_short_auto"] = True   # no phone line written: phones show the focus words, and only the desktop length rule applies
        slots["focus-short"] = re.sub(r"<[^>]+>", "", re.sub(r"<svg.*?</svg>", "", slots["focus"], flags=re.S))
    return slots


def fit_headline(page_html, where, width="7.2em"):
    """A long headline gets a smaller size, so it stays at three lines on a laptop instead of four."""
    m = re.search(r'<h1 class="headline" id="hero-h">(.*?)</h1>', page_html, re.S)
    if not m: raise BuildError(f"{where}: headline not found")
    chars = len(" ".join(re.sub(r"<[^>]+>", "", m.group(1)).split()))
    if chars <= LONG_HEADLINE: return page_html
    t = edit_once(page_html, '<h1 class="headline" id="hero-h">',
                  f'<h1 class="headline" id="hero-h" style="font-size:min(calc(var(--fs-display) * {HEADLINE_SCALE}), {HEADLINE_VW}vw);max-width:{width}">', where)
    # each half of the headline starts on its own line, so it breaks at the comma rather than mid-phrase
    return edit_once(t, '<span class="lead">', '<span class="lead" style="display:block">', where)

LONG_HEADLINE, HEADLINE_SCALE, HEADLINE_VW = 40, 0.8, 9.6


def swap_words(t, rules):
    """Swap words a company doesn't use (e.g. "patient > member") in what people read: text, alt text, labels, page
    descriptions. Never in file names, links, classes, scripts or styles. Keeps capitals and a plural "s"."""
    for rule in [r for r in rules.split(";") if ">" in r]:
        old, new = [w.strip() for w in rule.split(">", 1)]
        pat = re.compile(r"\b" + re.escape(old) + r"(s?)\b", re.I)
        def word(m, new=new):
            out = new + m.group(1)
            return out[0].upper() + out[1:] if m.group(0)[0].isupper() else out
        readable = re.compile(r'((?:alt|title|aria-label|placeholder)="|<meta (?:name|property)="(?:description|og:description|og:title|og:image:alt|twitter:[a-z:]+)" content=")([^"]*)')
        def tag(m):
            return readable.sub(lambda a: a.group(1) + pat.sub(word, a.group(2)), m.group(0))
        parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<[^>]*>)", t, flags=re.S | re.I)
        t = "".join(pat.sub(word, x) if i % 2 == 0 else (x if x[:7].lower() in ("<script", "<style>", "<style ") else tag(re.match(r".*", x, re.S)))
                    for i, x in enumerate(parts))
    return t


def header_role(t, page, where):
    """Optional: a different role in the header and no location (e.g. "location: hide", "role: …", "role-short: …")."""
    esc = lambda s: html.escape(s, quote=False)
    if page.get("location", "").strip().lower() == "hide":
        role = page.get("role", "Senior product designer")
        t = edit_once(t, "Senior product designer, based in New York</span>", esc(role) + "</span>", f"{where}: location (header)")
        if page.get("role-short"):
            t = edit_once(t, '<span class="role-short" aria-hidden="true">Sr. product designer', '<span class="role-short" aria-hidden="true">' + esc(page["role-short"]), f"{where}: short role")
        t = re.sub(r'<span class="loc"><svg class="pin".*?</svg>NYC</span>', '', t, count=1, flags=re.S)
        t = t.replace("senior product designer in New York.", "senior product designer.").replace("Senior product designer, based in New York.", "Senior product designer.")
    return t


CARD_TITLE = "Ling-Hsuan Wang Portfolio"


def link_card(t, line, where):
    """What a link card shows: the same title on every page, then one line. Set in every tag an app may read (page
    title, og:, twitter:, description), plus a first heading that only screen readers and link cards see, since some
    apps skip the tags and take the page's first heading."""
    line = html.escape(line.rstrip("."), quote=True)
    t = re.sub(r"<title>[^<]*</title>", f"<title>{CARD_TITLE}</title>", t, count=1)
    for name, value in (("og:title", CARD_TITLE), ("og:description", line)):
        t = re.sub(rf'<meta property="{name}" content="[^"]*">', f'<meta property="{name}" content="{value}">', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{line}">', t, count=1)
    t = re.sub(r'<meta name="twitter:(?:title|description)" content="[^"]*">\n?', "", t)
    t = edit_once(t, f'<meta property="og:title" content="{CARD_TITLE}">',
                  f'<meta property="og:title" content="{CARD_TITLE}">\n<meta name="twitter:title" content="{CARD_TITLE}">\n<meta name="twitter:description" content="{line}">', f"{where}: card tags")
    t = re.sub(r'<h1 class="card-title"[^>]*>[^<]*</h1>', "", t)
    t = edit_once(t, '<h1 class="headline"', f'<h1 class="card-title" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap">{CARD_TITLE}</h1><h1 class="headline"', f"{where}: card heading")
    return t


def company_page(work_html, slug, page):
    t, where = work_html, f"pages/{slug}.txt"
    esc = lambda s: html.escape(s, quote=False)
    attr = lambda s: html.escape(s, quote=True)

    # headline. Words joined by a non-breaking space in pages/*.txt stay on one line, with a normal space between them
    keep = lambda s: re.sub(r"(\S+(?:\u00a0\S+)+)", lambda m: '<span style="white-space:nowrap">' + m.group(1).replace("\u00a0", " ") + "</span>", esc(s))
    t, n = re.subn(r'<span class="lead">[^<]*</span> <span class="rest">[^<]*</span>',
                   lambda m: f'<span class="lead">{keep(page["headline"])}</span> <span class="rest">{keep(page["headline2"])}</span>', t)
    if n != 1: raise BuildError(f"{where}: headline not found")

    # under the headline: the intro line (its slots), or on the older main site the rotating lines
    if '<p class="hero-sub intro">' in t:
        if page["lines"] and not page.get("focus"):
            print(f"  note: {where} still has 'lines:', which the intro line doesn't use; give it title/field/place/focus (README)")
        if page.get("focus") and "focus-short" not in page:
            print(f"  note: {where} has no 'focus-short:', so phones show the full focus line; add one (README)")
        t = fill_intro(t, intro_slots(page, where), where)
    else:
        if not page["lines"]: raise BuildError(f"{where}: missing 'lines'")
        items = "\n".join(f'          <li class="side{" on" if i == 0 else ""}">{esc(s)}</li>' for i, s in enumerate(page["lines"]))
        t, n = re.subn(r'(<ul class="sides-list">\n).*?(\n\s*</ul>)', lambda m: m.group(1) + items + m.group(2), t, flags=re.S)
        if n != 1: raise BuildError(f"{where}: rotating lines not found")

    # the bio's first paragraph
    t, n = re.subn(r'(<div class="pre-copy">\s*<p class="pre-text">)[^<]*(</p>)',
                   lambda m: m.group(1) + esc(page["hello"]) + m.group(2), t)
    if n != 1: raise BuildError(f"{where}: bio not found")

    t = header_role(t, page, where)
    # optional: this company's own wording for lines of the shared page ("- old >> new"); the build stops if the
    # old wording is gone from the main site, so a change there never slips past unseen
    for e in page["edits"]:
        if " >> " not in e:
            raise BuildError(f"{where}: an edit needs 'old >> new'")
        old, new = e.split(" >> ", 1)
        t = edit_once(t, old, new, f"{where}: edit")
    t = swap_words(t, page.get("swap", ""))
    # optional footer line, in place of the one every /work page shares
    if page.get("footer"):
        t = edit_once(t, "I’m looking for my next Staff or Senior role on a team building products people rely on. Always happy to talk about product, design, and creative practice.",
                      esc(page["footer"]), f"{where}: footer")

    # project one-liners, then project order
    for name, pid in PROJECTS.items():
        if page.get(name):
            t, n = re.subn(rf'(aria-labelledby="{pid}">.*?<p class="thesis">)[^<]*(</p>)',
                           lambda m: m.group(1) + esc(page[name]) + m.group(2), t, count=1, flags=re.S)
            if n != 1: raise BuildError(f"{where}: one-liner for {name} not found")
    blocks = {pid: re.search(rf'      <article class="project grid" aria-labelledby="{pid}">.*?</article>\n', t, re.S)
              for pid in PROJECTS.values()}
    if not all(blocks.values()): raise BuildError(f"{where}: project blocks not found")
    first = min(b.start() for b in blocks.values()); last = max(b.end() for b in blocks.values())
    t = t[:first] + "".join(blocks[PROJECTS[name]].group(0) for name in page["order"]) + t[last:]

    # link preview
    title = f'{page["headline"]} {page["headline2"]}'
    t = edit_once(t, '<meta property="og:url" content="https://lingdesign.github.io/work/">',
                  f'<meta property="og:url" content="{BASE_URL}{slug}/">', where)
    t = edit_once(t, '<meta property="og:image" content="https://lingdesign.github.io/work/assets/og.jpg">',
                  f'<meta property="og:image" content="{BASE_URL}{slug}/og.jpg">', where)
    # link card text (README: Link preview): the same title everywhere; the line under it is her title and city,
    # her title and industry where the role isn't in New York, or else this page's headline
    if page.get("place", "").strip().lower() not in ("none", "") or page.get("location", "").strip().lower() == "hide":
        line = ("Senior Product Designer in consumer healthcare" if "health" in page.get("field", "").lower()
                else title.replace("\u00a0", " "))
    else:
        line = "Senior Product Designer based in New York"
    t = link_card(t, line, where)
    t = re.sub(r'<meta property="og:image:alt" content="[^"]*">',
               f'<meta property="og:image:alt" content="“{attr(title)}” Ling-Hsuan Wang, senior product designer, beside three screens from the Fay Goals redesign.">', t, count=1)

    # this page lives one folder down: point its own files back up to /work
    t = re.sub(r'''((?:src|href|poster|data-peek)=["'])(?=assets/|(?:goals|provider|monument|sculpture|index)\.html)''', r"\1../", t)
    t = re.sub(r'url\((["\']?)(?=assets/)', r"url(\1../", t)
    # justified text (main site DESIGN.md): this page lives one folder down, so load the script from ../
    t = t.replace("from './assets/justify.js'", "from '../assets/justify.js'", 1)
    # company intros are tailored and often shorter: let the intro pull its right edge in further when a line runs loose
    t = t.replace('<div class="pre" data-pull="24">', '<div class="pre" data-pull="56">', 1)
    return t, title


def add_letter(page_html, src, slug):
    """Inject the cover letter for one company page: styles in the head, the letter after <body>, script at the end."""
    import letter
    try:
        data = letter.parse(src, curly)
    except ValueError as e:
        raise BuildError(str(e))
    markup, css, js = letter.render(data)
    # the site leaves out the optional <head> and <body> tags, so the letter goes at the end of the page
    return page_html.rstrip() + "\n" + css + markup + js


def main(main_dir):
    main_dir = pathlib.Path(main_dir).resolve()
    if not (main_dir / "index.html").exists():
        raise BuildError(f"main site not found at {main_dir}")

    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(main_dir / "assets", OUT / "assets")
    # review copies of proposed main-site changes, unlinked and noindex (preview/make_goals.py)
    if (ROOT / "preview" / "make_goals.py").exists():
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "preview" / "make_goals.py"), str(main_dir), str(OUT / "preview")], check=True, stdout=subprocess.DEVNULL)
    for f in CASE_STUDIES + ["sculpture.html", ".nojekyll"]:
        shutil.copy2(main_dir / f, OUT / f)

    for f in CASE_STUDIES:
        p = OUT / f
        t = p.read_text()
        t = edit_once(t, "</title>", "</title>\n" + NOINDEX, f)
        for old, new in CASE_EDITS:
            t = edit_once(t, old, new, f)
        p.write_text(t)

    work_html = work_page(main_dir / "index.html")
    (OUT / "index.html").write_text(fit_headline(link_card(work_html, "Senior Product Designer based in New York", "index.html"), "index.html"))
    images = [(OUT / "assets" / "og.jpg", "Designing products people trust, from onboarding to daily habit.")]

    for src in sorted(p for p in (ROOT / "pages").glob("*.txt") if not p.name.endswith(".letter.txt")):
        slug = src.stem
        page = parse_page(src)
        out_html, title = company_page(work_html, slug, page)
        letter_src = ROOT / "pages" / f"{slug}.letter.txt"
        if letter_src.exists():
            out_html = add_letter(out_html, letter_src, slug)
        (OUT / slug).mkdir()
        if page.get("swap") or page["case-edits"] or page.get("location", "").strip().lower() == "hide":
            # this company gets its own copies of the case studies, with its words, one folder down
            for f in CASE_STUDIES:
                c = swap_words(header_role((OUT / f).read_text(), page, f"{slug}/{f}"), page.get("swap", ""))
                c = re.sub(r"""((?:src|href|poster)=["'])(?=assets/|sculpture\.html)""", r"\1../", c)
                c = re.sub(r'url\((["\']?)(?=assets/)', r"url(\1../", c)
                c = re.sub(r'href="index\.html', 'href="./', c)
                # justified text: load the script from one folder up, as on the company landing pages
                c = c.replace("from './assets/justify.js'", "from '../assets/justify.js'", 1)
                # labels drawn by a script (e.g. the Goals flow: "Patient", "Patient app") get the company's words too:
                # swap inside the script's quoted strings only, and serve that copy from the company's folder
                for js in sorted(set(re.findall(r'<script src="\.\./(assets/[^"]+\.js)"', c))):
                    code = (OUT / js).read_text()
                    swapped = re.sub(r'"(?:[^"\\\n]|\\.)*"', lambda m: swap_words(m.group(0), page.get("swap", "")) if not m.group(0).startswith('"data:') else m.group(0), code)
                    if swapped != code:
                        name = js.replace("assets/", "").replace("/", "-")
                        (OUT / slug / name).write_text(swapped)
                        c = c.replace(f'<script src="../{js}"', f'<script src="{name}"')
                # this company's own wording or styles for a case study ("- goals.html: old >> new"); stops if the old is gone
                for e in page["case-edits"]:
                    target, _, rule = e.partition(": ")
                    if target.strip() != f:
                        continue
                    if " >> " not in rule:
                        raise BuildError(f"pages/{slug}.txt: a case edit needs 'file.html: old >> new'")
                    old_t, new_t = rule.split(" >> ", 1)
                    c = edit_once(c, old_t, new_t, f"{slug}/{f}: case edit")
                (OUT / slug / f).write_text(c)
            out_html = re.sub(r'href="\.\./(' + "|".join(re.escape(f) for f in CASE_STUDIES) + ')', r'href="\1', out_html)
        (OUT / slug / "index.html").write_text(fit_headline(out_html, f"pages/{slug}.txt", page.get("headline-width", "7.2em")))
        # a headline whose first part ends in a comma breaks there in the preview too, as on the page
        images.append((OUT / slug / "og.jpg", page["headline"] + "\n" + page["headline2"] if page["headline"].rstrip().endswith(",") else title))
        print(f"  /work/{slug}/")

    ogimage.render(images)
    print(f"built {OUT}")


if __name__ == "__main__":
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "../lingdesign.github.io")
    except BuildError as e:
        sys.exit(f"build stopped: {e}")
