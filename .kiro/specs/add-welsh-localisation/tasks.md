# Tasks: Add Welsh (cy) as the sixteenth language

Work on a branch `feature/localise-cy` opened from `main`, rebase as `main` moves, one pull request at the end. Run commands from `/Users/giorsi/Development/kiro/lumoxia-web`. Tests and checks are updated before the code they cover. "Req" refers to a bullet or decision in `requirements.md`; "Design" to a section of `design.md`. Dependencies are listed per task.

- [ ] 1. Branch and facts. Depends on: none.
  - Create `feature/localise-cy` from `main`.
  - Read-only: check whether `ios/UrGame/Localisation/Localizable.xcstrings` on the app branch `feature/welsh-localisation` of `/Users/giorsi/Development/kiro/royalgameofurl_mobile_app` has `cy` strings (`git show feature/welsh-localisation:ios/UrGame/Localisation/Localizable.xcstrings`; never checkout or write there). Note the result in the PR. (Req Decision 5, Design "App terms")
  - Check whether Google publishes a Welsh Google Play badge; note the result. (Req badges bullet)
  - Done when: branch exists and both facts are noted.

- [ ] 2. Tests first: update expectations for 16 languages so they fail before the code changes. Depends on: 1.
  - `scripts/test_check.py`: `PINNED` gains `cy`; confirm the "extra language" case appends a code that is not pinned.
  - `scripts/test_build.py`: every language count to 16 (menu, hreflang plus `x-default`, sitemap alternates, `<loc>` 80), badge-digest and locale mapping (`cy` resolves to English badges), a Welsh case (`html lang="cy" dir="ltr"`, `og:locale cy_GB`, self-canonical, menu link with `lang="cy" hreflang="cy"`, five Welsh pages).
  - `scripts/test_detect.js`: `codes` gains `cy`; cases `cy`, `cy-GB`, `?lang=cy`, `['cy','en']`.
  - Done when: the three test files run and fail only on the new expectations. (Req checks bullet, Design "Tests", "Detection")

- [ ] 3. Register the language. Depends on: 2.
  - `i18n/languages.json`: append the `cy` entry (Design "Language data").
  - `scripts/check_i18n.py`: `PINNED_CODES` gains `cy`; `PENDING_APP_CODES` unchanged. (Req Decision 1)
  - `scripts/build.py`: `cy` in `APPSTORE_BADGE["english_for"]`; Play badge per task 1 (`english_for` with height 60, or `cy.png` entry). (Req badges bullet)
  - Done when: `python3 scripts/check_i18n.py` reports only the missing `cy.json` and `app-terms.json` entry.

- [ ] 4. Translate `i18n/strings/cy.json` in chunks. Depends on: 3. Start the file as a copy of `en.json` keys, then fill in order, running `python3 scripts/check_i18n.py` after each chunk (untranslated chunks still hold English so parity holds).
  - [ ] 4.1 Chunk A: site chrome, nav, hero, home page sections (everything before the FAQ keys), `game.*` including `game.b3` (now the app's count, sixteen, per the owner's later ruling). (Req strings bullet, tone bullet, `game.b3` bullet)
  - [ ] 4.2 Chunk B: FAQ and the support page keys.
  - [ ] 4.3 Chunk C: privacy page keys and age-suitability keys.
  - [ ] 4.4 Chunk D: Terms keys (`terms.*`), with `terms.meta` ending in the English-prevails sentence, all eight Apple points kept, and the "Last updated" date in Welsh (month name e.g. `Rhagfyr`). Then set `"_review": "unreviewed"`.
  - Rules for all chunks: polite `chi`, neutral standard written Welsh, one form per key, no plural variants, solo-studio voice (no "we/our", no employer or job titles), `Lumoxia.Art`, no em or en dashes, identical tags, links and tokens, `<bdi>` where `en.json` has it.
  - Done when: `python3 scripts/check_i18n.py` passes for `cy` strings (87 keys, same as `en.json`).

- [ ] 5. App terms. Depends on: 3 (and 1 for the source decision).
  - `i18n/app-terms.json`: add `cy` with every key the other entries have. Use the app's Welsh if task 1 found it; otherwise draft and record every drafted key for task 7.
  - Done when: `check_i18n.py` reports no missing `app-terms` keys for `cy`. (Req app-terms bullet, Design "App terms")

- [ ] 6. Build and commit generated pages. Depends on: 4, 5.
  - `python3 scripts/build.py`; confirm `cy/index.html` and `cy/royal-game-of-ur/{privacy,support,terms,age-suitability}/index.html` exist; `sitemap.xml` has 80 `<loc>` and a `cy` alternate on every entry; the diff of an existing page (for example `fr/index.html`) changes only the hreflang line and the menu item.
  - Run `python3 scripts/check_i18n.py`, `python3 scripts/test_build.py`, `python3 scripts/test_check.py`, `node scripts/test_detect.js`, `python3 scripts/build.py --check`; all pass. If `test_english_growth_under_15kb` fails, raise the budget with the reason stated (Req growth bullet).
  - Done when: all five commands pass. (Req generated pages, hreflang, menu, `html lang` bullets)

- [ ] 7. Docs. Depends on: 5 (flagged keys) and 4.
  - `README.md` and `i18n/README.md`: sixteen languages, Cymraeg listed after 한국어, "the other fifteen files", Files table, `--app-repo` note that `cy` is reported missing until the app's Welsh branch merges, Review status section naming Welsh and the read-first keys (`terms.licence`, `terms.warranty`, `terms.liability`, `terms.law`), a "Welsh app wording" subsection listing every drafted `app-terms` key, and the unreviewed-translation notice covering Welsh.
  - `assets/badges/README.md`: Welsh uses the English App Store badge (like `ar`, `hi`) and the Play outcome from task 1.
  - Done when: grep finds no stale "fifteen" or "fourteen" outside history text. (Req docs bullets)

- [ ] 8. Glyph and layout check in a real browser. Depends on: 6. Serve with `python3 -m http.server 8000 --bind 127.0.0.1`.
  - Fetch the Google Fonts CSS for Cinzel and Inter and check that `latin-ext` `unicode-range` covers U+0175 and U+0177; screenshot a test string with all Welsh diacritics in heading and body styles with `lang="cy"`.
  - If Cinzel or Inter lack the glyphs: add the `welsh` fontSet (Noto Serif headings) in `FONT_FAMILIES`, `languages.json` (`cy.fontSet` = `welsh`), `styles.css` (`html.fs-welsh`, `.brand span`, letter-spacing rules) and `test_build.py` assertions; rebuild; rerun task 6 checks. (Req fonts bullet, Decision 2, Design "Fonts")
  - Screenshots of `/cy/` at 320, 375 and 768 px: language menu fits with no horizontal overflow, headings and FAQ text render all diacritics, no digraph split or hyphenated, uppercase headings correct. Also open `/` with browser language `cy-GB` to confirm the redirect and `?lang=en` still keeps English.
  - If headless Chrome or Playwright crashes in the sandbox, record only the static checks done and mark this task blocked for a human; do not report it done.
  - Done when: screenshots saved under the PR notes and the font decision is recorded.

- [ ] 9. Final verification, pinned to a commit. Depends on: 6, 7, 8.
  - On the final commit (record `git rev-parse HEAD`), rerun `python3 scripts/check_i18n.py`, `python3 scripts/test_build.py`, `python3 scripts/test_check.py`, `node scripts/test_detect.js`, `python3 scripts/build.py --check`, and `git status` clean after a rebuild.
  - Write the results into the PR description with the commit SHA, say that they were run on that commit and must be repeated if `main` moves, and state which checks were real browser runs and which were static only.
  - Done when: all commands pass on the recorded SHA.

- [ ] 10. Pull request. Depends on: 9. Push `feature/localise-cy`, open a PR titled "Add Welsh (Cymraeg)" with the body from task 9, wait for CI (`.github/workflows/check.yml`, including the generated-pages check) and review, address comments, rebase. A human merges.
