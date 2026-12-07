# Requirements: Mobile site fails to render the navbar

**Status: requirements drafted from the EARS list posted on GitHub issue #31 (Lumoxia/lumoxia-web). Awaiting owner approval.**

## Problem

At viewport widths of 760px or less, `styles.css` hides the section links (`.nav-links { display: none; }`) and provides no replacement. On a phone the header shows only the brand and the language menu, so visitors cannot reach Mission, the game, Music, About or Contact from the header. The same rule affects the privacy, support, terms and age-suitability pages, whose header links go to the game section and the legal pages.

## Glossary

- *Narrow viewport*: a viewport width of 760px or less.
- *Section links*: the links inside `.nav-links` on a page (on the home page Mission, the game, Music, About and Contact; on the other pages the game, Privacy, Support and Terms), in the page language.
- *Menu control*: the button in the header that opens and closes the section links on a narrow viewport.

## Requirements (EARS)

1. While the viewport is narrow, the site header shall provide access to every section link.
2. While the viewport is narrow, the site header shall present the section links behind a menu control that is visible in the header.
3. When the user activates the menu control, the site shall display the section links.
4. When the user selects a section link from the menu, the site shall scroll to that section and close the menu.
5. When the user activates the menu control while the menu is open, the site shall close the menu.
6. While the section menu is open, if the user opens the language menu, the site shall close the section menu, and while the language menu is open, if the user opens the section menu, the site shall close the language menu, so that only one menu is open at a time.
7. While the viewport is wider than 760px, the site header shall display the section links inline as it does today, without the menu control.
8. The menu control shall be operable by keyboard and shall expose an accessible name in the page language and its expanded or collapsed state to assistive technology.
9. The site shall present the same navigation behaviour on the English page and on every localised page (fr, es, de, ar, zh, it, hi, tl, tr, ru, he, pt, ja, ko, cy), 16 languages in all, and on every page type (home, privacy, support, terms, age suitability).
10. Where the page language is right to left (ar, he), the site shall mirror the header layout and the menu placement.
11. If a localised section link label is longer than the available width, then the site shall wrap it without horizontal overflow at viewport widths down to 320px.
12. The site shall present the menu without requiring JavaScript.

## Acceptance checks

- At 320, 375 and 768px the header shows the brand, the menu control and the language menu with no horizontal scroll, and every section link is reachable.
- Above 760px the header is unchanged.
- Arabic and Hebrew pages render the header mirrored with a working menu.
- Generated pages are rebuilt from `templates/` with `python3 scripts/build.py`, `python3 scripts/build.py --check` passes, and a test in `scripts/test_build.py` asserts the menu control is present on every language page of every page type.
- No change to English copy, to the other pages' content, or to the language menu behaviour.
