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
place: New York
focus: shaping [onboarding](monument#s2), [daily goals](goals#s7) and [expert tools](provider) from member research
```

Lines starting with `#` are notes and never appear on the page. Keep the company's name out of the
wording: the address names them, the page doesn't (the check fails if it does).

## Hero intro line

One sentence under the headline that says who Ling is and what her work is about, with links into the case
studies. It replaces the rotating `lines:` (a page that still has `lines:` builds, with a note, and shows /work's
default intro). On the main site it reads:

> **Senior product designer** · **in healthcare** · **, based in New York** · **, shaping onboarding, progress tracking and clinician tools from patient and provider research** .

Four slots, each a key in `pages/<name>.txt`. Leave a key out to keep /work's default; write `none` to drop the
slot (its space or comma goes with it). The build adds the spaces, commas and final full stop.

| Key | Default on /work | Rule |
| --- | --- | --- |
| `title` | Senior product designer | Use **Senior product designer** for every senior-level role. For a Staff or Principal role, or a title that doesn't match (Lead, Product Designer II, Design Engineer …), use **Product designer**: never a level Ling hasn't held. The build refuses Staff, Principal, Lead, Head, Director and Manager. |
| `field` | (none) | **in healthcare** for any healthcare role (care delivery, digital health, health insurance, clinician tools). Otherwise the product category the role works in, only where the case studies back it: **in consumer mobile apps**, **in consumer health**. Use `none` when nothing fits honestly. Starts with "in", lower case. |
| `place` | New York | **New York** only for roles based in New York, including hybrid. `none` for remote roles and other cities. (`location: hide` also clears it.) |
| `focus` | shaping onboarding, daily habits and expert tools from user research | What **this role** is about, not a summary of Ling. See below. |

### Writing `focus`

Shape: `shaping [area](link), [area](link) and [area](link) from [who] research`

1. **Read the job post for what the role owns**: the two or three product areas or problems in its first
   responsibilities and in the team name. Name those, in the post's own words where Ling's work truly matches
   (a post that says "activation" gets "activation", not "onboarding").
2. **Two or three areas, never more.** Past three it reads as a tag list. Order them by what the post weighs most.
3. **Every area links to the case study that proves it** (table below). If no section proves an area, drop it.
4. **The research clause names whom**: patient and provider, member, user, customer, clinician: the post's word
   for the people. Keep it; it's how Ling works, and it matches the swap rule (`swap: patient > member`).
5. **No metrics, no company name, no adjectives** ("delightful", "seamless"). Lower case except proper nouns.
6. **Whole line under 150 characters** so it holds two lines on a laptop (the build stops past that).

Links: `goals`, `provider` or `monument`, with an optional section (`goals#s7`).

| Link | Shows |
| --- | --- |
| `monument#s2` … `#s5` | Onboarding: a lengthy, confusing sign-up redesigned; drop-offs found in data; one action at a time |
| `monument#s6` | Insurance versus self-pay, stating the price and what insurance saves |
| `monument#s7` | Booking: pick a time before paying |
| `monument#s8` | Onboarding outcome: more people reached a first appointment, sooner |
| `goals#s2` | Patient research (journey maps): the prize draw people chased instead of their health |
| `goals#s3` | Tools for dietitians (experts) to write goals |
| `goals#s4`, `#s5` | Personalised goals per condition; small steps over time (habit, motion) |
| `goals#s6` | Build trade-offs: finding where engineering cost really was |
| `goals#s7` | Outcome: progress tracking for patients and their dietitian; reviews |
| `provider` (`#s1` … `#s9`) | Clinician tools: appointment blade, to-dos center, self-service licences, prototyped in code |

Examples:

- Healthcare, New York, patient app: `focus: shaping [onboarding](monument#s2), [care plans](goals#s4) and [progress tracking](goals#s7) from patient research`
- Consumer mobile app, remote: `field: in consumer mobile apps` · `place: none` ·
  `focus: shaping [activation](monument#s2), [daily habits](goals#s5) and [progress tracking](goals#s7) from user research`
- Tools for professionals, Staff level: `title: Product designer` · `field: none` ·
  `focus: shaping [workflow tools](provider#s6) for experts from customer research`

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
