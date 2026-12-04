# Clear Money marketing site — source

This is the source of the Clear Money site, as published in the review artifact on 2026-12-03.

## Layout

```
site/shell.html            page frame: <head>, header/nav, {{CSS}} {{JS}} {{MAIN}} {{FOOTER}}
site/sections/<id>.html    one file per section
site/css/<id>.css          that section's styles; base.css and shell.css are shared
site/js/<id>.js            that section's script, if any
site/assets/fonts          self-hosted woff2: Bricolage Grotesque, Instrument Sans, IBM Plex Mono
site/assets/js             gsap.min.js, ScrollTrigger.min.js (3.15.1)
build.py                   assembles the pages; the PAGES dict gives each page its sections, title, description and nav item
make_dist.py               the publishing variant used for the review artifact (Google Fonts + jsDelivr). Reference only.
reference-build/           the six pages exactly as build.py outputs them (self-hosted fonts and GSAP). Use it to check that a port of build.py produces the same HTML.
DESIGN.md, PAGE-BRIEF.md, CARD-BRIEF.md   design rules and copy facts. Read these before changing anything visual.
audit.py, shot.py          QA tools (Python + Playwright): overflow audit and section screenshots
gen/                       Python generators for some drawings (Earn loop, street, partners, …). REFERENCE ONLY.
```

## Pages

| File | Sections |
|---|---|
| index.html | hero, marquee, story, save, owned, join, footer |
| card.html | cp-base, cp-hero, cp-order, cp-cycle, cp-cushion, cp-earn, cp-app, cp-partners, cp-faq, join, footer |
| rewards.html | cp-base, rw-hero, rw-rates, rw-path, rw-ladder, rw-home, rw-faq, join, footer |
| earn.html | cp-base, er-hero, er-how, er-vs, er-yours, er-risk, er-members, er-faq, join, footer |
| safety.html | ("How it works") cp-base, sf-hero, sf-where, sf-yours, sf-traps, sf-backed, sf-security, sf-faq, join, footer |
| help.html | ("FAQ") cp-base, hp-hero, hp-topics, hp-answers, hp-never, hp-talk, join, footer |

## Do not run gen/

The files in `site/sections/` are the source of truth. Several of them were edited by hand after they were generated:

- `gen/story.py` is known to be behind `sections/story.html`.
- The other generators may be behind as well.

Running a generator overwrites its section and loses those edits.

## Known gaps

- The waitlist forms (`form.waitlist` in `sections/join.html` and in the footer) are not wired to a backend. `js/join.js` only plays the "you're in" animation.
- Everything is presented as live but invite-only. The Earn page shows no rates or APY anywhere, on purpose. The only percentages on it are the 70% (pool) and 90% (bonds) that count toward the spending limit.
