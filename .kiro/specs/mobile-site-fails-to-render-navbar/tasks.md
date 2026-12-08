# Tasks: Mobile site fails to render the navbar

**Status: approved by the owner. Requirements and design (option A, `<details>` section menu, icon with accessible name only, 16 languages) are approved.**

Branch: `fix/mobile-navbar`, opened in the main repo from current `origin/main`. Rebase often. Open a pull request that closes #31; do not merge without the owner.

## Tasks

1. [ ] **Branch and baseline.** Create `fix/mobile-navbar` from `origin/main`. Run `python3 scripts/build.py --check`, `python3 scripts/check_i18n.py`, `python3 scripts/test_build.py`, `python3 scripts/test_check.py` and `node scripts/test_detect.js`; record that they pass before any change (requirements 9).
2. [ ] **Tests first.** In `scripts/test_build.py` add failing tests for: every language (16) and page type (5) has exactly one `data-nav-menu` details; its hrefs equal the `.nav-links` hrefs in the same order; its summary `aria-label` equals the language's `nav.menu`; the 760px CSS block hides `.nav-links` and shows `.nav-menu` while wider screens hide `.nav-menu` (requirements 1, 2, 7, 8, 9).
3. [ ] **Strings.** Add `nav.menu` to all 16 `i18n/strings/*.json` with the design's values (cy: Dewislen), rely on each file's existing file-level `_review: unreviewed` flag, and make `scripts/check_i18n.py` and its tests pass (requirement 8).
4. [x] **Build.** As built, `scripts/build.py` `add_navmenu` post-processes each rendered page and emits the `<details class="nav-menu" data-nav-menu>` from the page's own inline `.nav-links` anchors, so no template changed (requirements 1, 2, 9, 12).
5. [ ] **CSS.** In `styles.css` add `.nav-menu`, the button with its CSS-drawn icon, and the list reusing the language panel look with logical properties; show it inside the existing 760px block; wrap long labels and cap the panel width (requirements 7, 10, 11).
6. [ ] **Behaviour.** In `assets/lang.js` factor the language menu handlers into one function wired to both menus: close on link select, Escape, outside click and focus-out; opening one menu closes the other; mirror `open` to `aria-expanded`. Check it still works without JavaScript (requirements 4, 5, 6, 8, 12).
7. [ ] **Regenerate.** Run `python3 scripts/build.py`; commit the generated pages (80 files plus the home pages) and confirm `--check`, the English growth budget and all five checks from task 1 pass.
8. [ ] **Visual check.** Headless Chrome screenshots at 320, 375 and 768px for en, de, ru, ar, he and cy, home page and one legal page, menu closed and open; confirm no horizontal overflow and mirrored placement in ar and he. Store them outside the repo and pin the result to the commit they ran on. A tap path in a real browser also confirms a link closes the menu (requirements 3, 4, 10, 11).
9. [ ] **Pull request.** Commit with messages from files, push the feature branch, open the PR "Show the section links in a menu on narrow screens" with `Closes #31`, the test results and screenshot results pinned to the commit. Move the issue to in progress when work starts.
10. [ ] **Review.** Wait for the review, validate each comment first-hand, fix what holds, rebase, and leave the merge to the owner.

## Out of scope

No header redesign, no change to the language menu look or behaviour, no change to desktop layout or English copy, no change to `story/index.html`.
