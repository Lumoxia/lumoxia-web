# Design: Add Welsh (cy) as the sixteenth language

## Overview

No new mechanism. Welsh goes through the existing generator: one entry in `i18n/languages.json`, one strings file, one `app-terms.json` entry, and the registrations the checklist in `requirements.md` lists. `scripts/build.py` regenerates every page; the generated files are committed. Everything below is a delta against the pipeline described in `.kiro/specs/localise-the-website-in-exactly/design.md` and the Turkish/Russian/Hebrew/Portuguese change.

Rulings recorded in `requirements.md` (2026-12-05): the apps are assumed to ship Welsh before the site is published (so `cy` is a normal pinned app language, not pending); polite `chi`, neutral standard Welsh; app terms drafted and flagged; Noto Serif fallback if Cinzel/Inter lack `ŵ ŷ`.

## Language data

Append to `i18n/languages.json` after `ko`:

```json
{"code": "cy", "htmlLang": "cy", "label": "Cymraeg", "short": "CY", "dir": "ltr", "fontSet": "latin", "ogLocale": "cy_GB"}
```

`fontSet` is `latin` unless the glyph check (below) fails, in which case it becomes `welsh`.

## Pinned language list and app comparison (Decision 1)

- `scripts/check_i18n.py`: `PINNED_CODES` gets `cy` (16 codes, `cy` last). `PENDING_APP_CODES` is left as `{"tr","ru","he","pt","ja","ko"}`, so `cy` is compared with the app like the first nine.
- Consequence to document: the `--app-repo` comparison against the app's `LocaleInfo.all` reports `cy` missing until the app's Welsh branch (`feature/welsh-localisation`) is merged. This is expected before the app release and is stated in `i18n/README.md`; it is not hidden with `PENDING_APP_CODES`. CI cannot read the private app repo, so CI is unaffected.
- `scripts/test_check.py`: `PINNED` gets `cy`; the "extra language" case must still append a code that is not pinned (check it still uses one).
- `i18n/README.md`: count words become sixteen / "the other fifteen files"; `cy` is listed with the app languages; the "site is ahead of the app" sentence is unchanged (still the six).

## Fonts and the glyph check (Decision 2, ruling 4)

Default: `latin` set, Cinzel (headings) and Inter (body), `FONT_FAMILIES` unchanged. Cinzel is the risk: it is an all-caps-style display face and may lack `ŵ ŷ` (Latin Extended-A). Inter covers them.

Glyph check procedure (task 8, uses the built pages served locally, Playwright/headless Chrome):
1. Render a test string with every Welsh diacritic (`ŵ Ŵ ŷ Ŷ â ê î ô û á é í ó ú à è ì ò ù ä ë ï ö ā`) in the heading and body styles, with `lang="cy"`.
2. Pass condition: the Google Fonts stylesheet for Cinzel and Inter lists a `latin-ext` unicode-range covering U+0175 and U+0177, and the screenshot shows them in the same face (no box, no mismatched system serif). Fetch the stylesheet CSS and inspect the `unicode-range` as the objective test; the screenshot is the visual confirmation.
3. If either font lacks the glyphs, apply the fallback below.

Fallback (only on failure): new `fontSet` `welsh`, modelled on `cyrillic`:
- `scripts/build.py`: `FONT_FAMILIES["welsh"] = "Noto+Serif:wght@500;600;700&family=Inter:wght@400;500;600"` (and `&subset=latin-ext` if the existing `fonts()` code passes subsets for other sets; follow what `cyrillic` does). `languages.json` `cy.fontSet` becomes `welsh`.
- `styles.css`: `html.fs-welsh` rules next to `html.fs-cyrillic` (headings in Noto Serif, same weights), plus the `.brand span` wordmark and letter-spacing rules that `fs-cyrillic` has. The `LUMOXIA` wordmark keeps Cinzel (ASCII only).
- Tests: `test_build.py` asserts the `fs-welsh` class and the Noto Serif font link on `/cy/`.

Digraph and case handling (all outcomes): no `hyphens: auto` and no `word-break` rule applies to `lang="cy"` (the site sets none; verify with grep). `text-transform: uppercase` on Welsh headings is checked visually; Welsh uppercases digraphs letter by letter (`LL`, `CH`), which is correct, and `ŵ` becomes `Ŵ` with the browser's `cy`-agnostic rule, so no special casing is needed. Record the result in the verification task.

## Strings (`i18n/strings/cy.json`)

- Same 87 keys as `en.json`, same tags and tokens, no em or en dashes, `"_review"` is the string `unreviewed` plus the flagged-key list described below (the file keeps `_review` as the only underscore key, like the others; the per-key flags go in `i18n/README.md` under Review status, as for `ja` and `ko`, if `_review` must stay a plain string; the implementer follows the existing files' shape).
- Style: polite `chi`; neutral standard written Welsh; one form per key (no plural machinery), counts rephrased; solo-studio voice, no "we/our"; `Lumoxia.Art` where the other languages use it.
- `game.b3` ("Nine languages") states the app's language count; SUPERSEDED (owner, 2026-12-05): sixteen in all 16 files, as counted in the app's `LocaleInfo.all`.
- "Last updated" date: Welsh month name in the same format as the other languages.
- Terms: `terms.meta` ends with the English-prevails sentence; all eight Apple points kept; `terms.licence`, `terms.warranty`, `terms.liability`, `terms.law` listed as read-first keys in the Review status section.
- Translation is done in chunks (see tasks 4.1 to 4.4) so each chunk stays reviewable and no single pass has to hold all 87 keys. A key-parity run after each chunk catches drift early.

## App terms (`i18n/app-terms.json`, Decision 5)

Add `cy` with every key the other entries have. Procedure: read-only check of `ios/UrGame/Localisation/Localizable.xcstrings` on the app branch `feature/welsh-localisation` for `cy` entries (`git show feature/welsh-localisation:<path>`, never checkout, never write). If present, copy those strings. If absent (state on 2026-12-05: absent), draft them and flag every drafted key in the Review status section of `i18n/README.md` (a "Welsh app wording" subsection like "Japanese and Korean app wording"). `sync_app_terms.py` can then refresh them once the app ships.

## Badges (requirements, badges bullet)

- `scripts/build.py`: add `"cy"` to `APPSTORE_BADGE["english_for"]` (Apple has no Welsh badge; same as `ar`, `hi`).
- Google Play: check whether Google publishes a Welsh badge. Expected: not. Then add `"cy"` to `PLAYSTORE_BADGE["english_for"]`, use `en.png`, height 60. If one exists, add `assets/badges/google-play/cy.png`, its `height` entry and measured margin row.
- `assets/badges/README.md` records both outcomes.
- `test_build.py`: badge-digest count of 15 becomes 16 distinct locale mappings (the number of *distinct files* only changes if a Welsh Play badge file exists; the implementer reads the test and updates it to match what the build does) and the locale mapping asserts `cy` resolves to `en` files.

## Detection (`assets/lang-detect.js`)

No code change expected; the code list is generated into the inline script from `languages.json` and the existing `split('-')` reduces `cy-GB` to `cy`. `scripts/test_detect.js`: `codes` gains `cy`; add cases `cy`, `cy-GB`, `?lang=cy`, and `['cy','en']` resolving to `cy`.

## Tests

`scripts/test_build.py`: every place that counts languages (menu entries 16, hreflang alternates 16 plus `x-default`, sitemap alternates 16 per page, `<loc>` 75 to 80) is updated; add a Welsh case (`<html lang="cy" dir="ltr">`, `og:locale` `cy_GB`, self-canonical, menu link `lang="cy" hreflang="cy"`, five Welsh pages exist). `test_english_growth_under_15kb` is run; if the extra hreflang line and menu item exceed it, raise the budget with the reason in the commit message.

## Generated output

`python3 scripts/build.py` writes `cy/index.html` and four pages under `cy/royal-game-of-ur/`, regenerates all existing pages (new hreflang line and menu item only) and `sitemap.xml`. Review the diff of an existing page to confirm only those lines changed. `build.py --check` must pass.

## Verification

Static: the four check commands from `requirements.md` plus `build.py --check`. Visual: screenshots of `/cy/` at 320, 375 and 768 px (menu fits, no overflow, no wrapped digraphs mid-word, glyph check strings render). Recorded in `tasks.md` task 9 pinned to the commit SHA they ran on, and distinguishing real browser runs from static checks. If headless Chrome or Playwright crashes in the agent sandbox (as in the Turkish/Russian change), that task is marked blocked for a human rather than reported done.

## Risks

- Cinzel lacking `ŵ ŷ` (handled by the fallback).
- AI Welsh draft quality, especially legal Terms wording: shipped `unreviewed` by decision, covered by the English-prevails sentence.
- `--app-repo` reports `cy` missing until the app branch merges (documented, expected).
- Drafted app terms may differ from the app's final Welsh: flagged for re-sync.
