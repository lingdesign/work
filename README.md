# lingdesign.github.io/work

The portfolio for product teams outside healthcare, plus one landing page per company.
Not linked from lingdesign.github.io, and every page asks search engines not to list it.

## What's where

| | |
|---|---|
| `pages/<name>.txt` | One company's wording. This is the file you edit. |
| `wording.py` | How /work differs from the main site (headline, bio, project lines, case-study header). |
| `build.py` | Builds everything into `docs/` from the main site. |
| `check.py` | Loads every page on a phone and a desktop and fails on any problem. |
| `ogimage.py`, `og/` | Draws each page's link-preview image. |
| `docs/` | What GitHub Pages serves. Never edit by hand: the next build replaces it. |

The case studies and images come from the main site at build time, so a fix there reaches /work and
every company page on the next build.

## A company page

```
headline: Designing tools people trust,
headline2: from prototype to production.
hello: Hi, I'm Ling. …            (the bio's first paragraph)
order: provider, goals, monument  (which project comes first)
goals: …                          (optional: a different one-liner for a project)

title: Senior product designer    (the intro line under the headline: see below)
field: in consumer mobile apps
place: none                       (the top bar: see below)
focus: shaping [activation](monument), [daily goals](goals) and [expert tools](provider), grounded in member research and data
focus-short: shaping member and coach experiences, grounded in research and data   (phones)
```

Lines starting with `#` are notes and never appear on the page. Keep the company's name out of the
wording: the address names them, the page doesn't (the check fails if it does).

## Hero intro line, and where

One sentence under the headline that says who Ling is and what her work is about, read in one breath, with links
into the case studies. Where she's based sits apart, in the top bar. Together they replace the rotating `lines:`
(a page that still has `lines:` builds, with a note, and shows /work's default intro). On the main site:

> Top bar: Ling-Hsuan Wang 📍 New York (on phones: Based in New York)
> Under the headline, desktop: **Senior product designer** · **in healthcare** · **shaping onboarding, core patient experience and clinician tools, grounded in research and data** .
> Under the headline, phones: **Senior product designer** · **in healthcare** · **shaping patient and clinician experiences, grounded in research and data** .

Five slots, each a key in `pages/<name>.txt`. Leave a key out to keep /work's default; write `none` to drop the
slot (its space goes with it). The build adds the spaces and the final full stop.

| Key | Default on /work | Rule |
| --- | --- | --- |
| `title` | Senior product designer | **Senior product designer** for every senior-level role. For a Staff or Principal role, or a title that doesn't match (Lead, Product Designer II, Design Engineer …), use **Product designer**: never a level Ling hasn't held. The build refuses Staff, Principal, Lead, Head, Director and Manager. |
| `field` | (none) | **in healthcare** for any healthcare role (care delivery, digital health, health insurance, clinician tools). Otherwise the product category the role works in, only where the case studies back it: **in consumer mobile apps**, **in consumer health**. `none` when nothing fits honestly. Starts with "in", lower case. |
| `place` | New York | **The top bar, not the sentence.** The top bar reads "Ling-Hsuan Wang 📍 New York" ("Based in New York" on phones). Keep **New York** only when the role is based in New York, including hybrid. For a remote role or any other city, write `place: none`: the pin and the city disappear and the name stays (on phones the line goes). (`location: hide` does the same.) When you scan the job post, check its location first. |
| `focus` | shaping onboarding, daily habits and expert tools, grounded in user research and data | What **this role** is about, not a summary of Ling. See below. |
| `focus-short` | shaping user and expert experiences, grounded in research and data | **Phones only**, plain words, no links (people scroll on a phone, they rarely tap). Two sides of the product, not a list: `shaping [who] and [who] experiences, grounded in research and data`, in the post's words for its people (patient and clinician, member and coach, customer and expert). The whole phone line stays under 115 characters, three lines on a phone. Leave it out and phones show the `focus` line's words without links. |

### Writing `focus`

Shape: `shaping [area](link), [area](link) and [area](link), grounded in [who] research and data`

1. **Read the job post for what the role owns**: the two or three product areas or problems in its first
   responsibilities and in the team name. Name those, in the post's own words where Ling's work truly matches
   (a post that says "activation" gets "activation", not "onboarding").
2. **Two or three areas, never more.** Past three it reads as a tag list. Order them by what the post weighs most.
   Where the role spans both sides (users and the people serving them), let the areas show both, as the main
   site does with core patient experience and clinician tools.
3. **Every area links to the project that proves it** (table below). If no project proves an area, drop it.
4. **End with ", grounded in research and data"**, naming whom when the post has a word for its people:
   "grounded in member research and data", "grounded in user research and data". Plain "research and data" is
   fine. Keep "data": it's the hiring signal the case studies back (drop-offs, the 36 to-dos, 1 in 2).
5. **No metrics, no company name, no adjectives** ("delightful", "seamless"). Lower case except proper nouns.
6. **Whole line under 150 characters**, so it holds two lines on a laptop (the build stops past that). Read it
   aloud: it should go in one breath, with no comma before "shaping".

Links: `goals`, `provider` or `monument`. Each one glides down to that project's cover on the same page (the cover
sums the case study up at a glance), never straight into the case study. The build gives each link what it has on the main site: medium-weight
text, the project's balance icon at the end (onboarding: offset, core patient experience: support, clinician tools:
rocker), and the underline that grows from the pointer on hover. Write only the words.

| Link | Cover | What it backs |
| --- | --- | --- |
| `monument` | Onboarding redesign for alcohol recovery treatment | Onboarding, sign-up and activation, drop-off analysis, insurance and price, booking |
| `goals` | Goals redesign | The core patient experience: goals between appointments, habits, progress for patients and their dietitian, patient research, tools for dietitians to write goals |
| `provider` | Designing for what providers need next | Clinician and expert tools: appointment blade, to-dos and notifications, self-service licences, prototyped in code |

Examples:

- Healthcare, New York, patient app: `field: in healthcare` · `focus: shaping [onboarding](monument), [care plans](goals) and [progress tracking](goals), grounded in patient research and data`
- Consumer mobile app, remote: `field: in consumer mobile apps` · `place: none` ·
  `focus: shaping [activation](monument), [daily habits](goals) and [progress tracking](goals), grounded in user research and data`
- Tools for professionals, Staff level, New York: `title: Product designer` · `field: none` ·
  `focus: shaping [workflow tools](provider) for experts and the [people they serve](goals), grounded in research and data`

## Nightly sync

Every night (about 2 a.m. New York time) GitHub rebuilds /work from the main site, runs the checks, and
publishes only if they pass. Edit a case study on lingdesign.github.io and it's on /work by morning.
To sync now: Actions tab → "Rebuild from main site" → Run workflow. A failed run changes nothing on
the live site, and GitHub emails you.

GitHub pauses nightly jobs in a repo with no activity for 60 days; it emails before it does. Re-enable
it from the Actions tab.

## Updating by hand

```
python3 build.py ../lingdesign.github.io
python3 check.py screenshots/
```

Review the phone screenshots, then commit and push. The build stops, and says why, if any edit no
longer finds its text on the main site.

## What could break

- Rewording a headline, bio or project line on the main site: `wording.py` stops the build until its
  matching line is updated.
- Restructuring the main site's landing page (headline, rotating lines, bio or project markup): the
  company pages stop building until `build.py` matches the new markup.
- Changing the main site's fonts or headline size: company headlines may run long, which the check
  catches (no more than 4 lines on a phone).

## Pages sent

| Address | Role | Sent | Status |
|---|---|---|---|
| /work/anthropic | Product Designer, Safeguards | | |
| /work/duolingo | Senior Product Designer | | |
| /work/meta | Product Designer, Human Interface | | |
| /work/google | Staff UX Designer, Google Cloud | | |
| /work/doordash | Staff Product Designer, Support | | |
| /work/etsy | Staff Product Designer, Buyer | | |
| /work/honeydew | Senior Product Designer | | |
| /work/liftoff | Senior Product Designer | | |
| /work/garner | Staff Product Designer | | |
| /work/oura | Senior Product Designer, Movement | | |

When a role closes for good, keep its page a few months (recruiters reopen links), then delete its
`pages/` file and add a redirect to /work.

### Link preview

Every page's link card reads **Ling-Hsuan Wang Portfolio**. The line under it: "Senior Product Designer based in New York";
if the page hides the city (`place: none` or `location: hide`), "Senior Product Designer in consumer healthcare" when
its `field` is healthcare, otherwise the page's headline. Set in the page title, og:, twitter: and description tags,
plus a first heading only screen readers and link cards see (some apps read the first heading instead of the tags).
