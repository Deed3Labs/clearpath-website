# Card + Rewards pages — brief for element agents

Site: /home/claude/cm/site (static). The Card page is site/card.html and the Rewards page is site/rewards.html, built by `python3 /home/claude/cm/build.py`
(rebuilds index.html, card.html and rewards.html). Sections are sections/<id>.html + css/<id>.css + js/<id>.js.
Shared card-page styles: css/cp-base.css (tones, .cp-split, .cp-figs, .cp-acc, .cp-slot placeholder).
Read DESIGN.md (/home/claude/cm/DESIGN.md) and css/base.css first. Look at site/index.html for the quality bar
(hero phone + card, the story section's app screens, the co-op and street illustrations).

## Rules
- Touch ONLY your own files (listed in your task). Do not edit base.css, shell.css, cp-base.css, build.py, or other sections.
  If you need a shared change, say so in your report instead.
- Replace your `<div class="cp-slot" data-slot="...">` placeholder with the real thing. Keep the section's words as written
  unless your task says otherwise.
- Tokens only (colours, fonts, radii, shadows, ease from base.css). Fonts: --f-display (Bricolage), --f-text, --f-mono.
- No emoji. Money shows two decimals ($84.20); points have none (4,812). Never show the cushion in use while savings hold money.
- Sample member: D. Rivera, card ····4471, clears from Chase ····4471. Savings $3,000.00, 4,812 points.
- Banking wording: Lithic and Bridge and their partner banks; never a single named bank; never "Member FDIC".
- Illustration/visual quality: not flat clip-art, not "AI generated" — no yellow haze, no grain, no noise, no glow blobs.
  Crisp, real-scale, considered. Physical objects get the --sh-object shadow language.
- App screens: light mode on coloured sections (see story.css light-theme token block `#story .phone-screen.app {...}`).
  Nav is the 4-item pill (Home/Savings/Earn/Card) + action button. Header/main/footer anatomy with full-width dividers.
  Reuse the .phone / .app / .a-* / .ax-* classes from base.css rather than inventing a new phone.
- Motion: GSAP + ScrollTrigger are loaded on every page (window.gsap). Respect prefers-reduced-motion (show the end state).
  Motion should be purposeful and quiet; nothing loops forever except a subtle idle where noted.
- Must work at 1440, 1024, 768, 390 widths: no overflow (document scrollWidth == viewport), nothing clipped, nothing overlapping.
- Verify with screenshots: `cd /home/claude/cm && python3 shot.py site/<page>.html <name> --sel '#<section-id>' --widths 1440,768,390`
  (writes shots/<name>-<w>.png; add --motion to let animations run first). Also `python3 audit.py <page>.html 1440,768,390`.
  Look at your screenshots and fix what's off before reporting — alignment, spacing, line breaks.
- Product facts you may use: the card pays from cash, then savings (free), then cushion. 30-day cycles, $0 late fees,
  never compounds, 2 grace cycles a year. Card earns 1% (1 point per $100), rent and bills 2%, Clear Partners 3%.
  Sample: Walgreens $84.20 and Shell $38.00 came from savings while cash was empty before payday; the $400.00 cushion is
  "ready"; paycheck +$1,940.00 cleared $122.20.
- UNCONFIRMED (keep conservative, mark as illustrative): cushion amounts and growth steps; which card controls exist at
  launch (lock, virtual number, alerts, Apple/Google Pay); credit check; where the card works.

## Report
Reply with: files changed, what you built, screenshot paths at each width, anything you could not resolve or that needs a
shared change.

## Rewards page facts (use these exactly)
- Save: every $1 that stays saved 30 days earns 1 point, up to 1,500 a month. The home page models it as
  "auto-save $X a month → X points a month (max 1,500)" and the date as months = ceil(15000 / credits_per_month) + 1
  from Dec 2026 (auto-save $500.00 → Jul 2029, "in 31 months"). Keep the same model so the pages agree.
- Card 1% (1 point per $100, whole points, rounded down). Rent and bills 2%. Clear Partners 3%. Points from spending land
  when the cycle clears.
- Sample member: 4,812 points. Protections: Day one Cycle assurance (two grace cycles a year) · 1,500 Home repair ·
  4,000 Income assurance (limit holds for a cycle, points keep coming) · 8,000 Deposit assurance (help with a deposit on a
  new place, paid to the landlord) · 15,000 Rent assurance (two months' rent if you lose your job, paid to the landlord)
  and the home. Nothing on the ladder is paid back. Do NOT show dollar amounts for home repair or deposit help.
- At 15,000 points a member can apply for a Clear home; once signed each point goes in at $1 toward it.
- Points have no cash value and can't be sold or transferred.

## Earn page facts (site/earn.html) — use these exactly
- Earn = lending to the co-op from inside Clear: the YIELD POOL (liquid, variable, move out any time there's room; if fully
  lent, the rest queues and goes out as members clear) and BONDS (fixed term from 12 months, return fixed at purchase, full
  face value at the end, can be borrowed against meanwhile). Members only.
- NO RATES, APY, yields or percentages for Earn anywhere on the page (public page; Reg D 506(b) — no general solicitation).
  No "guaranteed", no "safe", no "risk-free". It is not FDIC insured and can lose value.
- Who borrows: other Clear members, through their card and plans at Clear Partners. Loss order: carry members pay absorbs
  losses first; a co-op reserve sits behind it; principal is still at risk.
- Money in Earn still backs the member's spending limit (pool shares and bonds count as collateral); moving it into Earn
  doesn't require cashing out; the limit grows as it earns.
- Sample member D. Rivera: Savings $3,000.00. Keep any Earn sample amounts modest and consistent (e.g. $500.00 in the pool,
  a $1,000.00 bond) and never show a rate; show amounts in dollars with two decimals.
- Ruled rows: any row of figures/steps/facts gets a top AND bottom rule (founder's rule).
