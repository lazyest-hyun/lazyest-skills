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
    def test_weekly_calls_and_page_numbers(self):
        stamp = "seoul-la-recurring-meeting-dst-2027"
        call = article("ko", stamp)
        docs = [u for u, topic in guide.PULSE.items() if topic.startswith("data-center-")]
        self.assertEqual(len(docs), 2)
        for lang in guide.LANGUAGES:
            result = guide.resolve(call, lang, guide_list=True)
            self.assertEqual(result["guide_list"]["url"], guide.WEB + f"#v4.{lang}.3")
            row, = result["articles"]
            self.assertEqual(row["article"], call)
            self.assertEqual(row["article_language"], "ko")
            self.assertEqual(row["tool_only"], lang != "ko")
            tail = ".html" if lang == "ko" else f"-{lang}.html"
            self.assertEqual(row["actions"][0]["url"], guide.WEB + "meeting-2027" + tail)
            for u in docs:
                if lang in ("en", "ko"):
                    row, = guide.resolve(u, lang)["articles"]
                    self.assertEqual(row["article"], u)
                    self.assertEqual(row["actions"][0]["url"], guide.WEB + "data-center" + tail)
                else:
                    with self.assertRaisesRegex(guide.LookupIssue, "no_matching_tool"):
                        guide.resolve(u, lang)
            if lang != "ko":
                with self.assertRaisesRegex(guide.LookupIssue, "unlisted_address"):
                    guide.resolve(article(lang, stamp))
        seq = [docs[0], call, docs[1]]
        data = guide.resolve("\n".join(seq), "en", "ja", True)
        self.assertEqual([a["source"] for a in data["articles"]], seq)
        self.assertIsNone(data["bundle"])
        self.assertEqual(data["card"]["url"], guide.WEB + "card.html#c4.en.ja.43")
        self.assertEqual(data["card"]["right"]["korean_tools"], [1])
        self.assertEqual(data["guide_list"]["article_positions"], [1, 2, 1])
        for u in seq:
            for tail in ["/", "?email=test", "#err", " more"]:
                with self.assertRaisesRegex(guide.LookupIssue, "unlisted_address"):
                    guide.resolve(u + tail)

    def test_work_card_and_direct_links(self):
        ids = ["meeting", "data-center", "hangul", "screen-diff"]
        for lang in guide.LANGUAGES:
            for key, phrase in zip(ids, ["weekly meetings", "26-260", "한영 오타", "스크린샷 비교"]):
                self.assertIn(key, {t["id"] for t in guide.browse(lang, phrase)["tasks"]})
            peer = "en" if lang == "ko" else "ko"
            data = guide.task_list("\n".join(ids), peer, lang)
            self.assertEqual(data["card"]["url"], guide.WEB + f"card.html#c4.{peer}.{lang}.3456")
            side = data["card"]["right"]
            self.assertEqual(side["korean_tools"], [] if lang in ("ko", "en") else [2, 3, 4])
            self.assertEqual(data["guide_list"]["url"], guide.WEB + f"#v4.{peer}.3456")
            tasks = data["guide_list"]["tasks"]
            suffix = ".html" if peer == "ko" else "-en.html"
            self.assertEqual(tasks[2]["actions"][0]["url"], guide.WEB + "hangul" + suffix)
            self.assertEqual(tasks[3]["actions"][0]["url"],
                             "https://lazyest-hyun.github.io/lazyest-qa/screen-diff" + suffix)
        self.assertEqual(guide.task_list("screenshot\nscreen-diff", "ko", "en")["card"]["url"],
                         guide.WEB + "card.html#c4.ko.en.m6")
        for unsafe in ["26-260", "dkssud", "meeting?start=1", "https://example.invalid"]:
            with self.assertRaisesRegex(guide.LookupIssue, "unknown_task"):
                guide.task_list(unsafe, "en")

    def test_companions_see_the_same_market(self):
        for lang in guide.LANGUAGES:
            for peer in guide.LANGUAGES:
                if peer == lang:
                    continue
                pair = guide.task_list("seomun\nask-seomun", lang, peer)
                self.assertEqual(pair["card"]["url"], guide.WEB + f"card.html#c5.{lang}.{peer}.dX")
                for key, code in (("guide_list", lang), ("right", peer)):
                    side = pair[key] if key == "guide_list" else pair["card"][key]
                    suffix = "" if code == "ko" else "-" + code
                    self.assertEqual(side["url"], guide.WEB + f"#v5.{code}.dX")
                    self.assertEqual(side["tasks"][1]["actions"][0]["url"],
                                     guide.WEB + f"place-card{suffix}.html#seomun")

    def test_two_markets_and_a_bus(self):
        tasks = guide.task_list("ask-sokcho\nask-gangneung\ngangneung", "ja", "ko")
        self.assertEqual(tasks["guide_list"]["url"], guide.WEB + "#v5.ja.UVg")
        items = tasks["guide_list"]["tasks"]
        self.assertEqual([t["actions"][0]["url"].split("#")[1] for t in items[:2]],
                         ["sokcho", "gangneung"])
        hits = {x["id"] for x in guide.browse("ko", "중앙시장")["tasks"]}
        self.assertTrue({"ask-sokcho", "ask-gangneung"}.issubset(hits))

    def test_new_articles_use_only_the_editions_offered(self):
        addresses = [u for u, r in guide.catalog().items() if r["topic"] in guide.ARTICLE_STARTS]
        self.assertEqual(len(addresses), 11)
        count = 0
        for url in addresses:
            topic = guide.catalog()[url]["topic"]
            key = guide.ARTICLE_STARTS[topic]
            for lang in guide.LANGUAGES:
                target = guide.start_url(key, lang)
                if target is None:
                    with self.assertRaisesRegex(guide.LookupIssue, "no_matching_tool"):
                        guide.resolve(url, lang)
                    continue
                one = guide.resolve(url, lang, guide_list=True)
                row = one["articles"][0]
                self.assertEqual(row["source"], url)
                self.assertEqual(row["actions"][0]["url"], target)
                self.assertEqual(one["guide_list"]["url"], guide.WEB + f"#v5.{lang}.{key}")
                count += 1
        self.assertEqual(count, 57)

    def test_clipboard_and_connections_keep_the_exercise(self):
        tasks = guide.task_list("clipboard\ndelete-one\nkeep-pin\nsync-choice", "id", "en")
        self.assertEqual(tasks["guide_list"]["url"], guide.WEB + "#v5.id.CHIJ")
        items = tasks["guide_list"]["tasks"]
        self.assertEqual([t["actions"][0]["url"].split("#")[1] for t in items],
                         ["clear", "one", "keep", "sync"])
        cables = guide.task_list("two-hdmi\nhdmi-usbc\nhub-4k60", "ko")
        self.assertEqual([t["actions"][0]["url"].split("#")[1]
                          for t in cables["guide_list"]["tasks"]],
                         ["two.hh", "two.hc", "hub.60.any"])
        fallback = guide.task_list("benefits\nfile-groups", "ko", "ja")
        self.assertEqual(fallback["card"]["right"]["korean_tools"], [1, 2])
        for value in ("ask-seomun?x", "ask-home", "ask-gangneung#other", "clipboard note"):
            with self.assertRaisesRegex(guide.LookupIssue, "unknown_task"):
                guide.task_list(value, "en")

    def test_real_catalog(self):
        rows = guide.catalog()
        self.assertEqual(len(rows), 120)
        self.assertEqual(sum(len(v["actions"]) for v in rows.values()), 129)
        self.assertEqual(Counter(x["language"] for x in rows.values()),
                         {lang: 40 if lang == "ko" else 16 for lang in guide.LANGUAGES})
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
        original = {k: v for k, v in links.items() if k[0] not in guide.WORK_PAGES
                    and k[0] not in guide.ARTICLE_STARTS}
        self.assertEqual(len(original), 168)
        self.assertEqual(sum(len(r["actions"]) for r in original.values()), 182)
        self.assertEqual(sum(r["tool_only"] for r in original.values()), 62)
        self.assertEqual(len(links), 168 + 6 + 2 * 2 + 27)
        self.assertEqual(sum(len(v["actions"]) for v in links.values()), 182 + 10 + 27)
        self.assertEqual(sum(v["tool_only"] for v in links.values()), 62 + 5 + 2 + 16)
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

    def test_travel_articles_and_pulse(self):
        palace = article("en", "seoul-palaces")
        fees = article("ko", "palace-tickets-family")
        jeju = article("ja", "jeju-east-coast-stay")
        mobile = article("ko", "japan-mobile-data-options")
        story, source = [url for url, topic in guide.PULSE.items() if topic.startswith("wellness-")]
        items = [palace, jeju, fees, story, mobile, source]
        for lang in guide.LANGUAGES:
            other = "ja" if lang == "ko" else "ko"
            result = guide.resolve("\n".join(items), lang, other, True)
            rows = result["articles"]
            self.assertEqual([x["source"] for x in rows], items)
            self.assertEqual([len(x["actions"]) for x in rows], [1, 2, 1, 1, 1, 1])
            self.assertEqual([x["article"] for x in rows[3::2]], [story, source])
            self.assertEqual([x["tool_only"] for x in rows[3::2]], [lang != "ko"] * 2)
            self.assertEqual(result["card"]["url"], guide.WEB + f"card.html#c3.{lang}.{other}.zv21")
            self.assertEqual(result["guide_list"]["article_positions"], [1, 2, 1, 3, 4, 3])
            self.assertEqual(guide.resolve(jeju, lang, other)["card"]["url"],
                             guide.WEB + f"card.html#c2.{lang}.{other}.v")
            self.assertEqual(result["guide_list"]["url"], guide.WEB + f"#v3.{lang}.zv21")
            self.assertEqual(result["articles"][0]["actions"], result["articles"][2]["actions"])
            self.assertIsNone(result["bundle"])

    def test_only_known_pulse_links(self):
        source = next(iter(guide.PULSE))
        for text in [source + "?data=example", source + "#alias", source.replace("pulse.", "pick."),
                     source.replace("https:", "http:"), source.replace("issue-", "other-"),
                     "https://pulse.lazyest.com/posts/", source + "another"]:
            with self.assertRaisesRegex(guide.LookupIssue, "unlisted_address"):
                guide.resolve(text)

    def test_task_discovery_does_not_auto_choose(self):
        for lang in guide.LANGUAGES:
            items = guide.browse(lang)["tasks"]
            self.assertEqual(len(items), 62)
            self.assertEqual(len({v["id"] for v in items}), 62)
            for row in items:
                exact = guide.browse(lang, row["name"])["tasks"]
                self.assertIn(row, exact)
                if row["status"] == "unavailable":
                    self.assertEqual(row["actions"], [])
                    with self.assertRaisesRegex(guide.LookupIssue, "no_matching_tool"):
                        guide.task_list(row["id"], lang)
                else:
                    self.assertEqual(guide.task_list(row["id"], lang), guide.task_list(row["name"], lang))
        self.assertEqual([x["id"] for x in guide.browse("en", "제주 버스")["tasks"]], ["jeju"])
        self.assertGreater(len(guide.browse("ja", "荷物")["tasks"]), 1)
        self.assertEqual(guide.browse("ko", "imaginary-sample-task")["tasks"], [])
        with self.assertRaisesRegex(guide.LookupIssue, "unknown_task"):
            guide.task_list("荷物", "ja")

    def test_mixed_task_names_and_scripts(self):
        answer = guide.task_list("jeju\n웰니스 관광지\nMobile data in Japan\n荷物の個数", "ko", "ja")
        self.assertEqual(answer["card"]["url"], guide.WEB + "card.html#c3.ko.ja.v21b")
        self.assertEqual(answer["card"]["right"]["url"], guide.WEB + "#v3.ja.v21b")
        self.assertEqual(answer["guide_list"]["url"], guide.WEB + "#v3.ko.v21b")
        self.assertEqual(answer["guide_list"]["tasks"][-1]["actions"][0]["url"], guide.WEB + "luggage.html#ko")
        self.assertEqual(answer["card"]["right"]["korean_tools"], [])
        self.assertEqual(guide.task_list("jeonju\nbag-count", "en")["guide_list"]["url"],
                         guide.WEB + "#v1.en.jb")
        gaps = guide.task_list("csv\nscreenshot\nleave", "ko", "en")["card"]["right"]
        self.assertEqual(gaps["korean_tools"], [1])
        self.assertEqual(gaps["partial_tools"], [2, 3])
        self.assertEqual(gaps["tasks"][0]["actions"], [])
        self.assertEqual(guide.task_list("palaces\njeju", "ko")["guide_list"]["url"],
                         guide.WEB + "#v2.ko.zv")

    def test_task_limits_and_omitted_input(self):
        for text, reason in [
            ("", "expected_one_to_eight"), ("tea\n잎차와 티백", "repeated_task"),
            ("jeju\nwellness\nseoul\ntea\nbusan\nmuseum\nphoto\niphone\nleave", "expected_one_to_eight"),
            ("jeju\n\ntea", "unknown_task"), ("jeju\u200b", "unknown_task"),
            ("https://pick.lazyest.com/ko/articles/not-a-task/", "unknown_task"),
            ("jeju\nprivate-query-example", "unknown_task"),
        ]:
            raw = run(text.encode(), "--lang", "ko", "--tasks")
            self.assertEqual((raw.returncode, raw.stderr), (2, b""))
            self.assertEqual(json.loads(raw.stdout), {"error": reason})
        for raw, args, message in [
            (b"jeju", ["--tasks"], "choose_task_language"),
            (b"tea", ["--tasks", "--lang", "en", "--card-lang", "en"], "same_card_language"),
            (b"tea", ["--search", "--lang", "xx"], "unsupported_language"),
            (b"jeju\ntea", ["--search", "--lang", "ja"], "expected_one_keyword_line"),
            (b"tea", ["--search", "--lang", "en", "--card-lang", "ko"], "choose_tasks_first"),
            (b"\xff", ["--tasks", "--lang", "ko"], "invalid_utf8"),
            (b"a" * 4097, ["--search", "--lang", "ko"], "input_too_long"),
        ]:
            result = run(raw, *args)
            self.assertEqual((result.returncode, result.stderr), (2, b""))
            self.assertEqual(json.loads(result.stdout), {"error": message})

    def test_task_examples_from_another_directory(self):
        q = run("제주 버스\n".encode(), "--lang", "ko", "--search")
        self.assertEqual([x["id"] for x in json.loads(q.stdout)["tasks"]], ["jeju"])
        group = run(b"jeju\nwellness\n", "--lang", "ko", "--tasks", "--card-lang", "ja")
        self.assertEqual(json.loads(group.stdout)["card"]["url"], guide.WEB + "card.html#c3.ko.ja.v2")
        self.assertEqual(len(json.loads(run(b"", "--browse", "--lang", "id").stdout)["tasks"]), 62)


if __name__ == "__main__":
    unittest.main()
