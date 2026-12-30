"""Public guide links must open the expected language without personal data."""
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "skills/lazyest-guide"
SITE = "https://lazyest-hyun.github.io/lazyest-skills/"
LANGUAGES = {
    "ko": "한국어", "en": "English", "zh-hant": "繁體中文",
    "ja": "日本語", "zh-hans": "简体中文", "id": "Bahasa Indonesia",
}


def targets(text):
    links = re.findall(r"\]\(([^)]+)\)", text)
    return [url[len(SITE):] for url in links if url.startswith(SITE)]


class ManualLinks(unittest.TestCase):
    def test_language_and_list_examples(self):
        start = targets((ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertCountEqual(start, [f"#lang.{code}" for code in LANGUAGES] + [
            "jeonju.html#ko", "jeonju.html#en", "luggage.html#ko.zh-hant",
            "luggage.html#en.ja", "luggage.html#en", "#v1.ko.jg", "#v1.ko.hcb",
            "#v1.ko.ifm", "#v1.zh-hant.jgs",
            *[f"charge.html#{code}" for code in LANGUAGES],
            "reading.html", "january.html", "january.html#growth", "january.html#export",
        ])
        guide = targets((GUIDE / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(guide, [
            "", "#v1.ko.jg", "jeonju.html#en", "luggage.html#en.ja",
            "charge.html#en", "reading.html", "january.html",
        ])

    def test_each_edition_has_both_online_and_offline_options(self):
        for topic in ("jeonju", "luggage"):
            text = (GUIDE / f"references/{topic}.md").read_text(encoding="utf-8")
            sections = text.split("\n## ")[1:]
            self.assertEqual(len(sections), len(LANGUAGES))
            for section, (code, title) in zip(sections, LANGUAGES.items()):
                with self.subTest(topic=topic, language=code):
                    self.assertEqual(section.splitlines()[0], title)
                    self.assertEqual(targets(section), [f"{topic}.html#{code}", f"#lang.{code}"])
                    self.assertIn(f"](../assets/{topic}.html)", section)
                    self.assertTrue((GUIDE / f"assets/{topic}.html").is_file())


if __name__ == "__main__":
    unittest.main()
