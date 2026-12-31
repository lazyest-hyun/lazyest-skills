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
            "card.html#c5.ko.ja.dX", "#v5.en.dX",
            "card.html#c5.ko.zh-hant.UVg", "card.html#c5.en.ko.UVg",
            "card.html#c5.ko.en.05CHI", "#v5.en.05CHI",
            "card.html#c5.ko.en.AB", "#v5.en.AB",
            "card.html#c5.ko.en.8u", "#v5.en.8u",
            "card.html#c5.ko.en.Dfm6", "#v5.en.Dfm6",
            "meeting-2027.html#w1.sel.lax.us.0106.1700.asia.30.0",
            "meeting-2027-en.html#w1.sel.lax.us.0106.1700.asia.30.0",
            "data-center.html#power",
            "data-center-en.html#power",
            "hangul.html",
            "hangul-en.html",
            "card.html#c4.ko.en.3456",
            "card.html#c4.ko.en.m6",
            "#v4.en.3456",
            "card.html#c4.en.ko.m6",
            "jeju-bus.html#afternoon", "jeju-stay.html#four", "jeju-bus-en.html#afternoon",
            "jeju-stay-en.html#four", "korea-rest.html#jeju", "korea-rest-en.html#jeju",
            "japan-data.html#surge", "japan-data-en.html#surge", "palaces.html#family",
            "palaces-en.html#family", "card.html#c3.ko.ja.v2", "card.html#c3.ko.ja.1b",
            "#v3.en.v2", "#v3.en.1b",
            "card.html#c2.ko.en.xsnw", "amenities.html#ko.at3", "entry.html#ko.3",
            "winter.html#ko.night", "card.html#c2.ko.en.uy", "tea.html#ko.dec",
            "label.html#ko.dual", "#v2.en.xsnw", "#v2.en.uy",
            "jeonju.html#ko", "jeonju.html#en", "luggage.html#ko.zh-hant",
            "luggage.html#en.ja", "luggage.html#en", "#v1.ko.jg", "#v1.ko.hcb",
            "#v1.ko.ifm", "#v1.zh-hant.jgs",
            *[f"charge.html#{code}" for code in LANGUAGES],
            "card.html#c1.ko.en.ngdp", "card.html#c1.ko.ja.ahcb", "card.html#c1.en.ja.ahcb",
            "seoul.html#ko", "seoul.html#ja.20270126.ja.tokyo.0.pair", "seoul.html#en",
            "reading.html", "january.html", "january.html#growth", "january.html#export",
        ])
        guide = targets((GUIDE / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(guide, [
            "card.html#c5.ko.ja.dX", "#v5.en.UV", "place-card-en.html",
            "type-korean-en.html", "clipboard-en.html#one", "clipboard-en.html#keep",
            "monitor-en.html#two.hh", "monitor-en.html#hub.60.any",
            "pack-cost-en.html", "benefits.html",
            "card.html#c4.ko.en.3456",
            "meeting-2027-en.html#w1.sel.lax.us.0106.1700.asia.30.0",
            "data-center-en.html#power",
            "hangul-en.html",
            "card.html#c4.en.ko.m6",
            "jeju-bus-en.html#afternoon", "jeju-stay-en.html#four", "korea-rest-en.html#jeju",
            "japan-data-en.html#surge", "palaces-en.html#family", "card.html#c3.ko.ja.v2",
            "", "#v1.ko.jg", "jeonju.html#en", "luggage.html#en.ja",
            "card.html#c1.ko.en.ngdp", "card.html#c1.ko.ja.ahcb", "seoul.html#en",
            "card.html#c2.ko.en.xsnw", "entry.html#en", "amenities.html#en.at3",
            "winter.html#en.night", "card.html#c2.ko.en.uy", "tea.html#en.dec",
            "label.html#en.dual",
            "charge.html#en", "reading.html", "january.html",
        ])

    def test_children_entry_correction_by_language(self):
        contents = (GUIDE / "references/links.md").read_text(encoding="utf-8")
        sections = contents.split("\n## ")[1:]
        self.assertEqual(len(sections), len(LANGUAGES))
        for code, section in zip(LANGUAGES, sections):
            intro, table = section.split("| --- | --- |", 1)
            self.assertIn("entry.html#" + code, targets(intro))
            self.assertIn("20", intro)
            self.assertIn("30", intro)
            peer = "en" if code == "ko" else "ko"
            self.assertIn(f"card.html#c5.{code}.{peer}.dX", targets(intro))
            suffix = ".html" if code == "ko" else f"-{code}.html"
            for page in ("place-card", "type-korean"):
                self.assertIn(page + suffix, targets(intro))
            for name in ("amenities", "tea", "label", "winter"):
                self.assertEqual(targets(table).count(name + ".html#" + code), 1)

    def test_new_tasks_in_every_edition(self):
        text = (GUIDE / "references/links.md").read_text(encoding="utf-8")
        for code, section in zip(LANGUAGES, text.split("\n## ")[1:]):
            tail = ".html" if code == "ko" else f"-{code}.html"
            for item in ("palaces", "jeju-bus", "jeju-stay", "japan-data", "korea-rest"):
                self.assertEqual(targets(section).count(item + tail), 2 if item in ("palaces", "korea-rest") else 1)
            self.assertEqual(section.count("https://pulse.lazyest.com/"), 4 if code in ("ko", "en") else 2)
            self.assertEqual(targets(section).count("meeting-2027" + tail), 1)
            other = ".html" if code == "ko" else "-en.html"
            self.assertEqual(targets(section).count("hangul" + other), 1)
            self.assertEqual(targets(section).count("data-center" + other),
                             2 if code in ("ko", "en") else 1)
            self.assertEqual(section.count("https://lazyest-hyun.github.io/lazyest-qa/screen-diff" + other), 1)

    def test_travel_printout(self):
        pdf = GUIDE / "assets/Travel-QR.pdf"
        self.assertTrue(pdf.read_bytes().startswith(b"%PDF-"))
        for source in [ROOT / "README.md", GUIDE / "SKILL.md"]:
            self.assertIn(f"]({pdf.relative_to(source.parent).as_posix()})",
                          source.read_text(encoding="utf-8"))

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
