"""Builds a review copy of the main site's Goals case study with two proposed changes,
laid out like the deck: (05) one large stage you step through, (07) reviews beside the reused pattern.
Usage: python3 make.py <main-site-dir> <out-dir>"""
import re, shutil, sys, pathlib

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
here = pathlib.Path(__file__).resolve().parent
OWN = ["research-journey.webp", "goals-loop.webp", "lightdark.webp", "fb1.webp", "fb2.webp", "fb3.webp", "profile-full.webp", "appstore.png", "googleplay.png"]
for n in OWN:
    shutil.copy2(here / n, out / n)

# a local draft of the page, when there is one, stands in for the live page
s = ((here / "goals-src.html") if (here / "goals-src.html").exists() else (src / "goals.html")).read_text()

# 05: one stage, a step at a time, as in the deck
steps = [
    ("Light and dark", "lightdark.webp", "Specced on our color tokens, so one animation works in both"),
    ("Feedback 1", "fb1.webp", "Slow the draw-in, let each dot land with a little life, and soften the line’s front edge"),
    ("Feedback 2", "fb2.webp", "Keep the gap between the line and the fill even all the way along"),
    ("Feedback 3", "fb3.webp", "Hide the seam in dark mode’s gradient and the circle visible in the loop"),
]
panels = "".join(
    f'<div class="ms-panel" id="ms-{i}" role="tabpanel" aria-labelledby="ms-t{i}"{"" if i == 0 else " hidden"}>'
    f'<div class="ms-frame"><img src="{img}" alt="" loading="{"eager" if i == 0 else "lazy"}" decoding="async"></div></div>'
    for i, (_, img, t) in enumerate(steps))
tabs = "".join(
    f'<button type="button" role="tab" id="ms-t{i}" aria-controls="ms-{i}" aria-selected="{"true" if i == 0 else "false"}"' + ("" if i == 0 else ' tabindex="-1"') + f'>{label}</button>'
    for i, (label, _, _) in enumerate(steps))
motion = ('<figure class="dive-only cs-fig ms-fig"><div class="ms-stage">' + panels
          + f'<div class="ms-tabs" role="tablist" aria-label="How I directed the animation">{tabs}</div></div>'
          '<figcaption>How I directed it with Akash: the spec for light and dark, then three rounds of feedback, from first cut to ship.</figcaption></figure>')

# 07: reviews beside the pattern they reused
def review(q, who, store):
    name = "App Store" if store.startswith("app") else "Google Play"
    return (f'<figure class="ocr"><div class="ocr-top"><span class="ocr-stars" aria-label="5 stars">★★★★★</span>'
            f'<img class="ocr-store" src="{store}" alt="{name}"></div>'
            f'<blockquote><p>“{q}”</p></blockquote><figcaption>{who}</figcaption></figure>')
outcome = ('<figure class="cs-fig oc-fig"><div class="oc-stage">'
           '<div class="oc-reviews">'
           + review("I’m already looking forward to my next session and will focus on a few small changes until then.", 'Rebecca HV~NY<i class="dot"></i>Jul 30', "appstore.png")
           + review("We set up goals for me to work on for the week. Look forward to my next visit.", 'MsBostonD<i class="dot"></i>Jul 18', "appstore.png")
           + review("…helps me capitalize on my wins while giving me realistic goals to help through my challenges.", 'Briana F.<i class="dot"></i>Nov 7', "googleplay.png")
           + '</div><figure class="oc-phone"><span class="phone ph-own"><img src="profile-full.webp" alt="The patient profile, with appointments and healthy days in the goal progress card pattern" loading="lazy" decoding="async"></span>'
           '<figcaption>Same pattern, on the profile</figcaption></figure>'
           '</div><figcaption>What patients wrote after launch, and the goal progress pattern carried to the profile.</figcaption></figure>')
company = ('<p>After launch, the redesign was shared at the company meeting as the shift from gamification to care. '
           'The team now builds around appointments, with more tracking and richer post-appointment summaries.</p>')

css = """<style>
.cs-sec .cs-fig.ms-fig,.cs-sec .cs-fig.oc-fig{grid-row:4!important;margin-top:var(--s-7)}
.ms-stage,.oc-stage{position:relative;border-radius:var(--radius);background:#E7E4FA url(https://lingdesign.github.io/assets/goals/cover-bg.webp) center / cover no-repeat;color:#17151F}
.ms-stage{padding:var(--s-8) var(--s-7) var(--s-6);display:flex;flex-direction:column;align-items:center;gap:var(--s-6)}
.ms-panel{width:100%;display:flex;flex-direction:column;align-items:center;gap:var(--s-6)}
.ms-panel[hidden]{display:none}
.ms-title{margin:0;max-width:24em;text-align:center;font-family:var(--display);font-size:var(--fs-lead);line-height:1.3;text-wrap:balance}
.ms-frame{width:100%;max-width:880px;padding:10px;border-radius:22px;background:rgba(255,255,255,.6);box-shadow:inset 0 0 0 1px rgba(255,255,255,.9),0 10px 40px rgba(104,92,214,.14)}
.ms-frame img{display:block;width:100%;height:auto;max-height:62vh;object-fit:contain;border-radius:14px;background:#fff}
.ms-tabs{display:flex;flex-wrap:wrap;justify-content:center;gap:var(--s-2)}
.ms-tabs button{font:inherit;font-size:var(--fs-small);padding:8px 18px;border-radius:999px;border:0;cursor:pointer;color:#17151F;background:rgba(255,255,255,.7);box-shadow:inset 0 0 0 1px rgba(23,21,31,.08);transition:background .3s ease,color .3s ease}
.ms-tabs button[aria-selected="true"]{background:#4A4FC8;color:#fff;box-shadow:none}
.ms-tabs button:focus-visible{outline:2px solid #4A4FC8;outline-offset:3px}
@media (prefers-reduced-motion:no-preference){.ms-panel:not([hidden]){animation:ms-in .6s cubic-bezier(.2,.7,.2,1)}}
@keyframes ms-in{from{opacity:0;transform:translateY(8px)}}
.oc-stage{padding:var(--s-8) var(--s-7);display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:var(--s-8);align-items:center}
.oc-reviews{display:flex;flex-direction:column;gap:var(--s-5)}
.ocr{margin:0;padding:var(--s-5) var(--s-6);border-radius:22px;background:#fff;box-shadow:0 1px 2px rgba(23,21,31,.04),0 8px 24px rgba(104,92,214,.08)}
.ocr-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:var(--s-3)}
.ocr-stars{letter-spacing:.12em;color:#17151F}
.ocr-store{height:20px;width:auto}
.ocr blockquote{margin:0}.ocr blockquote p{margin:0;font-size:var(--fs-lead);line-height:1.45;text-wrap:pretty}
.ocr figcaption{margin-top:var(--s-3);color:#5D5970;font-size:var(--fs-small)}
.oc-phone{margin:0;display:flex;flex-direction:column;align-items:center;gap:var(--s-4);container-type:inline-size}
.oc-phone .phone{--w:min(78cqw, 300px)}
.oc-phone .phone img{aspect-ratio:600/1304}
.oc-phone figcaption{color:#17151F;font-size:var(--fs-body)}
@media (max-width:820px){
  .ms-stage{padding:var(--s-6) var(--s-4) var(--s-5)}
  .oc-stage{grid-template-columns:minmax(0,1fr);padding:var(--s-6) var(--s-4)}
  .oc-phone .phone{--w:min(70cqw, 280px)}
}
</style>
<script>
document.querySelectorAll('.ms-stage').forEach(stage => {
  const tabs = [...stage.querySelectorAll('[role=tab]')];
  const pick = (t, focus) => tabs.forEach(b => {
    const on = b === t; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1;
    stage.querySelector('#' + b.getAttribute('aria-controls')).hidden = !on;
    if (on && focus) b.focus();
  });
  tabs.forEach((b, i) => {
    b.addEventListener('click', () => pick(b));
    b.addEventListener('keydown', e => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (d) { e.preventDefault(); pick(tabs[(i + d + tabs.length) % tabs.length], true); }
    });
  });
});
</script>"""

def after_fig(html, marker, add):
    j = html.find(marker)
    if j < 0: raise SystemExit("section not found: " + marker)
    b = html.find("</section>", j)
    return html[:b] + add + "\n    " + html[b:]

s = after_fig(s, "The loading moment sets the pace", motion)
if "oc-fig" not in s:   # the main site now carries the reviews itself
    s = after_fig(s, "Patients now practice their dietitian", outcome)
a = "a stronger care relationship between appointments.</p>"
if s.count(a) != 1: raise SystemExit("outcome text changed on the main site")
s = s.replace(a, a + company)
s = s.replace("assets/goals/research-journey.webp", "research-journey.webp").replace("assets/goals/goals-loop.webp", "goals-loop.webp")
s = s.rstrip() + css
s = s.replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1)
own = "|".join(re.escape(n) for n in OWN + ["goals.html", "provider.html", "monument.html"])
s = re.sub(r'((?:src|href|poster)=")(?!https?:|data:|#|mailto:|(?:' + own + r')")([^"]+)', r'\1https://lingdesign.github.io/\2', s)
s = re.sub(r"url\((['\"]?)(?!https?:|data:|#)(assets/[^)'\"]+)", r"url(\1https://lingdesign.github.io/\2", s)
(out / "goals.html").write_text(s)
print("wrote", out / "goals.html")

# the other case studies, from local drafts when there are any, linking to each other inside the review folder
for name in ["provider", "monument"]:
    draft = here / f"{name}-src.html"
    if not draft.exists(): continue
    t = draft.read_text().replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1)
    t = re.sub(r'((?:src|href|poster)=")(?!https?:|data:|#|mailto:|(?:goals|provider|monument)\.html)([^"]+)', r'\1https://lingdesign.github.io/\2', t)
    t = re.sub(r"url\((['\"]?)(?!https?:|data:|#)(assets/[^)'\"]+)", r"url(\1https://lingdesign.github.io/\2", t)
    (out / f"{name}.html").write_text(t)
