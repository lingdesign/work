"""Rule checks from each company's brief (pages/<slug>.brief.md).

avoid:            words that may not appear in what people read (text, alt text, labels, page descriptions) on the
                  landing page or any page it links to. A hit stops the build.
avoid-in-images:  the same kind of words, read from the screenshots on those pages. A hit is a warning: the build
                  can't reword an image, so Ling decides.
"""
import hashlib, html, json, pathlib, re, subprocess


def readable(page):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.S | re.I)
    s = re.sub(r'(?:alt|title|aria-label|placeholder)="([^"]*)"', lambda m: " " + m.group(1) + " ", s)
    s = re.sub(r'<meta (?:name|property)="(?:description|og:[a-z:]+|twitter:[a-z:]+)" content="([^"]*)"',
               lambda m: " " + m.group(1) + " ", s)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)))


def words(brief, key):
    m = re.search(rf"^{re.escape(key)}:[ \t]*(.*)$", brief, re.M)
    return [w.strip() for w in (m.group(1) if m else "").split(",") if w.strip()]


def ocr(img, cache):
    key = hashlib.sha1(img.read_bytes()).hexdigest()
    if key not in cache:
        try:
            r = subprocess.run(["tesseract", str(img), "-", "--psm", "11"], capture_output=True, text=True, timeout=30)
            cache[key] = r.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return ""
    return cache[key]


def run(root):
    root = pathlib.Path(root).resolve()
    docs, cache_file = root / "docs", root / ".ocr-cache.json"
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    problems, warnings = [], []
    for brief_file in sorted((root / "pages").glob("*.brief.md")):
        slug, brief = brief_file.name.split(".")[0], brief_file.read_text()
        avoid, avoid_img = words(brief, "avoid"), words(brief, "avoid-in-images")
        if not (avoid or avoid_img):
            continue
        home = docs / slug / "index.html"
        pages = {home} | {(home.parent / h).resolve() for h in re.findall(r'href="([^"#:]+\.html)"', home.read_text())}
        for page in sorted(pages):
            name, src = page.relative_to(docs), page.read_text()
            text = readable(src)
            for w in avoid:
                for m in re.finditer(rf"(?i)(?<![\w-]){re.escape(w)}(?![\w-])", text):
                    problems.append(f'{slug}: {name} says "{m.group(0)}": …{text[max(0, m.start() - 50):m.end() + 30].strip()}…')
            # labels a script draws on the page (quoted strings in the page's own scripts)
            for rel in sorted(set(re.findall(r'<script[^>]*\bsrc="([^":]+\.js)"', src))):
                js = (page.parent / rel).resolve()
                if not js.exists():
                    continue
                for q in re.findall(r'"(?:[^"\\\n]|\\.)*"', js.read_text()):
                    if q.startswith('"data:'):
                        continue
                    for w in avoid:
                        if re.search(rf"(?i)(?<![\w-]){re.escape(w)}(?![\w-])", q):
                            problems.append(f"{slug}: {name} draws {q[:60]} from the script {js.name}")
            for rel in sorted(set(re.findall(r'<img[^>]*\bsrc="([^"]+)"', src))) if avoid_img else []:
                img = (page.parent / rel).resolve()
                if not img.exists() or img.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
                    continue
                seen = ocr(img, cache)
                for w in avoid_img:
                    if re.search(rf"(?i)\b{re.escape(w)}\b", seen):
                        warnings.append(f'{slug}: {name} shows "{w}" inside the image {img.name}')
    cache_file.write_text(json.dumps(cache))
    return problems, sorted(set(warnings))
