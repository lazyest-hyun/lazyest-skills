#!/usr/bin/env python3
"""Match public Pick links locally. Read one UTF-8 URL per line from standard input."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

LANGUAGES = ("ko", "en", "zh-hant", "ja", "zh-hans", "id")
CATALOG = Path(__file__).resolve().parents[1] / "references" / "links.md"
DIGEST = "a30c22695dfe01372ca16b9674571669311318f2e633aa26340445442f8be328"
AS_OF = "2026-12-30"
JEONJU = "jeonju-hanok-stay-location"
GUIDE = (
    "https://github.com/lazyest-hyun/lazyest-skills/"
    "blob/main/skills/lazyest-guide/references/jeonju.md#"
)
WEB = "https://lazyest-hyun.github.io/lazyest-skills/"
GARDEN = "changdeok-garden-reservation-plan"
CHARGE = WEB + "charge.html#"
CHARGING = (
    "iphone-charge-80-limit",
    "iphone-charging-temperature",
    "iphone-liquid-connector-alert",
)
SITE = "https://lazyest.com"
PICK = "https://pick.lazyest.com/"
LINK = re.compile(r"\[([^\[\]\r\n]+)\]\((https://[^\s()]+)\)")
# Only plain, single tools with a lossless public toolbox key are eligible.
KEYS = {
    "photo-fit": "a", "pdf-check": "e", "seoul-museum": "i",
    "busan-markets": "j", "toyoko-stay": "k", "gangneung-bus": "l",
    "seomun-market": "m",
}

# The web guide has a different codebook from the portal toolbox.
# One charging tool covers three questions. Keep each question in articles.
CARD_CODES = {
    "ai-csv-settlement-real-test-2026": "o",
    "ai-qnet-2027-schedule-revision-test": "q",
    "ai-screenshot-redaction-real-test-2026": "m",
    "annual-leave-calendar-2027-rest-blocks": "l",
    "busan-fish-market-closed-days": "p",
    "daegu-seomun-market-night": "d",
    "gangneung-without-car": "g",
    "hotel-long-stay-cleaning": "h",
    "hotel-luggage-before-checkin": "t",
    "jeonju-hanok-stay-location": "j",
    "ledger-payout-matching-grain-real-test-2026": "r",
    "lotte-kinshicho-checkout-luggage-cost": "k",
    "pdf-compress-retain-search-links-real-test-2026": "f",
    "photo-exif-strip-orientation-real-test-2026": "i",
    "seoul-museum-reservations": "s",
    "toyoko-cancel-time-window": "c",
    "toyoko-luggage-before-checkin": "a",
    GARDEN: "n",
    **{topic: "e" for topic in CHARGING},
}


class LookupIssue(Exception):
    """A short stable code, without the input."""


def indexes():
    data = CATALOG.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise LookupIssue("catalog_changed")
    originals, tools = {}, {}
    for line in data.decode("utf-8").splitlines():
        if not line.startswith("| ["):
            continue
        *tasks, article = LINK.findall(line)
        title, url = article
        language, _, key, _ = url[len(PICK):].split("/")
        # The Jeonju guide is a language section in this repository.
        target_url = tasks[0][1]
        if key == JEONJU and target_url.startswith(GUIDE):
            target = language
        elif key == GARDEN:
            if len(tasks) != 1 or target_url != WEB + "seoul.html#" + language:
                raise LookupIssue("catalog_changed")
            target = language
        elif key in CHARGING:
            # The article stays Korean. Only the tool language changes.
            fragment = target_url[len(CHARGE):]
            if (language != "ko" or len(tasks) != 1 or not target_url.startswith(CHARGE)
                    or fragment not in LANGUAGES):
                raise LookupIssue("catalog_changed")
            target = fragment
        else:
            path = target_url.split("/")[3]
            target = path if path in LANGUAGES else "ko"
        record = {
            "language": target, "article_language": language, "topic": key,
            "article": url, "title": title, "tool_only": target != language,
            "actions": [{"label": label, "url": value} for label, value in tasks],
        }
        if target == language:
            originals[url] = record
        tools[(key, target)] = record
    return originals, tools


def catalog():
    return indexes()[0]


def prefix(lang):
    return SITE + ("" if lang == "ko" else "/" + lang) + "/"


def combine(entries):
    if len(entries) < 2:
        return None, "single_article"
    languages = {entry["language"] for entry in entries}
    if len(languages) > 1:
        return None, "mixed_languages"
    root = prefix(languages.pop())
    allowed = {root + key: code for key, code in KEYS.items()}
    codes = []
    for entry in entries:
        tasks = entry["actions"]
        if len(tasks) != 1 or tasks[0]["url"] not in allowed:
            return None, "keep_individual_links"
        codes.append(allowed[tasks[0]["url"]])
    if len(set(codes)) != len(codes):
        return None, "repeated_tool"
    return root + "toolbox#v1=" + "".join(codes), "combined"


def make_card(entries, localized, second):
    """Report what each reader can open. Never put the source URLs in the card."""
    if second not in LANGUAGES:
        raise LookupIssue("unsupported_language")
    first = entries[0]["language"]
    if any(row["language"] != first for row in entries):
        raise LookupIssue("choose_card_language")
    if first == second:
        raise LookupIssue("same_card_language")
    codes = []
    positions = []
    topics = []
    for row in entries:
        topic = row["topic"]
        code = CARD_CODES.get(topic)
        if not code:
            raise LookupIssue("catalog_changed")
        if code not in codes:
            codes.append(code)
            topics.append(topic)
        positions.append(codes.index(code) + 1)

    def side(language):
        fallback = []
        partial = []
        for number, topic in enumerate(topics, 1):
            tool = localized.get((topic, language))
            if tool is None:
                fallback.append(number)
            elif len(tool["actions"]) < len(localized[topic, "ko"]["actions"]):
                partial.append(number)
        return {
            "language": language, "url": WEB + "#v1." + language + "." + sequence,
            "korean_tools": fallback, "partial_tools": partial,
        }

    sequence = "".join(codes)
    return {
        "url": WEB + f"card.html#c1.{first}.{second}.{sequence}",
        "article_positions": positions,
        "left": side(first), "right": side(second),
    }


def resolve(text, lang=None, card_lang=None):
    if lang is not None and lang not in LANGUAGES:
        raise LookupIssue("unsupported_language")
    lines = text.replace("\r\n", "\n").removesuffix("\n").split("\n")
    if not 1 <= len(lines) <= 8 or not lines[0]:
        raise LookupIssue("expected_one_to_eight")
    records, localized = indexes()
    selected, seen = [], set()
    for line in lines:
        if not line.isascii() or not line.isprintable():
            raise LookupIssue("unlisted_address")
        link = line if line.endswith("/") else line + "/"
        if link not in records:
            raise LookupIssue("unlisted_address")
        entry = records[link]
        match = entry
        if lang is not None:
            other = (entry["topic"], lang)
            if other not in localized:
                raise LookupIssue("no_matching_tool")
            match = localized[other]
        if match["article"] in seen:
            raise LookupIssue("repeated_article")
        seen.add(match["article"])
        missing = len(entry["actions"]) - len(match["actions"])
        selected.append({"source": entry["article"], "unavailable_actions": missing, **match})
    bundle, why = combine(selected)
    recent = any(row["topic"] in (JEONJU, GARDEN, *CHARGING) for row in selected)
    as_of = "2026-12-31" if recent else AS_OF
    result = {"as_of": as_of, "articles": selected, "bundle": bundle, "reason": why}
    if card_lang is not None:
        result["card"] = make_card(selected, localized, card_lang)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", help="Request an edition: " + ", ".join(LANGUAGES))
    parser.add_argument("--card-lang", help="Add a bilingual QR card link with a second language")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(4097)
        if len(raw) > 4096:
            raise LookupIssue("input_too_long")
        if not raw.isascii():
            raise LookupIssue("unlisted_address")
        result = resolve(raw.decode("ascii"), args.lang, args.card_lang)
    except (OSError, ValueError, LookupIssue) as exc:
        error = str(exc) if isinstance(exc, LookupIssue) else "catalog_unavailable"
        print(json.dumps({"error": error}))
        return 2
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
