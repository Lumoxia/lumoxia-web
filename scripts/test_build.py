"""Tests for scripts/build.py and the generated site. Run: python3 scripts/test_build.py"""
import hashlib
import html
import json
import re
import struct
import urllib.parse
import subprocess
import sys
import unittest
import zlib
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build

ROOT = Path(__file__).resolve().parent.parent
BEFORE = ROOT / "scripts/fixtures/english-before"
# The "Last updated" date the Privacy page carried before the backup wording, per language.
OLD_DATES = {"en": "25 October 2026", "fr": "25 octobre 2026", "es": "25 de octubre de 2026", "de": "25. Oktober 2026",
             "ar": "25 أكتوبر 2026", "zh": "2026年10月25日", "it": "25 ottobre 2026", "hi": "25 अक्टूबर 2026",
             "tl": "25 Oktubre 2026", "tr": "25 Ekim 2026", "ru": "25 октября 2026", "he": "25 באוקטובר 2026",
             "pt": "25 de outubro de 2026", "ja": "2026年10月25日", "ko": "2026년 10월 25일", "cy": "25 Hydref 2026"}
# The home page wording before the App Store link: the English strings that were reworded (for the unchanged-text
# test) and, per language, the old eyebrow and Contact heading (for the no-coming-soon-for-iOS test).
OLD_STORE_EN = {"game.now": "Coming soon", "game.eyebrow": "First app, coming soon",
                "contact.h": "{app:title} is coming soon"}
# The Contact lead sentence that stood above the buttons before it was removed.
OLD_CONTACT_LEAD = "It is not in the App Store or on Google Play yet. Follow the work on GitHub."
# The two visible items of the "Coming soon, to iOS and Android" pill that stood under the App Store badge.
OLD_PILL = ["Coming soon", "to iOS and Android"]
# The Android sentence the Contact lead carried before the Google Play link, per language (captured from HEAD).
OLD_ANDROID_SENTENCE = {
    "en": "The Android version is coming soon.", "ar": "إصدار Android قادم قريبًا.",
    "de": "Die Android-Version kommt bald.", "es": "La versión para Android llegará pronto.",
    "fr": "La version Android arrive bientôt.", "he": "גרסת Android בקרוב.",
    "hi": "Android संस्करण जल्द आ रहा है।", "it": "La versione Android è in arrivo.",
    "ja": "Android 版は近日公開です。", "ko": "Android 버전은 출시 예정입니다.",
    "cy": "Mae fersiwn Android yn dod cyn bo hir.",
    "pt": "A versão para Android chega em breve.", "ru": "Версия для Android скоро выйдет.",
    "tl": "Malapit na ang bersyon para sa Android.", "tr": "Android sürümü çok yakında.",
    "zh": "Android 版即将推出。",
}
OLD_COMING_SOON = {
    "en": ("First app, coming soon", "{app:title} is coming soon"),
    "fr": ("Première app, bientôt disponible", "{app:title} arrive bientôt"),
    "es": ("Primera app, próximamente", "{app:title} llega pronto"),
    "de": ("Erste App, bald verfügbar", "{app:title}: bald verfügbar"),
    "ar": ("التطبيق الأول، قريبًا", "{app:title} قادم قريبًا"),
    "zh": ("首款应用，即将推出", "{app:title} 即将推出"),
    "it": ("Prima app, in arrivo", "{app:title}: in arrivo"),
    "hi": ("पहला ऐप, जल्द आ रहा है", "{app:title} जल्द आ रहा है"),
    "tl": ("Unang app, malapit na", "Malapit na ang {app:title}"),
    "tr": ("İlk uygulama, çok yakında", "{app:title} çok yakında"),
    "ru": ("Первое приложение, скоро", "{app:title} скоро выйдет"),
    "he": ("האפליקציה הראשונה, בקרוב", "{app:title} בקרוב"),
    "pt": ("Primeiro app, em breve", "{app:title} chega em breve"),
    "ja": ("最初のアプリ、近日公開", "{app:title} は近日公開"),
    "ko": ("첫 번째 앱, 출시 예정", "{app:title}, 출시 예정"),
    "cy": ("Yr ap cyntaf, yn dod cyn bo hir", "Mae {app:title} yn dod cyn bo hir"),
}
# The "Last updated" date the Privacy page carries now, per language. Update it together with the date in privacy.meta.
PRIVACY_DATES = {"en": "3 November 2026", "fr": "3 novembre 2026", "es": "3 de noviembre de 2026", "de": "3. November 2026",
                 "ar": "3 نوفمبر 2026", "zh": "2026年11月3日", "it": "3 novembre 2026", "hi": "3 नवंबर 2026",
                 "tl": "3 Nobyembre 2026", "tr": "3 Kasım 2026", "ru": "3 ноября 2026", "he": "3 בנובמבר 2026",
                 "pt": "3 de novembro de 2026", "ja": "2026年11月3日", "ko": "2026년 11월 3일", "cy": "3 Tachwedd 2026"}
# The "Last updated" date of the Terms page, per language: 20 November 2026 in each language's own format.
TERMS_DATES = {"en": "20 November 2026", "fr": "20 novembre 2026", "es": "20 de noviembre de 2026", "de": "20. November 2026",
               "ar": "20 نوفمبر 2026", "zh": "2026年11月20日", "it": "20 novembre 2026", "hi": "20 नवंबर 2026",
               "tl": "20 Nobyembre 2026", "tr": "20 Kasım 2026", "ru": "20 ноября 2026", "he": "20 בנובמבר 2026",
               "pt": "20 de novembro de 2026", "ja": "2026年11月20日", "ko": "2026년 11월 20일", "cy": "20 Tachwedd 2026"}
TERMS = "royal-game-of-ur/terms/"
TERMS_SECTIONS = ["agree", "licence", "use", "ip", "purchase", "rights", "warranty", "liability", "links", "privacy",
                  "updates", "changes", "publisher", "law", "disputes", "general", "apple", "google", "export", "end",
                  "age", "contact"]
PAGES = {"index": "index.html", "privacy": "privacy.html", "support": "support.html"}
AGE = "royal-game-of-ur/age-suitability/"
AGE_FACT_KEYS = ["age.content.l%d" % i for i in range(1, 7)] + ["age.buy.p1", "age.privacy.p", "age.region.p", "age.changes.p"]


class Visible(HTMLParser):
    """Collects visible text plus alt, aria-label and meta content, skipping the language menu and scripts."""
    VOID = {"br", "img", "meta", "link", "input", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items, self.skip, self.stack = [], 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        skipping = tag in ("script", "style") or "data-lang-menu" in a
        if not self.skip and not skipping:
            for k in ("alt", "aria-label"):
                if a.get(k):
                    self.items.append(a[k])
            if tag == "meta" and a.get("content") and (a.get("name") == "description" or a.get("property") in ("og:title", "og:description")):
                self.items.append(a["content"])
        if tag not in self.VOID:
            self.stack.append((tag, skipping))
            self.skip += skipping

    def handle_endtag(self, tag):
        while self.stack:
            t, skipping = self.stack.pop()
            self.skip -= skipping
            if t == tag:
                break

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.items.append(re.sub(r"\s+", " ", data.strip()))


def visible(html):
    p = Visible()
    p.feed(html)
    return p.items


def remove_run(items, run):
    """items without the first stretch that equals run (the text of one added paragraph)."""
    for i in range(len(items) - len(run) + 1):
        if items[i:i + len(run)] == run:
            return items[:i] + items[i + len(run):]
    raise AssertionError("added text not found: %r" % run)


class StoreLinks(HTMLParser):
    """Collects each link to a store listing (host) with the first image inside it, whatever the attribute order or
    spacing, in page order."""
    def __init__(self, host):
        super().__init__(convert_charrefs=True)
        self.host, self.found, self.open = host, [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and urllib.parse.urlparse(a.get("href") or "").hostname == self.host:
            self.open = [a, None]
            self.found.append(self.open)
        elif tag == "img" and self.open and self.open[1] is None:
            self.open[1] = a

    def handle_endtag(self, tag):
        if tag == "a":
            self.open = None


def store_links(text, host="apps.apple.com"):
    p = StoreLinks(host)
    p.feed(text)
    return [tuple(f) for f in p.found]


# Terms link to Google's Play Terms of Service: not a link to a store listing
PLAY_TERMS = "https://play.google.com/about/play-terms/"


def play_links(text):
    return store_links(text.replace(PLAY_TERMS, ""), "play.google.com")


def opaque_rows(path):
    """First and last row (and the row count) of a PNG that hold a non-transparent pixel. Plain Python, no imaging
    library: 8-bit, non-interlaced, RGBA or palette with a tRNS chunk, which is what Google distributes."""
    data = path.read_bytes()
    pos, idat, plte, trns, hdr = 8, b"", b"", b"", None
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            hdr = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat += body
        elif kind == b"tRNS":
            trns = body
        pos += 12 + n
    w, h, depth, ctype, _, _, interlace = hdr
    assert depth == 8 and interlace == 0 and ctype in (3, 6), (path.name, hdr)
    bpp = 4 if ctype == 6 else 1
    raw, stride, rows, prev = zlib.decompress(idat), w * bpp, [], bytearray(w * bpp)
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    def alpha(line):
        if ctype == 6:
            return line[3::4]
        return bytes(trns[v] if v < len(trns) else 255 for v in line)
    opaque = [y for y, line in enumerate(rows) if any(alpha(line))]
    return opaque[0], opaque[-1], h


class Engine(unittest.TestCase):
    def ctx(self, **kw):
        base = dict(strings={"a": "Hello {app:title}", "b": 'x "q" & y'}, app={"title": "Ur"},
                    simple={"base": "../../", "root": "../../"})
        base.update(kw)
        return build.Context(**base)

    def test_expand_t_and_app(self):
        self.assertEqual(build.expand("[{{t:a}}]", self.ctx()), "[Hello Ur]")

    def test_attr_escapes(self):
        self.assertEqual(build.expand("{{attr:b}}", self.ctx()), "x &quot;q&quot; &amp; y")

    def test_url_encodes(self):
        self.assertEqual(build.expand("{{url:a}}", self.ctx()), "Hello%20Ur")

    def test_patreon_token(self):
        self.assertEqual(build.expand("{{patreon}}", self.ctx(simple={"patreon": build.PATREON_URL})),
                         "https://www.patreon.com/lumoxia_art")

    def test_image_size_reads_svg_viewbox_and_png_header(self):
        fx = ROOT / "scripts/fixtures/music"
        self.assertEqual(build.image_size(fx / "ok.svg"), (120, 30))
        self.assertEqual(build.image_size(fx / "ok.png"), (2, 1))
        with self.assertRaises(build.BuildError):
            build.image_size(fx / "no-viewbox.svg")

    def test_missing_logo_fails_the_build(self):
        site = build.Site()
        svc = {"key": "x", "name": "X", "row": "main", "file": "nope.svg", "url": "https://example.com/"}
        original = build.MUSIC_SERVICES
        build.MUSIC_SERVICES = [svc]
        try:
            with self.assertRaises(build.BuildError):
                site.albumlinks("en", "")
        finally:
            build.MUSIC_SERVICES = original

    def test_the_terms_need_a_publisher_and_a_notice_address(self):
        site = build.Site()
        for name in ("PUBLISHER_NAME", "NOTICE_EMAIL"):
            original = getattr(build, name)
            setattr(build, name, "")
            try:
                with self.assertRaises(build.BuildError):
                    site.render_page("en", "terms")
                site.render_page("en", "privacy")  # only the Terms need the publisher
            finally:
                setattr(build, name, original)

    def test_unknown_token_fails(self):
        with self.assertRaises(build.BuildError):
            build.expand("{{nope}}", self.ctx())

    def test_missing_key_fails(self):
        with self.assertRaises(build.BuildError):
            build.expand("{{t:zzz}}", self.ctx())

    def test_nested_base_in_value(self):
        ctx = self.ctx(strings={"a": '<a href="{{base}}x/">x</a>'})
        self.assertEqual(build.expand("{{t:a}}", ctx), '<a href="../../x/">x</a>')

    def test_base_depths(self):
        self.assertEqual(build.rel_prefix("index.html"), "")
        self.assertEqual(build.rel_prefix("royal-game-of-ur/support/index.html"), "../../")
        self.assertEqual(build.rel_prefix("fr/royal-game-of-ur/support/index.html", lang_dir="fr"), "../../")
        self.assertEqual(build.rel_prefix("fr/index.html", lang_dir="fr"), "")
        self.assertEqual(build.root_prefix("fr/royal-game-of-ur/support/index.html"), "../../../")
        self.assertEqual(build.root_prefix("index.html"), "")


class Generated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = build.Site(ROOT)
        cls.out = cls.site.render_all()
        cls.langs = cls.site.languages

    def test_files_are_lf_and_end_with_newline(self):
        for path, text in self.out.items():
            self.assertNotIn("\r", text, path)
            self.assertTrue(text.endswith("\n"), path)

    def test_expected_files(self):
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            for rel in ("index.html", "royal-game-of-ur/privacy/index.html", "royal-game-of-ur/support/index.html",
                        AGE + "index.html", TERMS + "index.html"):
                self.assertIn(prefix + rel, self.out)
        self.assertIn("sitemap.xml", self.out)

    def undo_store_changes(self, items):
        """Put the pre-App Store English wording back in place of the intended home page edits."""
        strings = self.site.strings["en"]

        def chunks(key, text):
            ctx = build.Context(strings={key: text}, app=self.site.app["en"], simple={"base": "", "root": ""})
            return visible("<p>" + build.expand("{{t:%s}}" % key, ctx) + "</p>")

        for key, old_text in OLD_STORE_EN.items():
            new, old = chunks(key, strings[key]), chunks(key, old_text)
            for i in range(len(items) - len(new) + 1):
                if items[i:i + len(new)] == new:
                    items = items[:i] + old + items[i + len(new):]
                    break
            else:
                self.fail(f"{key} not found on the home page")
        for key in ("game.store.link", "game.play.link"):  # the badge links' accessible names are new
            label = chunks(key, strings[key])
            i = items.index(label[0])
            items = items[:i] + items[i + len(label):]
        return items

    def undo_iap_changes(self, items, page):
        """Put the pre-purchase English wording back in place of the intended in-app purchase edits."""
        spec = json.loads((BEFORE / "iap-changes.json").read_text("utf-8"))
        strings = self.site.strings["en"]

        def chunks(key, source):
            ctx = build.Context(strings=dict(source), app=self.site.app["en"], simple={"base": "", "root": ""})
            return visible("<p>" + build.expand("{{t:%s}}" % key, ctx) + "</p>")

        def swap(items, new, old):
            for i in range(len(items) - len(new) + 1):
                if items[i:i + len(new)] == new:
                    return items[:i] + old + items[i + len(new):], True
            return items, False

        for key, old_text in spec["changed"].items():
            new = chunks(key, strings)
            old = chunks(key, {key: old_text})
            items, _ = swap(items, new, old)  # a key may live on another page
        for key in spec["added"]:
            items, found = swap(items, chunks(key, strings), [])
            if key.startswith(page + "."):  # privacy.* lives on the privacy page, support.* on support
                self.assertTrue(found, "%s not found on %s" % (key, page))
        return items

    def test_english_text_unchanged(self):
        pairs = [("index", "index.html"), ("privacy", "royal-game-of-ur/privacy/index.html"),
                 ("support", "royal-game-of-ur/support/index.html")]
        for name, rel in pairs:
            before = visible((BEFORE / PAGES[name]).read_text("utf-8"))
            # the narrow-screen section menu repeats the inline links; it is checked in test_narrow_screen_section_menu
            page = re.sub(r'\s*<details class="nav-menu".*?</details>', "", self.out[rel], flags=re.S)
            if name == "index":
                # the Instagram and X footer links, removed by exact href together with their separator
                for url in ("https://www.instagram.com/lumoxia.art/", "https://x.com/lumoxia_art"):
                    page, n = re.subn(r'\s*&middot;\s*<a href="%s"[^>]*>[^<]*</a>' % re.escape(url), "", page)
                    self.assertEqual(n, 1, url)
            after = visible(page)
            if name == "index":
                # the intended additions: Music section with the album links, Patreon button and footer link
                en = self.site.strings["en"]
                album = lambda t: t.replace("{{album}}", build.ALBUM_TITLE)
                added = [html.unescape(album(en[k])) for k in ("nav.music", "music.h", "music.p1", "music.p2",
                                                               "music.links.label", "footer.music",
                                                               "footer.patreon")]
                added.append(build.ALBUM_TITLE)
                added += [album(en["music.link"]).replace("{service}", s["name"]) for s in build.MUSIC_SERVICES]
                cleaned = []
                for t in after:
                    if t == en["footer.patreon"] and cleaned and cleaned[-1] == "\u00b7":
                        cleaned.pop()  # the separator in front of the Patreon footer link
                    for v in sorted(added, key=len, reverse=True):
                        t = t.replace(v, "").strip()
                    if t:
                        cleaned.append(t)
                after = cleaned
            en = self.site.strings["en"]
            # the Terms of Service additions: the cross-reference sentence, the nav link and the footer link
            if name == "privacy":
                after = remove_run(after, visible(en["privacy.terms.p"].replace("{{base}}", "")))
            if name != "index":
                after.remove(en["nav.terms"])
            self.assertIn(en["footer.terms"], after, name)
            i = after.index(en["footer.terms"])
            after = after[:i] + after[i + 1:]
            self.assertEqual(after[i - 1][-1:], "\u00b7", name)
            after[i - 1] = after[i - 1][:-1].rstrip()
            if not after[i - 1]:
                after.pop(i - 1)
            # the new footer link to the Age Suitability page and the separator in front of it
            self.assertIn(en["footer.age"], after, name)
            i = after.index(en["footer.age"])
            self.assertGreater(i, 0, name)
            after = after[:i] + after[i + 1:]
            if name != "index":  # on the home page the legal links start their own row, with no separator before
                self.assertEqual(after[i - 1][-1:], "\u00b7", name)
                after[i - 1] = after[i - 1][:-1].rstrip()
                if not after[i - 1]:
                    after.pop(i - 1)
            after = self.undo_iap_changes(after, name)
            if name == "index":
                after.remove(en["nav.story"])  # the Story link in the top bar
                after = self.undo_store_changes(after)
                before = remove_run(before, OLD_PILL)  # the "Coming soon, to iOS and Android" pill is gone
                before = remove_run(before, [OLD_CONTACT_LEAD])  # the Contact lead sentence is gone
            if name == "privacy":
                # the one intended addition: the "This website" section
                i = after.index("This website")
                after = after[:i] + after[i + 2:]
            self.assertEqual(after, before, name)

    def test_privacy_describes_the_optional_purchase(self):
        text = " ".join(visible(self.out["royal-game-of-ur/privacy/index.html"]))
        self.assertNotIn("no in-app purchases", text.lower())
        self.assertNotIn("does not connect to the internet", text.lower())
        self.assertIn("one optional", text)
        self.assertIn("Apple or Google", text)
        support = " ".join(visible(self.out["royal-game-of-ur/support/index.html"]))
        self.assertIn("Restore purchases", support)
        for lang, strings in self.site.strings.items():
            prefix = "" if lang == "en" else lang + "/"
            page = self.out[prefix + "royal-game-of-ur/privacy/index.html"]
            for key in ("privacy.iap.h", "privacy.keep.h"):
                self.assertIn(strings[key], page, "%s %s" % (lang, key))
            self.assertNotIn("21", strings["privacy.meta"], lang)  # the date of the old wording

    def test_privacy_says_backup_can_copy_data(self):
        for lang, strings in self.site.strings.items():
            prefix = "" if lang == "en" else lang + "/"
            page = self.out[prefix + "royal-game-of-ur/privacy/index.html"]
            for key in ("privacy.stores.l3", "privacy.stores.p2", "privacy.stores.p3", "privacy.keep.p"):
                ctx = build.Context(strings=dict(strings), app=self.site.app[lang], simple={"base": "", "root": ""})
                self.assertIn(build.expand("{{t:%s}}" % key, ctx), page, "%s %s" % (lang, key))
            self.assertNotIn(OLD_DATES[lang], strings["privacy.meta"], lang)  # the date of the wording before backup
        text = " ".join(visible(self.out["royal-game-of-ur/privacy/index.html"]))
        self.assertNotIn("never leaves your device", text)
        self.assertNotIn("removes everything", text)

    def test_privacy_links_name_every_service_the_app_opens(self):
        for lang, strings in self.site.strings.items():
            prefix = "" if lang == "en" else lang + "/"
            page = self.out[prefix + "royal-game-of-ur/privacy/index.html"]
            ctx = build.Context(strings=dict(strings), app=self.site.app[lang], simple={"base": "", "root": ""})
            para = strings["privacy.links.p"]
            self.assertIn(build.expand("{{t:privacy.links.p}}", ctx), page, lang)
            for name in ("GitHub", "YouTube", "ElevenLabs"):
                self.assertIn(name, para, lang + " " + name)
            self.assertGreaterEqual(para.count("Spotify"), 3, lang)  # the album, each board's track, and another app such as Spotify
            self.assertIn(PRIVACY_DATES[lang], strings["privacy.meta"], lang)
        self.assertNotIn("browser", self.site.strings["en"]["privacy.links.h"])  # links can open in another app

    def test_android_and_store_attribution(self):
        home = " ".join(visible(self.out["index.html"]))
        self.assertNotIn("to Android", home)
        self.assertNotIn("to iOS and Android", home)
        self.assertIn("Now on iOS and Android", home)
        self.assertNotIn("It is not in the App Store or on Google Play yet.", home)
        for rel in ("royal-game-of-ur/privacy/index.html", "royal-game-of-ur/support/index.html"):
            self.assertIn("for iOS and Android", " ".join(visible(self.out[rel])), rel)
        for rel, text in self.out.items():
            if rel.endswith("index.html"):
                self.assertIn("trademarks of Google LLC", " ".join(visible(text)), rel)

    def test_music_section_and_patreon_links(self):
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            text = self.out[prefix + "index.html"]
            self.assertLess(text.index('id="game"'), text.index('id="music"'), l["code"])
            self.assertLess(text.index('id="music"'), text.index('id="founder"'), l["code"])
            self.assertIn('href="#music"', text, l["code"])
            links = re.findall(r'<a [^>]*href="https://www\.patreon\.com/[^"]*"[^>]*>', text)
            self.assertEqual(len(links), 1, l["code"])  # footer link only
            for a in links:
                self.assertIn('href="https://www.patreon.com/lumoxia_art"', a)
                self.assertIn('target="_blank"', a)
                self.assertIn('rel="noopener"', a)
            for rel in ("royal-game-of-ur/privacy/index.html", "royal-game-of-ur/support/index.html"):
                self.assertNotIn("patreon", self.out[prefix + rel].lower(), rel)

    def test_contact_buttons_are_spaced(self):
        css = (ROOT / "styles.css").read_text()
        rule = re.search(r"(?m)^(\.cta)\s*\{([^}]*)\}", css)
        self.assertIsNotNone(rule, "no bare .cta rule in styles.css")
        for decl in ("display: flex", "gap: 14px", "flex-wrap: wrap"):
            self.assertIn(decl, rule.group(2))
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            text = self.out[prefix + "index.html"]
            contact = text[text.index('id="contact"'):]
            row = re.search(r'<div class="cta"[^>]*>', contact)
            self.assertIsNotNone(row, l["code"])
            self.assertNotIn("style=", row.group(0), l["code"])

    def test_contact_band_has_only_github_and_footer_has_secondary_links(self):
        for l in self.langs:
            code = l["code"]
            strings = self.site.strings[code]
            for key in ("contact.lead", "contact.patreon", "contact.patreon.btn"):
                self.assertNotIn(key, strings, code + key)
            prefix = "" if code == "en" else code + "/"
            text = self.out[prefix + "index.html"]
            band = text[text.index('id="contact"'):text.index("</section>", text.index('id="contact"'))]
            self.assertEqual(band.count('class="btn'), 1, code)
            self.assertIn("github.com/Lumoxia", band, code)
            self.assertNotIn("patreon.com", band, code)
            footer = text[text.index('<footer'):]
            links = re.findall(r'<a href="([^"]+)"[^>]*>([^<]*)</a>', footer)
            hrefs = [h for h, _ in links]
            order = ["https://github.com/Lumoxia", build.PATREON_URL, "https://www.instagram.com/lumoxia.art/",
                     "https://x.com/lumoxia_art"]
            self.assertEqual([hrefs.index(h) for h in order], sorted(hrefs.index(h) for h in order), code)
            box = re.search(r'<div class="footer-links">(.*?)</div>', footer, re.S)
            self.assertIsNotNone(box, code)
            social = re.search(r'<p class="footer-social">(.*?)</p>', box.group(1), re.S)
            legal = re.search(r'<p class="footer-legal">(.*?)</p>', box.group(1), re.S)
            self.assertIsNotNone(social, code)
            self.assertIsNotNone(legal, code)
            self.assertEqual(re.findall(r'href="([^"]+)"', social.group(1)),
                             ["https://lumoxia.art", "https://github.com/Lumoxia", build.PATREON_URL,
                              "https://www.instagram.com/lumoxia.art/", "https://x.com/lumoxia_art"], code)
            self.assertEqual([h.split("/")[-2] for h in re.findall(r'href="([^"]+)"', legal.group(1))],
                             ["age-suitability", "terms"], code)
            for url, label in (("https://www.instagram.com/lumoxia.art/", "Instagram"), ("https://x.com/lumoxia_art", "X")):
                self.assertIn(f'<a href="{url}" target="_blank" rel="noopener" aria-label="Lumoxia on {label}">{label}</a>',
                              footer, code)

    def test_cta_rows_are_centred(self):
        css = (ROOT / "styles.css").read_text()
        rule = re.search(r"(?m)^(\.cta)\s*\{([^}]*)\}", css)
        self.assertIsNotNone(rule, "no bare .cta rule in styles.css")
        self.assertIn("justify-content: center", rule.group(2))
        self.assertNotRegex(css, r"\.(hero|cta-band) \.cta\b")

    def test_narrow_screen_section_menu(self):
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            label = html.escape(self.site.strings[l["code"]]["nav.menu"], quote=True)
            for rel in ("index.html", "royal-game-of-ur/privacy/index.html", "royal-game-of-ur/support/index.html",
                        AGE + "index.html", TERMS + "index.html"):
                text = self.out[prefix + rel]
                where = prefix + rel
                self.assertEqual(text.count("data-nav-menu"), 1, where)
                inline = re.search(r'<div class="nav-links">(.*?)</div>', text, re.S).group(1)
                menu = re.search(r'<details class="nav-menu" data-nav-menu>(.*?)</details>', text, re.S).group(1)
                self.assertEqual(re.findall(r'href="([^"]*)"', menu), re.findall(r'href="([^"]*)"', inline), where)
                self.assertIn(f'aria-label="{label}"', menu, where)
                self.assertNotIn("style=", menu, where)

    def test_nav_menu_styles(self):
        css = (ROOT / "styles.css").read_text()
        base = re.search(r"(?m)^\.nav-menu \{ display: none;", css)
        self.assertIsNotNone(base)
        # same specificity as the narrow rule, so the base rule must come first or it would win
        self.assertLess(base.start(), css.index("@media (max-width: 760px)"))
        narrow = css[css.index("@media (max-width: 760px)"):]
        narrow = narrow[:narrow.index("\n}\n")]
        self.assertIn(".nav-links { display: none; }", narrow)
        self.assertIn(".nav-menu { display: block; }", narrow)

    def music_section(self, code):
        prefix = "" if code == "en" else code + "/"
        text = self.out[prefix + "index.html"]
        return text[text.index('id="music"'):text.index('id="founder"')]

    def test_music_links(self):
        expected = [s["url"] for s in build.MUSIC_SERVICES]
        for l in self.langs:
            music = self.music_section(l["code"])
            anchors = re.findall(r"<a [^>]*>", music)
            hrefs = [html.unescape(re.search(r'href="([^"]*)"', a).group(1)) for a in anchors]
            self.assertEqual(hrefs, expected, l["code"])
            for a, svc in zip(anchors, build.MUSIC_SERVICES):
                self.assertIn('target="_blank"', a)
                self.assertIn('rel="noopener"', a)
                label = re.search(r'aria-label="([^"]*)"', a).group(1)
                self.assertIn(svc["name"], label, l["code"])
                self.assertIn(build.ALBUM_TITLE, label, l["code"])
            for url in hrefs:
                self.assertNotRegex(url, r"[?&](si|ref)=", l["code"])
            self.assertEqual(len(re.findall(r'<img [^>]*alt=""', music)), len(expected), l["code"])
            self.assertNotIn("style=", music, l["code"])
        self.assertEqual([s["key"] for s in build.MUSIC_SERVICES][0], "apple")  # Apple asks for its badge first

    def test_music_logos_exist_and_are_documented(self):
        readme = (ROOT / "assets/music/README.md").read_text("utf-8")
        for l in self.langs:
            for src in re.findall(r'<img src="([^"]*assets/music/[^"]*)"', self.music_section(l["code"])):
                self.assertTrue((ROOT / "assets/music" / src.split("assets/music/")[1]).is_file(), src)
        for f in (ROOT / "assets/music").rglob("*"):
            if f.is_file() and f.name != "README.md":
                rel = str(f.relative_to(ROOT / "assets/music"))
                key = rel if not rel.startswith("apple-music/") else "apple-music/<code>.svg"
                self.assertRegex(readme, r"(?m)^\| `" + re.escape(key) + r"` \|", rel)  # one table row per file

    def test_music_logo_files_are_safe(self):
        for f in (ROOT / "assets/music").rglob("*.svg"):
            text = f.read_text("utf-8").lower()
            for bad in ("<script", "<foreignobject", "javascript:"):
                self.assertNotIn(bad, text, f.name)
            self.assertNotRegex(text, r"\son[a-z]+\s*=", f.name)
            self.assertNotRegex(text, r"(xlink:)?href\s*=\s*[\"']https?:", f.name)

    def test_listen_styles(self):
        css = (ROOT / "styles.css").read_text()
        row = re.search(r"(?m)^\.listen \{([^}]*)\}", css).group(1)
        self.assertGreaterEqual(int(re.search(r"--svc-h:\s*(\d+)px", row).group(1)), 30)  # Apple badge minimum
        self.assertRegex(css, r"\.listen a \{[^}]*min-height: 44px")
        self.assertIn(".listen a:focus-visible", css)
        yt = re.search(r"\.listen-youtube \{([^}]*)\}", css).group(1)
        self.assertGreaterEqual(int(re.search(r"--svc-h:\s*(\d+)px", yt).group(1)), 100)  # YouTube minimum height
        td = re.search(r"\.listen-tidal \{([^}]*)\}", css).group(1)
        self.assertRegex(td, r"--svc-h:\s*min\(92px,")  # full size on wide screens, scaled down on narrow ones
        self.assertRegex(td, r"--svc-clear:\s*calc\(var\(--svc-h\) \* 0\.69")  # twice the logo's height, proportional
        narrow = re.search(r"@media \(max-width: 420px\) \{([^@]*)\}", css).group(1)
        self.assertNotIn("listen-tidal", narrow)  # the narrow-screen padding exception is YouTube's only

    def test_store_styles(self):
        css = (ROOT / "styles.css").read_text()
        self.assertRegex(css, r"\.store a \{[^}]*min-height: 44px")
        self.assertRegex(css, r"\.store a \{[^}]*padding: 10px")  # a quarter of the 40px badge: Apple's clear space
        self.assertRegex(css, r"\.store img \{[^}]*height: 40px")  # Apple's minimum height onscreen
        self.assertRegex(css, r"\.store \{[^}]*display: flex[^}]*flex-wrap: wrap")  # the two badges wrap on narrow screens
        self.assertNotRegex(css, r"\.soon\b")  # the "Coming soon, to Android" pill is gone
        self.assertIn(".store a:focus-visible", css)
        hover = re.search(r"\.store a:hover \{([^}]*)\}", css).group(1)
        self.assertNotIn("background", hover)  # the padding is Apple's clear space: nothing may be drawn in it

    def test_apple_credit_once(self):
        credit = "Apple and Apple Music are trademarks of Apple Inc., registered in the U.S. and other countries."
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            self.assertEqual(self.out[prefix + "index.html"].count(credit), 1, l["code"])

    def test_apple_badge_is_localised_with_english_fallback(self):
        apple = next(s for s in build.MUSIC_SERVICES if s["key"] == "apple")
        for l in self.langs:
            own = l["code"] not in apple["english_for"]
            self.assertEqual(own, (ROOT / "assets/music/apple-music" / (l["code"] + ".svg")).is_file(), l["code"])
            expected = f"assets/music/apple-music/{l['code'] if own else 'en'}.svg"
            self.assertIn(expected, self.music_section(l["code"]), l["code"])
        self.assertEqual(sorted(apple["english_for"]), ["ar", "cy", "hi"])

    def test_missing_apple_badge_is_an_error_unless_listed(self):
        site = build.Site()
        apple = next(s for s in build.MUSIC_SERVICES if s["key"] == "apple")
        self.assertEqual(site.logo_path(apple, "ar")[0], "apple-music/en.svg")
        with self.assertRaises(build.BuildError):
            site.logo_path(apple, "zz")

    def test_no_embeds(self):
        for rel, text in self.out.items():
            if rel.endswith(".html"):
                self.assertNotIn("<audio", text, rel)
                self.assertNotIn("<iframe", text, rel)
                self.assertEqual(re.findall(r'<script[^>]+src="https?://[^"]*"', text), [], rel)

    def test_store_badges_shown(self):
        for rel, text in self.out.items():
            if not rel.endswith("index.html"):
                continue
            apple, play = store_links(text), play_links(text)
            if "royal-game-of-ur/" in rel:
                # privacy, support, age and Terms pages carry no store link
                self.assertNotIn("apps.apple.com", text, rel)
                self.assertEqual(play, [], rel)
                self.assertNotIn(build.PLAY_URL, text, rel)
                continue
            code = rel.split("/")[0] if "/" in rel else "en"
            title = self.site.app[code]["title"]
            self.assertEqual(len(apple), 1, rel)
            a, img = apple[0]
            self.assertEqual(a["href"], build.APPSTORE_URL, rel)
            self.assertEqual(a.get("target"), "_blank", rel)
            self.assertEqual(a.get("rel"), "noopener", rel)
            self.assertIn("App Store", a.get("aria-label", ""), rel)
            self.assertIn(title, a.get("aria-label", ""), rel)
            self.assertEqual(img.get("alt"), "", rel)
            self.assertTrue((ROOT / rel).parent.joinpath(img["src"]).resolve().is_file(), rel)
            expected = "en" if code in build.APPSTORE_BADGE["english_for"] else code
            self.assertTrue(img["src"].endswith(f"assets/badges/app-store/{expected}.svg"), rel)
            self.assertEqual(text.count("apps.apple.com"), 1, rel)
            # Google Play: exactly one link, exact URL, safe attributes, localised badge, after Apple's
            self.assertEqual(len(play), 1, rel)
            a, img = play[0]
            self.assertEqual(a["href"], build.PLAY_URL, rel)
            self.assertEqual(a.get("target"), "_blank", rel)
            self.assertEqual(a.get("rel"), "noopener", rel)
            self.assertIn("Google Play", a.get("aria-label", ""), rel)
            self.assertIn(title, a.get("aria-label", ""), rel)
            self.assertEqual(img.get("alt"), "", rel)
            self.assertTrue((ROOT / rel).parent.joinpath(img["src"]).resolve().is_file(), rel)
            expected = "en" if code in build.PLAYSTORE_BADGE["english_for"] else code
            self.assertTrue(img["src"].endswith(f"assets/badges/google-play/{expected}.png"), rel)
            self.assertNotIn("utm_", a["href"], rel)
            self.assertNotIn("hl=", a["href"], rel)
            self.assertEqual(text.count(build.PLAY_URL), 1, rel)
            row = re.search(r'<p class="store">(.*?)</p>', text, re.S)
            self.assertIsNotNone(row, rel)
            self.assertLess(row.group(1).index("apps.apple.com"), row.group(1).index("play.google.com"), rel)

    def test_no_coming_soon(self):
        old_keys = ("game.soon", "game.platforms")
        for l in self.langs:
            code = l["code"]
            prefix = "" if code == "en" else code + "/"
            strings = self.site.strings[code]
            for key in old_keys:
                self.assertNotIn(key, strings, code)
            text = self.out[prefix + "index.html"]
            app = self.site.app[code]
            for old in OLD_COMING_SOON[code]:
                self.assertNotIn(html.escape(old.replace("{app:title}", app["title"]), quote=False), text, code)
            self.assertNotIn("contact.lead", strings, code)
            self.assertNotIn(html.escape(OLD_ANDROID_SENTENCE[code], quote=False), text, code)
            now = html.escape(strings["game.now"], quote=False)
            self.assertEqual(text.count(f'<span class="ribbon">{now}</span>'), 1, code)
            self.assertIn(html.escape(strings["game.eyebrow"], quote=False), text, code)
        for rel, text in self.out.items():
            if rel.endswith(".html"):
                self.assertNotIn('class="soon"', text, rel)

    def test_ribbon_and_eyebrow_strings(self):
        en = self.site.strings["en"]
        self.assertEqual(en["game.now"], "Now on iOS and Android")
        self.assertEqual(en["game.eyebrow"], "First app, out now on iOS and Android")
        self.assertEqual(en["contact.h"], "{app:title} is on the App Store and Google Play")
        self.assertEqual(en["game.play.link"], "Get {app:title} on Google Play")
        for l in self.langs:
            strings = self.site.strings[l["code"]]
            for key in ("game.now", "game.eyebrow"):
                self.assertIn("iOS", strings[key], l["code"] + key)
                self.assertIn("Android", strings[key], l["code"] + key)
            for dash in ("\u2014", "\u2013"):
                self.assertNotIn(dash, strings["game.now"], l["code"])
            self.assertIn("App Store", strings["contact.h"], l["code"])
            self.assertIn("Google Play", strings["contact.h"], l["code"])
            self.assertIn("{app:title}", strings["contact.h"], l["code"])
            self.assertIn("Google Play", strings["game.play.link"], l["code"])
            self.assertIn("{app:title}", strings["game.play.link"], l["code"])

    def test_app_store_url_in_one_place(self):
        self.assertEqual((ROOT / "scripts/build.py").read_text("utf-8").count(build.APPSTORE_URL), 1)
        for folder in ("templates", "i18n/strings"):
            for f in (ROOT / folder).rglob("*"):
                if f.is_file():
                    self.assertNotIn("apps.apple.com", f.read_text("utf-8"), str(f))

    def test_play_url_in_one_place(self):
        self.assertEqual(build.PLAY_URL, "https://play.google.com/store/apps/details?id=art.lumoxia.royalgameofur")
        self.assertEqual((ROOT / "scripts/build.py").read_text("utf-8").count(build.PLAY_URL), 1)
        for folder in ("templates", "i18n/strings"):
            for f in (ROOT / folder).rglob("*"):
                if f.is_file():
                    self.assertNotIn("art.lumoxia.royalgameofur", f.read_text("utf-8"), str(f))

    def test_app_store_badge_resolution(self):
        site = build.Site()
        badge = dict(build.APPSTORE_BADGE)
        self.assertEqual(site.logo_path(badge, "fr", "assets/badges")[0], "app-store/fr.svg")
        with self.assertRaises(build.BuildError):
            site.logo_path(badge, "zz", "assets/badges")
        self.assertEqual(site.logo_path(dict(badge, english_for=("zz",)), "zz", "assets/badges")[0], "app-store/en.svg")

    def test_play_badge_resolution(self):
        site = build.Site()
        badge = dict(build.PLAYSTORE_BADGE)
        self.assertEqual(site.logo_path(badge, "fr", "assets/badges")[0], "google-play/fr.png")
        with self.assertRaises(build.BuildError):
            site.logo_path(badge, "zz", "assets/badges")
        self.assertEqual(site.logo_path(dict(badge, english_for=("zz",)), "zz", "assets/badges")[0], "google-play/en.png")
        for l in self.langs:
            code = l["code"]
            self.assertEqual(site.logo_path(badge, code, "assets/badges")[0],
                             "google-play/%s.png" % ("en" if code in badge["english_for"] else code), code)
        self.assertFalse((ROOT / "assets/badges/google-play.png").exists())  # moved to google-play/en.png

    def test_play_badges_are_distinct_files(self):
        """Each language resolves to its own existing PNG; the 16 locale mappings differ; README records the locale mapping."""
        site = build.Site()
        badge = dict(build.PLAYSTORE_BADGE)
        digests = {}
        for l in self.langs:
            code = l["code"]
            rel = site.logo_path(badge, code, "assets/badges")[0]
            path = ROOT / "assets/badges" / rel
            self.assertTrue(path.is_file(), code)
            digests[code] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertEqual(len(digests), len(self.langs))
        english_for = set(badge["english_for"])
        own = [c for c in digests if c not in english_for]
        self.assertEqual(len({digests[c] for c in own}), len(own), "two languages share the same badge file")
        for code in english_for:  # no Google badge: the language shows the English one
            self.assertEqual(digests[code], digests["en"], code)
        readme = (ROOT / "assets/badges/README.md").read_text(encoding="utf-8")
        for site_code, google_code in (("tl", "fil"), ("he", "iw"), ("pt", "pt-br"), ("zh", "zh-cn")):
            self.assertIn("%s to `%s`" % (site_code, google_code), readme)

    def test_play_badge_height(self):
        """Every displayed Google badge shows at least 40px of opaque badge (Apple's is 40px), not just 40px of canvas."""
        heights = build.PLAYSTORE_BADGE["height"]
        for l in self.langs:
            code = l["code"]
            name = "en" if code in build.PLAYSTORE_BADGE["english_for"] else code
            first, last, canvas = opaque_rows(ROOT / "assets/badges/google-play" / (name + ".png"))
            visible_px = (last - first + 1) * heights[name] / canvas
            self.assertGreaterEqual(visible_px, 40, code)
            self.assertLess(visible_px, 44, code)  # matches Apple's badge, not far larger
            tag = self.site.playstore(code, "")
            self.assertIn('height="%d"' % heights[name], tag, code)
        self.assertEqual(sorted(heights), sorted(l["code"] for l in self.langs))

    def test_english_growth_under_15kb(self):
        for name, rel in [("index", "index.html"), ("privacy", "royal-game-of-ur/privacy/index.html"),
                          ("support", "royal-game-of-ur/support/index.html")]:
            before = len((BEFORE / PAGES[name]).read_bytes())
            self.assertLess(len(self.out[rel].encode()) - before, 15 * 1024, name)

    def age_page(self, code):
        return self.out[("" if code == "en" else code + "/") + AGE + "index.html"]

    def test_age_page_states_the_content_facts(self):
        en = self.site.strings["en"]
        for l in self.langs:
            code = l["code"]
            strings = self.site.strings[code]
            page = self.age_page(code)
            ctx = build.Context(strings=dict(strings), app=self.site.app[code],
                                simple={"base": "../../", "root": ""})
            text = " ".join(visible(page))
            for key in AGE_FACT_KEYS:
                rendered = " ".join(visible("<p>" + build.expand("{{t:%s}}" % key, ctx) + "</p>"))
                self.assertIn(rendered, text, code + " " + key)
                if code != "en":
                    self.assertNotEqual(strings[key], en[key], code + " " + key + " is not translated")
            subject = strings["age.subject"].replace("{app:title}", self.site.app[code]["title"])
            self.assertIn("mailto:rgur-support@lumoxia.art?subject=" + urllib.parse.quote(subject, safe=""), page, code)

    def test_age_page_does_not_state_a_rating(self):
        for l in self.langs:
            text = " ".join(visible(self.age_page(l["code"])))
            # any number followed by a plus (\d also matches Arabic-Indic and Devanagari digits), such as 4+, 12+ or 17+
            self.assertIsNone(re.search(r"\d\s*\+", text), l["code"])

    def test_age_page_is_linked_from_the_footer_not_the_top_navigation(self):
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            for rel in ("index.html", "royal-game-of-ur/privacy/index.html", "royal-game-of-ur/support/index.html",
                        AGE + "index.html"):
                text = self.out[prefix + rel]
                footer = text[text.index('<footer'):]
                links = re.search(r'<div class="nav-links">(.*?)</div>', text, re.S).group(1)
                self.assertRegex(footer, r'href="(\.\./)*' + re.escape(AGE) + '"', prefix + rel)
                self.assertNotIn("age-suitability", links, prefix + rel)

    def test_sitemap_has_the_age_pages(self):
        sitemap = self.out["sitemap.xml"]
        entries = re.findall(r"<url>(.*?)</url>", sitemap, re.S)
        age = [e for e in entries if re.search(r"<loc>[^<]*" + re.escape(AGE) + "</loc>", e)]
        self.assertEqual(len(age), len(self.langs))
        for e in age:
            self.assertEqual(len(re.findall(r"<xhtml:link ", e)), len(self.langs) + 1)

    def test_lang_dir_canonical_alternates(self):
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            html = self.out[prefix + "royal-game-of-ur/support/index.html"]
            self.assertIn(f'<html lang="{l["htmlLang"]}" dir="{l["dir"]}"', html)
            self.assertEqual(html.count('dir="rtl"') >= 1, l["code"] in ("ar", "he"), l["code"])
            canon = "https://lumoxia.art/" + prefix + "royal-game-of-ur/support/"
            self.assertIn(f'<link rel="canonical" href="{canon}" />', html)
            self.assertEqual(len(re.findall(r'rel="alternate" hreflang="', html)), len(self.langs) + 1)
            self.assertIn('hreflang="x-default" href="https://lumoxia.art/royal-game-of-ur/support/"', html)

    def test_menu_has_all_languages_in_order_one_current(self):
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            html = self.out[prefix + "index.html"]
            codes = re.findall(r'data-lang="([a-z]{2})"', html)
            self.assertEqual(codes, [x["code"] for x in self.langs])
            self.assertEqual(html.count('aria-current="true"'), 1)
            self.assertRegex(html, rf'aria-current="true"[^>]*data-lang="{l["code"]}"|data-lang="{l["code"]}"[^>]*aria-current="true"')

    def test_sixteen_languages_in_order(self):
        self.assertEqual([l["code"] for l in self.langs],
                         ["en", "fr", "es", "de", "ar", "zh", "it", "hi", "tl", "tr", "ru", "he", "pt", "ja", "ko", "cy"])
        # every localised page, plus the hand-written English-only story page
        self.assertEqual(self.out["sitemap.xml"].count("<loc>"), len(self.langs) * len(build.PAGES) + 1)

    def test_welsh_page_tags_and_files(self):
        cy = self.out["cy/index.html"]
        self.assertIn('<html lang="cy" dir="ltr"', cy)
        self.assertIn("cy_GB", cy)
        self.assertIn('<link rel="canonical" href="https://lumoxia.art/cy/" />', cy)
        self.assertRegex(cy, r'<a[^>]*lang="cy"[^>]*hreflang="cy"|<a[^>]*hreflang="cy"[^>]*lang="cy"')
        self.assertEqual(cy.count('hreflang="x-default"'), 1)
        for rel in ("", "royal-game-of-ur/privacy/", "royal-game-of-ur/support/", "royal-game-of-ur/age-suitability/",
                    "royal-game-of-ur/terms/"):
            self.assertIn("cy/%sindex.html" % rel, self.out)

    def test_japanese_and_korean_script_fonts_and_locales(self):
        ja, ko = self.out["ja/index.html"], self.out["ko/index.html"]
        self.assertIn('<html lang="ja" dir="ltr" class="fs-kana"', ja)
        self.assertIn('<html lang="ko" dir="ltr" class="fs-hangul"', ko)
        self.assertIn("ja_JP", ja)
        self.assertIn("ko_KR", ko)

    def test_hebrew_is_rtl_with_hebrew_font(self):
        html = self.out["he/index.html"]
        self.assertIn('dir="rtl"', html)
        self.assertIn('class="fs-hebrew"', html)
        self.assertIn("Noto+Sans+Hebrew", html)

    def test_russian_loads_cyrillic_fonts(self):
        html = self.out["ru/index.html"]
        self.assertIn('lang="ru"', html)
        self.assertIn("cyrillic", html)

    def test_turkish_and_portuguese_tags(self):
        self.assertIn('<html lang="tr" dir="ltr"', self.out["tr/index.html"])
        self.assertIn('<html lang="pt" dir="ltr"', self.out["pt/index.html"])

    def test_detect_script_only_on_english(self):
        for path, html in self.out.items():
            if not path.endswith(".html"):
                continue
            self.assertEqual("lumoxiaDetect" in html, not re.match(r"[a-z]{2}/", path), path)

    def test_links_resolve(self):
        for path, html in self.out.items():
            if not path.endswith(".html"):
                continue
            here = (ROOT / path).parent
            for m in re.finditer(r'(?:href|src)="([^"]+)"', html):
                u = m.group(1)
                if re.match(r"(https?:|mailto:|#|data:)", u):
                    continue
                u = u.split("#")[0].split("?")[0]
                if not u:
                    continue
                target = (ROOT / u.lstrip("/")) if u.startswith("/") else (here / u)
                key = str(target.resolve().relative_to(ROOT.resolve()))
                ok = target.is_file() or (target / "index.html").is_file() or key in self.out or \
                     (key + "/index.html") in self.out or \
                     (target.is_dir() and (key.rstrip("/") + "/index.html") in self.out) or \
                     str(Path(key) / "index.html") in self.out or (key == "." and "index.html" in self.out)
                self.assertTrue(ok, f"{path}: broken link {m.group(1)}")

    def test_sitemap_lists_everything(self):
        sm = self.out["sitemap.xml"]
        for l in self.langs:
            prefix = "" if l["code"] == "en" else l["code"] + "/"
            for rel in ("", "royal-game-of-ur/privacy/", "royal-game-of-ur/support/", TERMS):
                self.assertIn(f"<loc>https://lumoxia.art/{prefix}{rel}</loc>", sm)

    def terms_page(self, lang):
        return self.out[("" if lang == "en" else lang + "/") + TERMS + "index.html"]

    def test_terms_page_in_every_language(self):
        template = (ROOT / "templates/terms.html").read_text("utf-8")
        for key in (k for k in self.site.strings["en"] if k.startswith("terms.")):
            self.assertIn("{{t:%s}}" % key, template, key)  # no string is written but never shown
        for lang, strings in self.site.strings.items():
            page = self.terms_page(lang)
            positions = []
            for sec in TERMS_SECTIONS:
                self.assertIn("terms.%s.h" % sec, strings, lang)
                positions.append(page.find("<h2>%s</h2>" % strings["terms.%s.h" % sec].replace("&", "&amp;")))
            self.assertNotIn(-1, positions, lang)
            self.assertEqual(positions, sorted(positions), lang)  # sections in the designed order
            self.assertIn(TERMS_DATES[lang], strings["terms.meta"], lang)
            note = strings["terms.meta"].split(TERMS_DATES[lang], 1)[1].strip(" .\u3002\u0964")
            if lang == "en":
                self.assertEqual(note, "", lang)
            else:  # every translation says, in its own language, that it was machine made and that English prevails
                self.assertGreater(len(note), 15, lang)

    def test_terms_names_the_publisher_and_the_notice_address(self):
        for lang in self.site.strings:
            page = self.terms_page(lang)
            self.assertIn(build.PUBLISHER_NAME, page, lang)
            self.assertIn('href="mailto:%s"' % build.NOTICE_EMAIL, page, lang)

    def test_terms_carry_the_store_clauses_in_every_language(self):
        for lang, strings in self.site.strings.items():
            for key in ["terms.apple.l%d" % i for i in range(1, 9)] + ["terms.google.p", "terms.export.p"]:
                self.assertIn(key, strings, lang)
        en = self.site.strings["en"]
        apple = " ".join(en["terms.apple.l%d" % i] for i in range(1, 9))
        for phrase in ("third-party beneficiar", "embargo", "not Apple", "refund the purchase price"):
            self.assertIn(phrase, apple)

    def test_terms_keep_the_consumer_floor_and_leave_out_forced_arbitration(self):
        en = self.site.strings["en"]
        text = " ".join(v for k, v in en.items() if k.startswith("terms."))
        for word in ("arbitrat", "class action", "class-action"):
            self.assertNotIn(word, text.lower())
        self.assertEqual(re.findall(r"\b(?:we|our|ours)\b", text, re.I), [])  # the studio says Lumoxia, never "we"
        page = self.terms_page("en")
        rights, warranty, liability = (page.find(en["terms.%s.h" % k]) for k in ("rights", "warranty", "liability"))
        self.assertTrue(0 < rights < warranty < liability)
        carve = " ".join(en["terms.liability.l%d" % i] for i in range(1, 5))
        for phrase in ("death or personal injury", "fraud", "gross negligence", "wilful misconduct"):
            self.assertIn(phrase, carve)
        self.assertIn("Subject to your rights above", en["terms.liability.p1"])
        self.assertIn("England and Wales", en["terms.law.p"])
        self.assertIn("the courts of the country where the consumer lives", en["terms.law.p"])
        self.assertNotIn("EU Online Dispute", text)

    def test_terms_are_linked_from_every_page(self):
        for lang in self.site.strings:
            prefix = "" if lang == "en" else lang + "/"
            for rel in ("index.html", "royal-game-of-ur/privacy/index.html", "royal-game-of-ur/support/index.html",
                        AGE + "index.html", TERMS + "index.html"):
                page = self.out[prefix + rel]
                depth = len(Path(rel).parts) - 1
                link = 'href="%s%s"' % ("../" * depth, TERMS)
                self.assertIn(link, page, prefix + rel)
                footer = page[page.index('<footer'):]
                self.assertIn(link, footer, prefix + rel + " footer")
                if rel != "index.html":
                    nav = page[page.index('class="nav-links"'):page.index("</div>", page.index('class="nav-links"'))]
                    self.assertIn(link, nav, prefix + rel + " nav")

    def test_terms_cross_references_leave_the_facts_alone(self):
        for lang, strings in self.site.strings.items():
            prefix = "" if lang == "en" else lang + "/"
            for rel, key in (("royal-game-of-ur/privacy/", "privacy.terms.p"), (AGE, "age.terms.p")):
                self.assertIn('href="../../%s"' % TERMS, self.out[prefix + rel + "index.html"], lang)
                self.assertIn(key, strings)
            self.assertIn(PRIVACY_DATES[lang], strings["privacy.meta"], lang)  # the privacy facts did not change

    def test_committed_output_is_current(self):
        for path, text in self.out.items():
            f = ROOT / path
            self.assertTrue(f.exists(), f"{path} not committed; run python3 scripts/build.py")
            self.assertEqual(f.read_text("utf-8"), text, f"{path} is stale; run python3 scripts/build.py")


class StoryRefs(HTMLParser):
    """Collects the references the story-page tests check: images, links, headings, scripts and stylesheets."""

    def __init__(self):
        super().__init__()
        self.imgs = []  # (src, alt)
        self.anchors = []  # href
        self.h1 = 0
        self.scripts = 0
        self.stylesheets = 0
        self.srcs = []  # every src attribute on any tag

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "src" in a:
            self.srcs.append(a.get("src") or "")
        if tag == "img":
            self.imgs.append((a.get("src") or "", a.get("alt")))
        elif tag == "h1":
            self.h1 += 1
        elif tag == "script":
            self.scripts += 1
        elif tag == "link" and "stylesheet" in (a.get("rel") or ""):
            self.stylesheets += 1
        elif tag == "a":
            self.anchors.append(a.get("href") or "")


class StoryPage(unittest.TestCase):
    """The hand-written, English-only story page: references resolve and the page stays self-contained."""

    @classmethod
    def setUpClass(cls):
        cls.dir = ROOT / "story"
        cls.refs = StoryRefs()
        cls.refs.feed((cls.dir / "index.html").read_text("utf-8"))

    def resolve(self, href):
        """The file a story-page relative reference points at (directories mean their index.html)."""
        path = (self.dir / urllib.parse.urlparse(href).path).resolve()
        return path / "index.html" if path.is_dir() else path

    def test_every_image_is_local_resolves_and_has_alt(self):
        self.assertTrue(self.refs.imgs)
        for src, alt in self.refs.imgs:
            self.assertFalse(src.startswith(("http:", "https:", "//")), src)
            self.assertTrue(self.resolve(src).exists(), src)
            # every image declares alt; the content figures (story screenshots) must describe themselves,
            # while a decorative image may declare alt="" by the usual convention
            self.assertIsNotNone(alt, f"{src} has no alt attribute")
            if src.startswith("img/"):
                self.assertTrue(alt.strip(), f"{src} has empty alt text")

    def test_every_local_link_resolves(self):
        checked = 0
        for href in self.refs.anchors:
            self.assertTrue(href)
            if href.startswith(("http:", "https:", "mailto:", "#")):
                continue
            self.assertTrue(self.resolve(href).exists(), href)
            checked += 1
        self.assertGreater(checked, 0)

    def test_exactly_one_h1(self):
        self.assertEqual(self.refs.h1, 1)

    def test_no_external_runtime_requests(self):
        # The PR states the page makes no external requests: no scripts, no external stylesheets,
        # and nothing loaded through a src attribute from the network.
        self.assertEqual(self.refs.scripts, 0)
        self.assertEqual(self.refs.stylesheets, 0)
        for src in self.refs.srcs:
            self.assertFalse(src.startswith(("http:", "https:", "//")), src)


class Detect(unittest.TestCase):
    def test_node_table(self):
        try:
            r = subprocess.run(["node", str(ROOT / "scripts/test_detect.js")], capture_output=True, text=True)
        except FileNotFoundError:
            self.skipTest("node not installed")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
