"""Offline tests for the reader guide. Run with python3 -IB tests/test_guide.py."""
import importlib.util
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/lazyest-guide/scripts/find.py"
SPEC = importlib.util.spec_from_file_location("reader", SCRIPT)
guide = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(guide)
BUS = "gangneung-without-car"
SEOUL = "seoul-museum-reservations"
CANCEL = "toyoko-cancel-time-window"
BAGS = "lotte-kinshicho-checkout-luggage-cost"
REDACT = "ai-screenshot-redaction-real-test-2026"


def article(language, topic):
    return "https://pick.lazyest.com/" + language + "/articles/" + topic + "/"


def run(data, *args):
    return subprocess.run([sys.executable, "-IB", str(SCRIPT), *args], input=data,
                          capture_output=True, timeout=10)


class GuideTest(unittest.TestCase):
    def test_real_catalog(self):
        rows = guide.catalog()
        self.assertEqual(len(rows), 80)
        self.assertEqual(sum(len(v["actions"]) for v in rows.values()), 83)
        self.assertEqual(Counter(x["language"] for x in rows.values()),
                         {lang: 25 if lang == "ko" else 11 for lang in guide.LANGUAGES})
        for url, row in rows.items():
            data = guide.resolve(url.rstrip("/"))
            self.assertIsNone(data["bundle"])
            self.assertEqual(data["articles"][0], {"source": url, "unavailable_actions": 0, **row})

    def test_full_pack_and_family_list(self):
        cases = [
            ("tea-bag-leaf-tea", "u", "tea", True),
            ("nutrition-label-serving-versus-package", "y", "label", False),
            ("seoul-shilla-baby-cot-request", "x", "amenities", False),
            ("ttukseom-sledding-hangang-bus-stamp-2026", "w", "winter", True),
        ]
        for code in guide.LANGUAGES:
            peer = "en" if code == "ko" else "ko"
            for topic, letter, page, korean in cases:
                url = article("ko", topic)
                data = guide.resolve(url, code, peer, guide_list=True)
                row = data["articles"][0]
                self.assertEqual(data["as_of"], "2026-12-31")
                self.assertEqual(row["article"], url if korean else article(code, topic))
                self.assertEqual(row["tool_only"], korean and code != "ko")
                self.assertEqual(row["actions"][0]["url"], guide.WEB + page + ".html#" + code)
                self.assertEqual(data["guide_list"]["url"], guide.WEB + "#v2." + code + "." + letter)
                self.assertEqual(data["card"]["left"]["url"], data["guide_list"]["url"])
                self.assertEqual(data["card"]["url"], guide.WEB + f"card.html#c2.{code}.{peer}.{letter}")
                self.assertEqual(data["card"]["right"]["korean_tools"], [])

    def test_guide_list_preserves_original_versions_and_positions(self):
        repeated = [article("ko", key) for key in guide.CHARGING]
        text = "\n".join([article("ko", BUS), *repeated, article("ko", SEOUL)])
        self.assertNotIn("guide_list", guide.resolve(text))
        a = guide.resolve(text, guide_list=True)["guide_list"]
        self.assertEqual(a["url"], guide.WEB + "#v1.ko.ges")
        self.assertEqual(a["article_positions"], [1, 2, 2, 2, 3])
        source = text + "\n" + article("ko", "tea-bag-leaf-tea")
        b = guide.resolve(source, guide_list=True)["guide_list"]
        self.assertEqual(b["url"], guide.WEB + "#v2.ko.gesu")
        self.assertEqual(b["article_positions"], [1, 2, 2, 2, 3, 4])
        self.assertNotIn("pick.", b["url"])

    def test_one_language_command(self):
        mixed = article("ko", "tea-bag-leaf-tea") + "\n" + article("ja", "nutrition-label-serving-versus-package")
        fail = run(mixed.encode(), "--guide-list")
        self.assertEqual(fail.returncode, 2)
        self.assertEqual(json.loads(fail.stdout), {"error": "choose_list_language"})
        ok = run(mixed.encode(), "--lang", "en", "--guide-list", "--card-lang", "ko")
        self.assertEqual(ok.returncode, 0)
        result = json.loads(ok.stdout)
        self.assertEqual(result["guide_list"]["url"], guide.WEB + "#v2.en.uy")
        self.assertEqual(result["card"]["url"], guide.WEB + "card.html#c2.en.ko.uy")
        self.assertIsNone(result["bundle"])
        rejected = run((mixed + "?guest=sample").encode(), "--lang", "en", "--guide-list")
        self.assertEqual(rejected.returncode, 2)
        self.assertEqual(json.loads(rejected.stdout), {"error": "unlisted_address"})

    def test_charging_guides_preserve_the_source_and_open_the_requested_language(self):
        topics = ["iphone-charge-80-limit", "iphone-charging-temperature", "iphone-liquid-connector-alert"]
        originals = [article("ko", topic) for topic in topics]
        for code in guide.LANGUAGES:
            row = guide.resolve("\n".join(originals), code)
            self.assertIsNone(row["bundle"])
            self.assertEqual(row["reason"], "keep_individual_links")
            self.assertEqual([item["source"] for item in row["articles"]], originals)
            self.assertEqual([item["article"] for item in row["articles"]], originals)
            self.assertEqual(len({item["actions"][0]["label"] for item in row["articles"]}), 3)
            for item in row["articles"]:
                self.assertEqual(item["article_language"], "ko")
                self.assertEqual(item["language"], code)
                self.assertEqual(item["tool_only"], code != "ko")
                self.assertEqual(item["unavailable_actions"], 0)
                self.assertEqual([a["url"] for a in item["actions"]],
                                 ["https://lazyest-hyun.github.io/lazyest-skills/charge.html#" + code])

    def test_no_guessed_translation_or_saved_safety_answer(self):
        for extra in [article("ja", "iphone-charge-80-limit"),
                      article("ko", "iphone-liquid-connector-alert") + "#dry",
                      "https://lazyest-hyun.github.io/lazyest-skills/charge.html#ja",
                      "https://lazyest-hyun.github.io/lazyest-skills/reading.html"]:
            with self.assertRaisesRegex(guide.LookupIssue, "unlisted_address"):
                guide.resolve(extra)
        with self.assertRaisesRegex(guide.LookupIssue, "repeated_article"):
            guide.resolve("\n".join([article("ko", "iphone-charging-temperature")] * 2))

    def test_seoul_locales(self):
        for code in guide.LANGUAGES:
            data = guide.resolve(article("ja", "changdeok-garden-reservation-plan"), code)
            self.assertEqual(data["as_of"], "2026-12-31")
            self.assertNotIn("card", data)
            entry, = data["articles"]
            self.assertEqual(entry["article_language"], code)
            self.assertEqual(entry["actions"][0]["url"],
                             "https://lazyest-hyun.github.io/lazyest-skills/seoul.html#" + code)

    def test_two_languages_from_different_articles(self):
        lines = [article("ja", "changdeok-garden-reservation-plan"), article("en", BUS),
                 article("id", "daegu-seomun-market-night"), article("ko", "busan-fish-market-closed-days")]
        text = "\n".join(lines)
        raw = run(text.encode(), "--lang", "ko", "--card-lang", "en")
        self.assertEqual((raw.returncode, raw.stderr), (0, b""))
        result = json.loads(raw.stdout)
        pair = result.pop("card")
        self.assertEqual(result, guide.resolve(text, "ko"))
        host = "https://lazyest-hyun.github.io/lazyest-skills/"
        self.assertEqual(pair["url"], host + "card.html#c1.ko.en.ngdp")
        self.assertEqual(pair["article_positions"], [1, 2, 3, 4])
        for key, code in zip(("left", "right"), ("ko", "en")):
            self.assertEqual(pair[key], {"language": code, "url": host + "#v1." + code + ".ngdp",
                                         "korean_tools": [], "partial_tools": []})

    def test_one_guide_for_multiple_questions(self):
        lines = [article("ko", topic) for topic in ["iphone-liquid-connector-alert", BUS,
                                                     "iphone-charging-temperature", "iphone-charge-80-limit"]]
        data = guide.resolve("\n".join(lines), card_lang="id")
        self.assertEqual(len(data["articles"]), 4)
        self.assertEqual(data["card"]["article_positions"], [1, 2, 1, 1])
        self.assertTrue(data["card"]["url"].endswith("#c1.ko.id.eg"))

    def test_visible_limitations(self):
        lines = [article("ko", topic) for topic in [REDACT, "annual-leave-calendar-2027-rest-blocks",
                                                     "ai-csv-settlement-real-test-2026"]]
        data = guide.resolve("\n".join(lines), card_lang="en")["card"]
        self.assertEqual(data["right"]["korean_tools"], [3])
        self.assertEqual(data["right"]["partial_tools"], [1, 2])
        self.assertEqual(data["left"]["partial_tools"], [])
        other = guide.resolve(lines[0], "en", "zh-hant")["card"]
        self.assertEqual(other["left"]["partial_tools"], [1])
        self.assertEqual(other["right"]["korean_tools"], [1])
        with self.assertRaisesRegex(guide.LookupIssue, "no_matching_tool"):
            guide.resolve(lines[-1], "ja", "ko")

    def test_declined_cards(self):
        bus = article("ko", BUS)
        for text, lang, msg in [(bus, "ko", "same_card_language"),
                                (bus, "ja.x", "unsupported_language"),
                                (bus + "\n" + article("ja", SEOUL), "id", "choose_card_language"),
                                (bus + "?note=demo", "en", "unlisted_address")]:
            raw = run(text.encode(), "--card-lang", lang)
            self.assertEqual((raw.returncode, raw.stderr), (2, b""))
            self.assertEqual(json.loads(raw.stdout), {"error": msg})

    def test_localized_permutations(self):
        for lang in guide.LANGUAGES:
            for order, keys in [([BUS, SEOUL], "li"), ([SEOUL, BUS], "il")]:
                lines = [article("en", order[0]), article("ja", order[1])]
                data = guide.resolve("\r\n".join(lines) + "\r\n", lang)
                self.assertEqual([v["source"] for v in data["articles"]], lines)
                self.assertEqual([v["article"] for v in data["articles"]],
                                 [article(lang, name) for name in order])
                self.assertEqual(data["bundle"], guide.prefix(lang) + "toolbox#v1=" + keys)

    def test_preserve_distinct_editions(self):
        data = guide.resolve(article("zh-hans", BUS) + "\n" + article("zh-hant", SEOUL))
        self.assertEqual(data["reason"], "mixed_languages")
        self.assertIsNone(data["bundle"])
        self.assertEqual([r["language"] for r in data["articles"]], ["zh-hans", "zh-hant"])

    def test_keep_individual_conditions(self):
        data = guide.resolve(article("ko", CANCEL) + "\n" + article("id", BAGS), "ko")
        self.assertEqual(data["reason"], "keep_individual_links")
        self.assertIsNone(data["bundle"])
        self.assertEqual([x["url"] for row in data["articles"] for x in row["actions"]], [
            "https://lazyest.com/toyoko-stay#task=cancel",
            "https://lazyest.com/toyoko-stay#task=shorten",
            "https://lazyest.com/hotel-bags#set=kinshicho",
        ])

    def test_preserve_editor_and_checker(self):
        row = guide.resolve(article("ko", REDACT))["articles"][0]
        self.assertEqual([x["url"] for x in row["actions"]], [
            "https://design.lazyest.com/studio/capture-markup/",
            "https://lazyest.com/screen-check",
        ])

    def test_preserve_date_ranges(self):
        result = guide.resolve(article("ko", "annual-leave-calendar-2027-rest-blocks"))
        self.assertEqual([t["url"].split("#")[1] for t in result["articles"][0]["actions"]],
                         ["range=0911-0919", "dates=0913-0917"])

    def test_tools_without_an_article_in_that_language(self):
        entries, links = guide.indexes()
        self.assertEqual(len(links), 132)
        self.assertEqual(sum(len(v["actions"]) for v in links.values()), 140)
        self.assertEqual(sum(v["tool_only"] for v in links.values()), 27 + 5 * (len(guide.LANGUAGES) - 1))
        source = article("ko", REDACT)
        item = guide.resolve(source, "en")["articles"][0]
        self.assertEqual(item["article_language"], "ko")
        self.assertEqual(item["article"], source)
        self.assertEqual(item["language"], "en")
        self.assertEqual(item["unavailable_actions"], 1)
        self.assertTrue(item["tool_only"])
        self.assertEqual([x["url"] for x in item["actions"]], ["https://lazyest.com/en/screen-check"])
        calendar = article("ko", "annual-leave-calendar-2027-rest-blocks")
        offered = guide.resolve(calendar, "ja")["articles"][0]
        self.assertEqual(offered["actions"][0]["url"],
                         "https://lazyest.com/ja/calendar-2027#dates=0913-0917")
        self.assertEqual(offered["unavailable_actions"], 1)

    def test_no_silent_fallback(self):
        with self.assertRaisesRegex(guide.LookupIssue, "no_matching_tool"):
            guide.resolve(article("ja", BUS) + "\n" + article("ko", "ai-csv-settlement-real-test-2026"), "en")
        with self.assertRaisesRegex(guide.LookupIssue, "unsupported_language"):
            guide.resolve(article("ja", BUS), "fr")

    def test_no_repeated_choice(self):
        with self.assertRaisesRegex(guide.LookupIssue, "repeated_article"):
            guide.resolve(article("ja", BUS) + "\n" + article("en", BUS), "id")

    def test_reject_unlisted_or_modified_address(self):
        base = article("ko", BUS)
        for other in [base + "?foo", base + "#tag", base + "/", " " + base, base + " ",
                      base.replace("https:", "http:"), base.replace(".com/", ".com.example/"),
                      base.replace("/ko/", "/en/../ko/"), base + "\n\n", "가짜 주소",
                      article("id", "not-in-table"), base.replace("ko", "KO")]:
            with self.assertRaises(guide.LookupIssue):
                guide.resolve(article("ja", SEOUL) + "\n" + other)

    def test_limits(self):
        rows = list(guide.catalog())
        self.assertEqual(len(guide.resolve("\n".join(rows[:8]))["articles"]), 8)
        for other in ["", "\n", "\n".join(rows[:9])]:
            with self.assertRaisesRegex(guide.LookupIssue, "expected_one_to_eight"):
                guide.resolve(other)

    def test_cli_from_another_directory(self):
        data = (article("en", BUS) + "\n" + article("ja", SEOUL)).encode()
        result = run(data, "--lang", "zh-hant")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["bundle"],
                         "https://lazyest.com/zh-hant/toolbox#v1=li")

    def test_cli_errors_omit_input(self):
        for data in [b"", b"\xff", b"x" * 4097, b"invalid", b"https://example.invalid/?note=demo"]:
            result = run(data)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stderr, b"")
            self.assertEqual(list(json.loads(result.stdout)), ["error"])
            self.assertNotIn(b"demo", result.stdout)


if __name__ == "__main__":
    unittest.main()
