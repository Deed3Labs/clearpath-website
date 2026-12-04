# Clear Money — homepage build brief

You are one of four designers building one marketing homepage together. Each of you owns two
sections. The page must read as if one senior team made it: same type, same rhythm, same depth
rules, no section shouting over another. The bar is Chime, Cash App and Bilt: very little copy,
very large confident type, product visuals that feel real, motion that is smooth and earned.

The founder's complaint about the last attempt, in his words: "it should feel polished, smooth,
like a team of people worked on it." Too much text, wonky alignment, clumsy overlaps, cheap
app visuals, things that looked fine at desktop and broke on a phone. Do not repeat any of that.

## What Clear Money is (do not change these facts)

A spending account, the Clear Visa card, and savings that earn points toward a home. It is the
member app of Clear, a member-owned co-op in Inland Empire, California. It is invite-only: every
call to action is "Join the waitlist", and invites go out by email in the order people join.

- Saving: every $1 that sits in savings for 30 days earns 1 point (the match). Up to 1,500 points a month.
- Rent and bills paid through Clear on time: 2% of the payment as points, up to 3% with an on-time streak.
- Clear Visa: 1 point per $100 spent (1%).
- Clear Partners (member merchants, paid by Clear Pay QR): 3% as points. Founder's working number (Dec 2026), not yet final.
- Headline position for earning: every swipe counts (1% everywhere, 2% rent and bills, 3% at Clear Partners), not rent alone. Points from spending land when the cycle clears.
- At 15,000 points a member can apply for a Clear home. After signing, each point goes in at $1 toward it.
- Points have no cash value. Savings stay the member's money and can move back to cash any time.
- The card pays in a fixed order: your cash first, then your savings (free), then your cushion (a small
  point buffer that grows with each clean cycle). "Short before payday? Covered."
- Cycles, not due dates: every 30 days. Money landing in the account clears what was used, automatically.
  $0 late fees. Carried balances never compound. Two grace cycles a year from day one.
- Protections that unlock with points: Day 1 grace cycles · 1,500 home repair · 4,000 income · 8,000 deposit on a new place · 15,000 rent cover and the home.
- Member-owned: one member, one vote. A real bank account (account and routing numbers through Lithic). Savings on a public ledger.

Sample member for any app visual: D. Rivera. Card ends 4471. Available to spend $2,318.42.
4,812 of 15,000 points. Home date Jul 2029. Walgreens $84.20 and Shell $38.00, both from savings (free) while cash was empty before payday; the $400.00 cushion stays ready. Paycheck +$1,940.00 cleared $122.20 on its own. (A cushion only draws once savings run short, so never show it in use while savings hold money.)
Rent $1,650.00 on time = +33 points. Saved $500.00 = +500 points.

## Voice and copy rules

- Headlines are short, declarative, in the founder's voice: "Every dollar, closer to home." "Save $1. Get 1 point."
- One line of support copy under a headline. Two lines at most. No paragraphs anywhere on the homepage.
- Money always carries two decimals ($84.20, $0.00). Points are counts with no decimals (4,812 points).
- The verb for paying down what you used is "clear", never "pay off" or "repay".
- Never use emoji or Unicode symbols as icons (no arrows, checkmarks, stars as characters). Icons are inline SVG.
- Do not mention crypto, tokens, blockchain, APY, interest rates on savings, or investment returns.
- Do not name competitors on the page.

## The system (css/base.css — read it fully before you start)

- Ground: paper `#DFE3DE`. Dark bands: ink `#16211D`. At most one dark band in a row.
- Type: Bricolage (display, weight 800, tight tracking), Instrument (text), Plex Mono (small uppercase labels only).
  Use the scale tokens: `--t-hero`, `--t-d1`, `--t-d2`, `--t-d3`, `--t-lead`. Do not invent font sizes for headlines.
- Layout: `.wrap` (1280 max + gutters), `.section` for vertical rhythm. Every section opens with an `.eyebrow`
  label and a `.display` headline. Keep the same opener pattern across sections so the page has one rhythm.
- Accents: cobalt, green, amber. Pick ONE accent family per section, plus ink and paper.
- Shape rules (the founder cares about these):
  - Layout, panels drawn on the page, stickers: SHARP corners. The brand draws rules, not boxes.
  - Physical objects get soft corners: the phone (`.phone`), the card (`.ccard`), app UI tiles inside a phone,
    and a self-contained interactive widget that reads as a thing (use `--r-object`).
  - Buttons, chips and inputs are pills.
- Depth rules — two systems, never on the same element:
  - Sticker: hard ink offset (`--sh-sticker`), sharp corners. For annotations laid on the page.
  - Object: soft lifted shadow (`--sh-object`). For the phone and the card only.
- Components you must reuse rather than redraw: `.phone` + `.phone-screen.app` (author app UI at real
  390 x 844 size inside it, using the `.app` primitives), `.ccard` (the Clear Visa; see site/kit.html for its markup),
  `.sticker`, `.chip`, `.btn`, `.waitlist`, `.live`, `.eyebrow`, `.label`, `.fig`.
- Icons available as SVG symbols in shell.html: `#mark`, `#i-arrow`, `#i-check`, `#i-home`, `#i-nfc`, `#i-chip`.
  Add your own inline SVGs in your section if you need more: 1.6–1.8 stroke, round caps, 20x20 viewBox.

## Motion

GSAP 3 + ScrollTrigger are loaded globally (`window.gsap`, `window.ScrollTrigger`), registered in js/base.js.
- `data-reveal` on an element = rises 28px and fades in when it scrolls into view. `data-reveal-group` on a
  parent staggers its direct `data-reveal` children. Use these instead of writing your own reveal code.
- `data-parallax` on a stage + `data-depth="n"` on children = pointer parallax (desktop only), already wired.
- Your own section JS goes in js/<section>.js. Wrap it in an IIFE, wait for DOMContentLoaded, and bail out of
  decorative motion when `matchMedia('(prefers-reduced-motion: reduce)')` matches. Never move content that
  the reader needs to read while they read it. Ease `power3.out`, 0.6–1.0s. Nothing bounces.
- Floating idle motion on stickers is fine if subtle (≤ 10px, ≥ 5s period, out of phase between items).

## Responsive — non-negotiable

Design every section twice: at 1440 and at 390. Phone layouts are composed on purpose, not desktop pieces
stacked in a column. If an overlapping composition does not survive a narrow screen, draw a different
composition for phones (show/hide two versions with a media query if needed). Check 768 too.
- No horizontal overflow at any width. The screenshot script prints OVERFLOW-X if you cause it.
- Touch targets ≥ 44px. Text never below 12.5px on phones. Body copy 16–17px.
- Headlines must break into good lines at both widths. Use `<br class="...">` or spans if needed.

## Your workflow

Working directory: /home/claude/cm. Site root: /home/claude/cm/site.
1. Read this file, site/css/base.css, site/shell.html, site/css/shell.css, site/js/base.js, and look at shots/kit-1440.png.
2. Write ONLY your files: site/sections/<id>.html, site/css/<id>.css (scope every rule under `#<id>`), site/js/<id>.js if needed.
   Your section's root element is `<section id="<id>" ...>`. Do not edit base.css, shell.html, shell.css, base.js,
   build.py, shot.py or another designer's files. If you need a base change, put it in your report.
3. Build a preview: `python3 build.py <id> [<id2>]` → site/preview-<ids>.html.
4. Screenshot: `python3 shot.py site/preview-<ids>.html <name> --full` (1440 and 390, reduced motion, everything
   visible) and `--sel '#<id>' --full` for one section. Then LOOK at the PNGs with the Read tool. Use
   `--widths 768` for tablet and `--motion` to check the animated state.
5. Critique your own screenshots like an art director: alignment to the grid, spacing rhythm, type hierarchy,
   overlaps that touch text, contrast, anything that looks generic or templated. Fix and re-shoot.
   Do at least four full rounds. Do not stop at "works"; stop at "I would ship this".
6. Final report (keep it short): what you built, the decisions that matter, anything you need from the lead
   (base changes, shared assets), and the exact screenshot paths of your final 1440 and 390 shots.

## Sections and owners

Page order: hero, marquee, story (one pinned phone, four screens: Save, Spend, Clear, Earn; replaces card, cycles, rewards), save (the "When could you apply?" calculator), owned, join, footer. The card, cycles and rewards partials are retired. Header is the lead's (shell.html).

1. hero (Designer A) — The first screen. Eyebrow chip "Invite-only · Inland Empire first". H1 "Every dollar,
   closer to home." (`--t-hero`). One line: "Spend, save and earn points toward a home of your own."
   Inline `.waitlist` form + a small note "Invites go out in the order you join." The hero visual is the
   centrepiece: a real-feeling phone showing the member app Home (balance, home date tile with the points bar,
   an all-clear cycle tile, nav pill), with the Clear Visa and 2–3 stickers (points earned, rent on time,
   cycle cleared) arranged around it with depth and pointer parallax. Must look intentional on a phone screen.
   The hero should fill the first viewport on desktop with the visual starting above the fold.
2. marquee (Designer A) — A dark band ticker that scrolls continuously: "No late fees · No credit check to join ·
   Points on rent · Save $1, get 1 point · Short before payday? Covered. · Member-owned". Seamless loop,
   pauses on hover, static under reduced motion, edge fade.
3. save (Designer B) — "Save $1. Get 1 point." One line: "Your savings stay yours. The points go toward your home."
   An interactive home-date calculator: choose a monthly auto-save ($250 / $500 / $1,000 / $1,500), see the month
   you could apply for a home. months = ceil(15000 / min(amount, 1500)) + 1 (one month for points to arrive);
   date = today + months. Show the months as ONE single-line segmented bar (one segment per month, like a
   split-plan bar), never wrapping. Animate number and bar changes smoothly.
4. card (Designer C) — The Clear Visa. "Short before payday? Covered." (exactly two lines). Show the payment order
   cash → savings → cushion as a strong visual, and the card itself as the hero object with a "Walgreens $84.20 ·
   covered by your cushion" moment and a "Paycheck +$1,940.00 · cushion cleared" moment. Dark band section.
5. cycles (Designer B) — "No due dates. Just cycles." One line: "Every 30 days. Your paycheck clears it for you."
   A visual of one 30-day cycle (spend days, payday clears it, all clear by day 30) and three figures:
   $0 late fees · 2 grace cycles a year · never compounds — laid out as one tidy unit, not loose numbers.
6. rewards (Designer C) — "Paying rent finally counts." Big-number rate tiles: Save 1:1 · Rent and bills 2% ·
   Clear Visa 1% · $1 per point toward your home. Then "What points unlock": five stops along a track
   (Day 1 Grace · 1,500 Repairs · 4,000 Income · 8,000 Deposit · 15,000 Home) with a "You · 4,812" marker.
   One word per stop. No sentences.
7. owned (Designer D) — "Owned by the people who use it." Three badges on ONE row at desktop: Real bank account ·
   Public ledger · 1 member, 1 vote. A visual of membership (e.g. members as votes, you highlighted). Minimal words.
8. join (Designer D) — The closing call to action. "Get in line." + `.waitlist` + "Invites go out by email, in the order you join."
   Make it a memorable final moment, not an afterthought.
9. footer (Designer D) — Not a generic link farm and NOT a giant wordmark (rejected as overused). The founder liked
   a bento board of cells with the waitlist drawn as a ticket. Columns: App (Card, Rewards, Earn, Safety), Help
   (Questions, Contact us, Sign in), The co-op (useclear.org, Housing, For shops), Legal (Terms, Privacy, Card
   agreement, Points terms). A "what's live" strip: Member app · Clear Visa · Merchant app (Invite-only) and
   Protocol (Open source). Disclosures, verbatim:
   "Clear is a financial technology company, not a bank. Accounts and cards are provided through Lithic and Bridge and their partner banks.
   The Clear Visa card is issued by a Lithic partner bank under a license from Visa U.S.A. Inc."
   Name Lithic and Bridge, not a single bank: they use several partner banks. Never put "Member FDIC" next to Lithic, Bridge or Clear.
   "Savings are held as CLRUSD, backed one for one by USDC, and are not FDIC insured. Points have no cash value and
   can't be withdrawn, sold or transferred; they count toward a Clear home. Point is offered state by state, on the
   terms shown in the app before you draw. Figures and screens are illustrations, not quotes or offers."
   The footer root is `<footer id="footer" ...>` in site/sections/footer.html.


## Ruled rows (founder's rule, repeated)
- Any row of figures, steps or facts set on a rule gets BOTH a top and a bottom rule, with the content centred vertically between them. Never a top rule alone.

## Info cards on coloured sections (founder's call, Dec 2026)
Cards that hold words (ways to contact us, the reserve) are SQUARE and SHARP: no radius, no drop shadow,
a 1px outline in the section's ink at ~30% (light on dark fields), a faint tint of paper over the field,
header / main / footer with full-width rules. Rounded, shadowed objects are for physical things only
(phones, the card, tickets, app panels).

## Icons (Dec 2026)
IBM Carbon icons (@carbon/icons, 32px grid, filled glyphs) for everything outside the app screens. Pairs with IBM Plex Mono.
Inline them as <svg viewBox="0 0 32 32" class="ci">…</svg>; base.css forces fill: currentColor on .ci, overriding section stroke rules.
Shared symbols: #i-arrow (Carbon arrow--right), #ci-check, #ci-home. App screen mocks keep their own icons to match the app.
Never Lucide / Heroicons / Feather / Tabler.
