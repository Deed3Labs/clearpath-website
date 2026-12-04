# Card page — brief for element agents

Site: /home/claude/cm/site (static). The Card page is site/card.html, built by `python3 /home/claude/cm/build.py`
(rebuilds index.html and card.html). Sections are sections/<id>.html + css/<id>.css + js/<id>.js.
Shared card-page styles: css/cp-base.css (tones, .cp-split, .cp-figs, .cp-acc, .cp-slot placeholder).
Read DESIGN.md (/home/claude/cm/DESIGN.md) and css/base.css first. Look at site/index.html for the quality bar
(hero phone + card, the story section's app screens, the co-op and street illustrations).

## Rules
- Touch ONLY your own files (listed in your task). Do not edit base.css, shell.css, cp-base.css, build.py, or other sections.
  If you need a shared change, say so in your report instead.
- Replace your `<div class="cp-slot" data-slot="...">` placeholder with the real thing. Keep the section's words as written
  unless your task says otherwise.
- Tokens only (colours, fonts, radii, shadows, ease from base.css). Fonts: --f-display (Bricolage), --f-text, --f-mono.
- No emoji. Money shows two decimals ($84.20); credits have none (4,812). Never show the cushion in use while savings hold money.
- Sample member: D. Rivera, card ····4471, clears from Chase ····4471. Savings $3,000.00, 4,812 credits.
- Banking wording: Lithic and Bridge and their partner banks; never a single named bank; never "Member FDIC".
- Illustration/visual quality: not flat clip-art, not "AI generated" — no yellow haze, no grain, no noise, no glow blobs.
  Crisp, real-scale, considered. Physical objects get the --sh-object shadow language.
- App screens: light mode on coloured sections (see story.css light-theme token block `#story .phone-screen.app {...}`).
  Nav is the 4-item pill (Home/Savings/Earn/Card) + action button. Header/main/footer anatomy with full-width dividers.
  Reuse the .phone / .app / .a-* / .ax-* classes from base.css rather than inventing a new phone.
- Motion: GSAP + ScrollTrigger are loaded on every page (window.gsap). Respect prefers-reduced-motion (show the end state).
  Motion should be purposeful and quiet; nothing loops forever except a subtle idle where noted.
- Must work at 1440, 1024, 768, 390 widths: no overflow (document scrollWidth == viewport), nothing clipped, nothing overlapping.
- Verify with screenshots: `cd /home/claude/cm && python3 shot.py site/card.html <name> --sel '#<section-id>' --widths 1440,768,390`
  (writes shots/<name>-<w>.png; add --motion to let animations run first). Also `python3 audit.py card.html 1440,768,390`.
  Look at your screenshots and fix what's off before reporting — alignment, spacing, line breaks.
- Product facts you may use: the card pays from cash, then savings (free), then cushion. 30-day cycles, $0 late fees,
  never compounds, 2 grace cycles a year. Card earns 1% (1 credit per $100), rent and bills 2%, Clear Partners 3%.
  Sample: Walgreens $84.20 and Shell $38.00 came from savings while cash was empty before payday; the $400.00 cushion is
  "ready"; paycheck +$1,940.00 cleared $122.20.
- UNCONFIRMED (keep conservative, mark as illustrative): cushion amounts and growth steps; which card controls exist at
  launch (lock, virtual number, alerts, Apple/Google Pay); credit check; where the card works.

## Report
Reply with: files changed, what you built, screenshot paths at each width, anything you could not resolve or that needs a
shared change.
