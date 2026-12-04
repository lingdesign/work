"""Builds a review copy of the main site's Goals case study with two proposed changes:
the motion section's feedback strip (05) and the three-layer outcome (07).
Usage: python3 make.py <main-site-dir> <out-dir>"""
import re, shutil, sys, pathlib

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
here = pathlib.Path(__file__).resolve().parent
for n in ["spec-light.webp", "spec-dark.webp", "r1.webp", "r2.webp", "r3-dark.webp", "r3-loop.webp", "profile.webp"]:
    shutil.copy2(here / n, out / n)

s = (src / "goals.html").read_text()

def card(kick, imgs, cap):
    return ('<figure class="mo-card"><div class="mo-imgs">'
            + "".join(f'<img src="{i}" alt="" loading="lazy" decoding="async">' for i in imgs)
            + f'</div><figcaption><span class="mo-kick">{kick}</span>{cap}</figcaption></figure>')

motion = ('<figure class="cs-fig mo-fig"><div class="mo-strip" tabindex="0" role="group" '
          'aria-label="How I directed the animation: light and dark, then three rounds of feedback">'
          + card("Light and dark", ["spec-light.webp", "spec-dark.webp"], "Specced on our color tokens, so one animation works in both.")
          + card("Feedback 1 of 3", ["r1.webp"], "Slow the draw-in so the words can fade in with it, let each dot land with a little life, and soften the line’s sharp front edge.")
          + card("Feedback 2 of 3", ["r2.webp"], "Keep the gap between the line and the fill even all the way along.")
          + card("Feedback 3 of 3", ["r3-dark.webp", "r3-loop.webp"], "Soften the straight seam in dark mode’s gradient, and hide the circle moving through the loop.")
          + '</div><figcaption>How I directed it: three rounds of feedback with Akash, from first cut to ship. Scroll sideways to follow it.</figcaption></figure>')

quote = lambda q: (f'<figure class="oc-quote"><blockquote><p>“{q}”</p></blockquote>'
                   '<figcaption>★★★★★<i class="dot"></i>App Store review, July</figcaption></figure>')
outcome = ('<figure class="cs-fig oc-fig"><div class="oc-grid">'
           '<div class="oc-col"><p class="oc-kick">Patients</p>'
           + quote("I’m already looking forward to my next session and will focus on a few small changes until then.")
           + quote("We set up goals for me to work on for the week. Look forward to my next visit.")
           + '</div>'
           '<div class="oc-col"><p class="oc-kick">Product</p><div class="oc-shot"><img src="profile.webp" alt="The patient profile, with appointments and healthy days in the same card pattern as goal progress" loading="lazy" decoding="async"></div>'
           '<p class="oc-note">The goal progress pattern now carries to the patient profile.</p></div>'
           '<div class="oc-col"><p class="oc-kick">Company</p>'
           '<p class="oc-big">Shared at the company meeting as the shift from gamification to care.</p>'
           '<p class="oc-note">The team now builds around appointments: more tracking, and richer post-appointment summaries.</p></div>'
           '</div><figcaption>What changed after launch: for patients, in the product, and at the company.</figcaption></figure>')

css = """<style>
.cs-sec .cs-fig.mo-fig,.cs-sec .cs-fig.oc-fig{grid-row:4!important;margin-top:var(--s-6)}
.mo-strip{display:flex;gap:var(--s-5);overflow-x:auto;overscroll-behavior-x:contain;scrollbar-width:thin;padding-bottom:var(--s-3)}
.mo-card{flex:none;margin:0;display:flex;flex-direction:column;gap:var(--s-3)}
.mo-imgs{display:flex;gap:var(--s-2);background:#E7E4FA;border-radius:var(--radius);padding:var(--s-4)}
.mo-imgs img{display:block;height:clamp(180px, 24vw, 300px);width:auto;border-radius:10px}
.mo-card figcaption{color:var(--ink-2);font-size:var(--fs-small);line-height:1.5;max-width:30ch}
.mo-kick,.oc-kick{display:block;margin:0 0 4px;text-transform:uppercase;letter-spacing:.08em;font-size:var(--fs-label);color:var(--ink)}
.oc-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s-5)}
.oc-col{display:flex;flex-direction:column;gap:var(--s-3);padding:var(--s-5);border-radius:var(--radius);background:#E7E4FA;color:#17151F}
.oc-col .oc-kick{color:#17151F}
.oc-quote{margin:0;padding:var(--s-4);border-radius:20px;background:#fff}
.oc-quote blockquote{margin:0}.oc-quote p{margin:0;font-size:var(--fs-body);line-height:1.45}
.oc-quote figcaption{margin-top:var(--s-2);font-size:var(--fs-label);color:#5D5970;letter-spacing:.04em}
.oc-shot img{display:block;width:min(100%, 240px);margin:0 auto;border-radius:24px;box-shadow:0 0 0 1px rgba(23,21,31,.06),0 6px 16px rgba(104,92,214,.08)}
.oc-big{margin:0;font-size:var(--fs-lead);line-height:1.35}
.oc-note{margin:0;font-size:var(--fs-small);line-height:1.5;color:#5D5970}
@media (max-width:820px){.oc-grid{grid-template-columns:minmax(0,1fr)}}
</style>"""

def after_fig(html, marker, add):
    j = html.find(marker)
    if j < 0: raise SystemExit("section not found: " + marker)
    b = html.find("</section>", j)
    return html[:b] + add + "\n    " + html[b:]

s = after_fig(s, "The loading moment sets the pace", motion)
s = after_fig(s, "Patients now practice their dietitian", outcome)
s = s.rstrip() + css
s = s.replace("<head>", '<head><meta name="robots" content="noindex, nofollow">', 1) if "<head>" in s else '<meta name="robots" content="noindex, nofollow">' + s
# everything else on the page still comes from the live main site
s = re.sub(r'((?:src|href|poster)=")(?!https?:|data:|#|mailto:|spec-|r1\.|r2\.|r3-|profile\.)([^"]+)', r'\1https://lingdesign.github.io/\2', s)
s = re.sub(r"url\((['\"]?)(?!https?:|data:|#)(assets/[^)'\"]+)", r"url(\1https://lingdesign.github.io/\2", s)
(out / "goals.html").write_text(s)
print("wrote", out / "goals.html")
