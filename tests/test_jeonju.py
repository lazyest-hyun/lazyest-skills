"""Offline checks for the shipped guide. Run with python3 -IB tests/test_jeonju.py."""
import base64
import hashlib
import importlib.util
import re
import struct
import unittest
from pathlib import Path
from urllib.parse import unquote

GUIDE = Path(__file__).resolve().parents[1] / "skills/lazyest-guide"
DOC = (GUIDE / "references/jeonju.md").read_text(encoding="utf-8")
HTML = (GUIDE / "assets/jeonju.html").read_text(encoding="utf-8")
SPEC = importlib.util.spec_from_file_location("lookup", GUIDE / "scripts/find.py")
lookup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lookup)
ANCHORS = {"ko": "한국어", "en": "english", "ja": "日本語", "id": "bahasa-indonesia",
           "zh-hans": "简体中文", "zh-hant": "繁體中文"}
TOPIC = "jeonju-hanok-stay-location"
ROOT = "https://github.com/lazyest-hyun/lazyest-skills/blob/main/skills/lazyest-guide/"
ASSETS = "https://raw.githubusercontent.com/lazyest-hyun/lazyest-skills/main/skills/lazyest-guide/assets/"


def article(lang, key=TOPIC):
    return f"https://pick.lazyest.com/{lang}/articles/{key}/"


class Jeonju(unittest.TestCase):
    def test_all_editions(self):
        for source in ANCHORS:
            for requested in (None, *ANCHORS):
                lang = requested or source
                result = lookup.resolve(article(source), requested)
                self.assertIsNone(result["bundle"])
                self.assertEqual(result["as_of"], "2026-12-31")
                row, = result["articles"]
                self.assertEqual(row["source"], article(source))
                self.assertEqual(row["article"], article(lang))
                self.assertEqual(row["article_language"], lang)
                self.assertFalse(row["tool_only"])
                self.assertEqual(row["unavailable_actions"], 0)
                task, = row["actions"]
                self.assertEqual(unquote(task["url"]), ROOT + "references/jeonju.md#" + ANCHORS[lang])

    def test_mixed_and_duplicate_choices(self):
        lines = article("en") + "\n" + article("ja", "gangneung-without-car")
        self.assertEqual(lookup.resolve(lines)["reason"], "mixed_languages")
        for lang in ANCHORS:
            result = lookup.resolve(lines, lang)
            self.assertIsNone(result["bundle"])
            self.assertEqual(result["reason"], "keep_individual_links")
            with self.assertRaisesRegex(lookup.LookupIssue, "repeated_article"):
                lookup.resolve(article("ja") + "\n" + article("ko"), lang)
        with self.assertRaisesRegex(lookup.LookupIssue, "unlisted_address"):
            lookup.resolve(article("ko") + "?extra=1")

    def test_names_and_parking_rows(self):
        sections = DOC.split("\n## ")[1:]
        self.assertEqual(len(sections), 6)
        self.assertEqual(set(s.splitlines()[0].lower().replace(" ", "-") for s in sections),
                         set(ANCHORS.values()))
        for s in sections:
            lang, = [key for key, anchor in ANCHORS.items()
                     if s.splitlines()[0].lower().replace(" ", "-") == anchor]
            self.assertIn(article(lang), s)
            self.assertIn("../assets/jeonju.html", s)
            for name, road, card in [("이화고택", "한지길 91", "91"),
                                     ("이화원고택", "전주천동로 54-3", "54-3")]:
                line, = [row for row in s.splitlines() if row.startswith("| " + name + " |")]
                self.assertIn("**" + road + "**", line)
                self.assertIn(ASSETS + "jeonju-" + card + ".png", line)
            for idx, road in enumerate(["기린대로 99", "어진길 30-10", "간납로 20", "춘향로 5299"], 1):
                self.assertEqual(s.count(f"| {idx} | {road} |"), 1)
            for value in ("11:50", "13:00", "18:30", "2026-12-31", "https://hanok.jeonju.go.kr/contents/parking"):
                self.assertIn(value, s)

    def test_static_cards(self):
        for suffix in ("91", "54-3"):
            data = (GUIDE / f"assets/jeonju-{suffix}.png").read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II", data[16:24]), (1080, 1830))
            i = 8
            chunks = []
            while i < len(data):
                size, = struct.unpack(">I", data[i:i + 4])
                chunks.append(data[i + 4:i + 8])
                i += size + 12
            self.assertEqual(i, len(data))
            self.assertEqual(set(chunks), {b"IHDR", b"sRGB", b"IDAT", b"IEND"})
            self.assertEqual(chunks[-1], b"IEND")

    def test_offline_boundary(self):
        for tag in ("script", "style"):
            content, = re.findall(f"<{tag}>(.*?)</{tag}>", HTML, re.DOTALL)
            encoded = base64.b64encode(hashlib.sha256(content.encode()).digest()).decode()
            self.assertIn(f"{tag}-src 'sha256-{encoded}'", HTML)
        self.assertIn("default-src 'none'", HTML)
        self.assertIn("connect-src 'none'", HTML)
        self.assertNotRegex(HTML, r"<(?:input|form|textarea|iframe|img|audio|video|link)\b")
        self.assertNotRegex(HTML, r"\b(?:fetch|XMLHttpRequest|WebSocket|sendBeacon|geolocation|cookie|"
                                  r"localStorage|sessionStorage|indexedDB|innerHTML|eval|https?:)\b")


if __name__ == "__main__":
    unittest.main()
