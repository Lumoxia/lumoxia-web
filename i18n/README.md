# Translations

The site is available in sixteen languages: the nine of the app *The Royal Game of Ur*, in the app's order, then six
the site added first, then Welsh:
English, Français, Español, Deutsch, العربية, 中文, Italiano, हिन्दी, Tagalog, Türkçe, Русский, עברית, Português, 日本語, 한국어, Cymraeg.

The app's `LocaleInfo.all` in `ios/UrCore/Sources/UrCore/Localisation/Localisation.swift` in the app repository defines
the first nine. The site is ahead of the app for Turkish, Russian, Hebrew, Portuguese, Japanese and Korean, so the app-repo comparison below
reports those six as missing from the app until the app ships them. Welsh (`cy`) is a normal app language here, not one of the pending six: the app's Welsh is on its `feature/welsh-localisation` branch (Lumoxia/Royal-Game-of-Ur-iOS#102), so `--app-repo` reports `cy` missing until that branch merges, and `sync_app_terms.py` cannot refresh their entries in
`app-terms.json` (they are drafted by hand). The app repository is private, so CI cannot read it. On your own machine:

```bash
python3 scripts/check_i18n.py --app-repo ../royalgameofurl_mobile_app
```

## Files

| File | What it is |
|---|---|
| `languages.json` | The sixteen languages: code, `lang` tag, native name, short label, direction, font set |
| `strings/<code>.json` | Every translatable string for one language. `en.json` is the source. Keys starting with `_` are notes |
| `app-terms.json` | The app's own wording (name, Single Player, 2 Players, Stats, ...) per language |
| `../templates/` | The page templates |

The generated pages (`/`, `/fr/`, `/ar/`, ...) are committed. Do not edit them by hand.

## Changing a string

1. Edit the key in `strings/en.json` and in the other fifteen files (keys must match everywhere).
2. Run `python3 scripts/build.py`.
3. Run `python3 scripts/check_i18n.py` and `python3 scripts/test_build.py`.
4. Commit the strings and the generated pages together.

Strings may contain a few inline tags (`<a href>`, `<strong>`, `<small>`, `<bdi>`) and the tokens `{{base}}` (path to the
language's root) and `{app:key}` (the app's own wording from `app-terms.json`). Tags and tokens must match English.
Em dashes and en dashes are not allowed.

The Age Suitability page uses `meta.age.*`, `age.*` and `footer.age`; its two inline links (to the Privacy and Support pages) keep `{{base}}` and translate only the link text. The page states no age rating, only what the app contains.

The Terms of Service page uses `meta.terms.*`, `terms.*`, `nav.terms` and `footer.terms`, and the one-line pointers `privacy.terms.p` and `age.terms.p`. The tokens `{{publisher}}` and `{{noticeemail}}` (set in `scripts/build.py`) must stay in the strings that use them and are never translated. The page is in English first and every translation says the English text prevails. Every translated `terms.meta` ends with a sentence saying the translation was made automatically and that English prevails; English has none. A reviewer should read these keys first, because they carry legal force: `terms.licence`, `terms.warranty`, `terms.liability`, `terms.law` and `terms.apple` (Apple requires its eight points, so none may be dropped).

The store badges in the game section use `game.now` (the ribbon on the phone, which names iOS and Android), `game.store.link` and `game.play.link` (the accessible names of the App Store and Google Play badge links, keeping `{app:title}`) and, around them, `game.eyebrow`. The Contact band names both stores in `contact.h`. "iOS", "Android", "App Store" and "Google Play" stay in Latin script. The listing URLs and the badge files are in `scripts/build.py`, `assets/badges/app-store/` and `assets/badges/google-play/`.

The Music section uses `nav.music` and `music.*`; the Patreon footer link uses `footer.patreon`. "Patreon", "Instagram" and "X" are not translated; the Instagram and X footer links are hardcoded in the template like "GitHub". The URL itself is not in the strings: it is the `{{patreon}}` token. The album's service links are built by `scripts/build.py`: `music.link` is the accessible name of each link and must keep `{{album}}` and `{service}` (replaced by the album title and the service name, neither translated). `footer.music` is the vendors' credit line and stays in English.

To refresh `app-terms.json` after the app's strings change:
`python3 scripts/sync_app_terms.py --app-repo ../royalgameofurl_mobile_app`.

## Japanese and Korean app wording

`app-terms.json` entries for `ja` and `ko` are drafted by hand, because the app does not ship these languages yet. The FAQ and
privacy copy quote them as the app's real labels (Rules, Stats, Single Player, shake to roll, the app title). When the app adds
Japanese or Korean, run `scripts/sync_app_terms.py`, remove the code from `PENDING_APP_CODES` in `scripts/check_i18n.py`, and
re-read the pages that quote these terms, including the "Settings, Apps" path on the support page.

## Welsh app wording

`app-terms.json` `cy` is copied from the app's Welsh on `feature/welsh-localisation` (Lumoxia/Royal-Game-of-Ur-iOS#102, open when this was written), all ten keys, with none drafted by hand. The app wording may change before that branch merges: run `scripts/sync_app_terms.py` then and rebuild. The app writes to the player informally (`Rho`), the site uses the polite `chi`; the quoted labels are the app's own.

## Review status

The translations were drafted with AI assistance and have **not** been reviewed by native speakers. Each file records this
in its `_review` key (`unreviewed`). When a native speaker has checked a language, change it to
`reviewed by <name>, <date>`.

Welsh (`cy`) is `unreviewed` like the others. A Welsh reader should read first `terms.licence`, `terms.warranty`, `terms.liability` and `terms.law`, which carry legal force. `game.b3` says "Sixteen languages" in every language: it is the number of languages in the app's `LocaleInfo.all` on `feature/welsh-localisation` (Lumoxia/Royal-Game-of-Ur-iOS#102), also the 16 languages in the app's `Localizable.xcstrings`. Update all 16 files together when the app's count changes. The site uses polite `chi` and neutral standard Welsh, one form per string. The footer trademark lines stay in English in every language.

Things a reviewer should look at first: the wording the app does not define (the gear icon and book icon descriptions,
"board button", "Apps" in the iOS Settings path, the "This website" paragraph on the Privacy page, the month name in the
"Last updated" date), and whether text fits the buttons and cards (German, French, Russian and Tagalog run long).

To submit a correction, edit the string file and run the steps above, or open an issue naming the language and key.

Portuguese is written to read naturally in both Brazil and Portugal, so a reviewer from either country should check it.
Where the two differ (the iOS Settings app is Ajustes in Brazil and Definições in Portugal), both are named or a shared
word is used; see its `_review` key. Hebrew uses plural or neutral phrasing where it can and masculine imperatives for
buttons. The "Sixteen languages" line on the home page (`game.b3`) states the app's language count, taken from the app's `LocaleInfo.all` on its Welsh branch; it is the same number as the site's sixteen only because the app lists the same languages.

## Store attribution

`footer.trademarks` (Apple and Google trademark lines) is kept in English in every language on purpose. The App Store and Google Play badges live in `assets/badges/` and are shown in the game section; see `assets/badges/README.md` for their sources and rules.
