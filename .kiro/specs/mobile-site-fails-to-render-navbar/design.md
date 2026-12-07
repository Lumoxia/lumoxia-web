# Design: Mobile site fails to render the navbar

**Status: draft, awaiting owner review. Requirements are in `requirements.md`.**

## Current structure

Every template (`templates/index.html`, `age.html`, `privacy.html`, `support.html`, `terms.html`) has `<nav class="nav">` containing the brand link, a `<div class="nav-links">` of plain anchors, and `{{langmenu}}`, which `scripts/build.py` (`langmenu()`) expands into a `<details class="lang" data-lang-menu>` of real links. `assets/lang.js` adds Escape, outside click and arrow keys to the language menu only. Below 760px `.nav-links { display: none; }`.

## Options considered

| Option | What it is | For | Against |
|---|---|---|---|
| A. `<details>` section menu (recommended) | A second `<details class="nav-menu">` beside the language menu, shown only on narrow viewports, holding the same links | Matches the existing language control, works without JavaScript (req. 12), keyboard and screen reader support from the element itself, small change | Needs one new translated label string |
| B. Always-visible wrapping link row | Let `.nav-links` wrap onto a second header row | No new control or string | Header grows to two or three rows in long-label languages (de, ru), eats vertical space on a sticky header, fails req. 2 |
| C. JavaScript drawer | Hamburger toggling an off-canvas panel | Familiar pattern | Breaks req. 12, more code and test surface, focus trapping to get right |

## Design (option A)

**Markup.** Each template keeps its `.nav-links` div unchanged for wide screens, and gains a menu element before `{{langmenu}}`. To avoid duplicating the link list in five templates, the build expands a new token `{{navmenu}}` from the template's own links:

- `build.py` gains `navmenu()`, which takes the already expanded `.nav-links` anchors of the page and renders
  `<details class="nav-menu" data-nav-menu><summary class="nav-menu-button" aria-label="{{attr:nav.menu}}" title="{{attr:nav.menu}}"><span class="nav-menu-icon" aria-hidden="true"></span></summary><ul class="nav-menu-list"><li><a ...></li>...</ul></details>`.
- Simplest implementation: each template wraps its links once, e.g. `{{navlinks}} ... {{/navlinks}}`, and the build emits both the inline `.nav-links` div and the `<details>` from the one list. (Task phase picks the exact token syntax; the constraint is one list per page, so the two cannot drift.)
- The `<summary>` has no `aria-expanded` of its own; `<details>` exposes expanded state natively, and `lang.js` mirrors `open` to `aria-expanded` for assistive technology that needs it (req. 8).

**CSS (`styles.css`).**

- `.nav-menu { display: none; }` by default; in the existing `@media (max-width: 760px)` block, `.nav-links { display: none; }` stays and `.nav-menu { display: block; }` is added. Above 760px the header is untouched (req. 7).
- `.nav-menu-button` reuses the `.lang-button` size and border (44px target) with a three-line icon drawn in CSS (`.nav-menu-icon` pseudo-elements), so no image or font is added.
- `.nav-menu-list` reuses the `.lang-list` panel look (position, background, border, shadow, `max-height` with scroll) and `inset-inline-end: 0`, so right-to-left pages mirror automatically through logical properties (req. 10). Items use the 44px `.lang-option` rhythm; text wraps with `overflow-wrap: anywhere` and the panel has `max-width: calc(100vw - 32px)` so long German or Russian labels never overflow at 320px (req. 11).
- Header order on narrow screens: brand at the start, then the menu button, then the language button, with `margin-inline-start: auto` on the menu so the controls sit together at the end. The existing `.nav-links { margin-inline-start: auto; }` rule moves to a shared selector.

**Behaviour (`assets/lang.js`, progressive enhancement).** Without JavaScript both menus work as native `<details>`; selecting an in-page anchor leaves the `<details>` open, which the script fixes. With JavaScript:

- Selecting a link inside `[data-nav-menu]` closes it (req. 4). The page-internal `#hash` links then scroll as normal.
- Opening either menu closes the other (req. 6), via the existing `toggle` event.
- Escape, outside click and focus-out close the section menu with the same handlers as the language menu; arrow keys move between links (req. 5, 8). The code is factored so one function wires both menus rather than copying the block.

**Strings.** One new key `nav.menu` ("Menu") is added to all 16 `i18n/strings/*.json` files, as an accessible name only (not visible text). Per `i18n/README.md`, the non-English values are drafts: they are added to the `_review` list of each file, and `scripts/check_i18n.py` already enforces key parity. Proposed values: en Menu, fr Menu, es Menú, de Menü, ar القائمة, zh 菜单, it Menu, hi मेनू, tl Menu, tr Menü, ru Меню, he תפריט, pt Menu, ja メニュー, ko 메뉴, cy Dewislen.

**Generated output.** `python3 scripts/build.py` regenerates every page (home plus four legal pages, 16 languages: 80 pages) and `sitemap.xml` is unaffected. The English page growth budget (`test_english_growth_under_15kb`) is checked; the extra markup is a few hundred bytes.

## Test design

- `scripts/test_build.py`: for every language and page type, the page contains exactly one `data-nav-menu` details, its list has the same hrefs in the same order as the `.nav-links` div, the summary has a non-empty `aria-label` equal to the language's `nav.menu`, and there is no inline `style` or script dependency.
- A CSS test in the existing style (`test_listen_styles`, `test_store_styles` pattern) asserts that the 760px block hides `.nav-links` and shows `.nav-menu`, and that wider screens hide `.nav-menu`.
- `scripts/check_i18n.py` and `scripts/test_check.py` pass with the new key.
- Visual check (not in CI): headless Chrome screenshots at 320, 375 and 768px for en, de, ru, ar and he on the home page and one legal page, menu closed and open, confirming no horizontal overflow and mirrored placement in ar and he. Results are pinned to the commit they ran on.

## Out of scope

The hand-written, English-only story page (`story/index.html`) has its own header, which keeps its four links at every width, so it is not affected and is not changed. No redesign of the header, no change to the language menu's look or behaviour, no change to desktop layout, no new visible text, no change to English copy beyond the new accessible-name string.

## Decisions for the owner

1. **Approach:** option A (details menu). Recommended; B and C rejected as above.
2. **Menu label:** accessible name only, no visible "Menu" text next to the icon. Recommended, since the control sits beside the two-letter language button and the icon is universal; the alternative is an icon plus visible word, which costs width in long languages.
3. **Translations:** draft the 15 non-English values as proposed above and mark them unreviewed, consistent with the site's existing policy.
