"""Offline checks for the two-person checklist and the Japanese counter phrases."""
import base64
import hashlib
import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "skills/lazyest-guide"
HTML = (GUIDE / "assets/luggage.html").read_text(encoding="utf-8")
NOTES = (GUIDE / "references/luggage.md").read_text(encoding="utf-8")
LANGS = {"ja", "ko", "en", "zh-hans", "zh-hant", "id"}


def data(name):
    return json.loads(re.search(r"const " + name + r"=(\{.*\});$", HTML, re.M)[1])


class TravelFiles(unittest.TestCase):
    def test_inline_script_and_network_policy(self):
        script, = re.findall(r"<script>(.+?)</script>", HTML, re.S)
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn(f"script-src 'sha256-{digest}'", HTML)
        for rule in ("default-src 'none'", "connect-src 'none'", "form-action 'none'",
                     "base-uri 'none'", "img-src data:"):
            self.assertIn(rule, HTML)
        self.assertNotRegex(HTML, r"<(form|iframe|link|embed|object)\b| src=| on\w+=|@import ")
        self.assertNotRegex(script, r"\b(fetch|postMessage|XMLHttpRequest|sendBeacon|WebSocket|"
                                    r"sessionStorage|localStorage|indexedDB|cookie|innerHTML)\b")

    def test_languages_and_phrases(self):
        messages = data("phrases")
        self.assertEqual(set(messages), LANGS)
        self.assertEqual(NOTES.count("\n## "), 6)
        jp = re.findall(r"^> (.+)$", NOTES, re.M)
        self.assertEqual(len(jp), 24)
        self.assertEqual(len(set(jp)), 4)
        self.assertEqual(jp, jp[:4] * 6)
        for k, text in messages.items():
            self.assertEqual(len(text), 7)
            for line, counts in zip(text[3:], (["a"], ["a", "b", "n"],
                                               ["a", "b", "n"], ["a", "b"])):
                self.assertEqual(re.findall(r"\{([abn])\}", line), counts, k)
        for phrase, required in zip(messages["ja"][3:],
                                    ("一つも", "残りの", "多い", "すべて私たちの")):
            self.assertIn(required, phrase)

    def test_public_links_only(self):
        catalog = data("catalog")
        self.assertEqual(set(catalog), LANGS)
        for lang, entry in catalog.items():
            fragment = entry["heading"].lower().replace(" ", "-")
            expected = "https://github.com/lazyest-hyun/lazyest-going-out#" + fragment
            self.assertEqual(unquote(entry["url"]), expected)
            self.assertIn(expected, unquote(NOTES))
            base = "https://lazyest.com/" + (lang + "/" if lang != "ko" else "")
            self.assertIn("(" + base + "hotel-bags)", NOTES)
            for role in "AB":
                self.assertEqual(entry[role]["link"], base + "checklist-cards#set=door")
        self.assertEqual(NOTES.count("](../assets/luggage.html)"), 6)

    def test_downloads_are_unticked_starter_lists(self):
        identifiers = set()
        for page in data("catalog").values():
            for role in "AB":
                card = page[role]
                header, payload = card["file"].split(",")
                self.assertEqual(header, "data:application/json;base64")
                doc = json.loads(base64.b64decode(payload, validate=True))
                self.assertEqual(set(doc), {"schemaVersion", "hostAPI", "id", "version",
                                            "title", "settings"})
                self.assertEqual(set(doc["settings"]), {"schemaVersion", "fields"})
                self.assertEqual(doc["schemaVersion"], 2)
                identifiers.add(doc["id"])
                fields = doc["settings"]["fields"]
                self.assertEqual(len(fields), 6)
                self.assertEqual(len(card["text"]), 6)
                for i, item in enumerate(fields, 1):
                    self.assertEqual(item, {"key": f"item-{i}", "kind": "bool",
                                            "label": f"{role}{i} · {card['text'][i - 1]}",
                                            "default": False})
                    self.assertIs(item["default"], False)
        self.assertEqual(len(identifiers), 12)


if __name__ == "__main__":
    unittest.main()
