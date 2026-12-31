#!/usr/bin/env python3
"""Find a Lazyest tool offline by task or by public Pick and Pulse links."""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

LANGUAGES = ("ko", "en", "zh-hant", "ja", "zh-hans", "id")
CATALOG = Path(__file__).resolve().parents[1] / "references" / "links.md"
DIGEST = "31432d6e86bd32f40da95aa174f06685eb196d76238b200949d8145728456fc1"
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
SHOP_AND_FAMILY = {
    "tea-bag-leaf-tea": ("u", "tea"),
    "nutrition-label-serving-versus-package": ("y", "label"),
    "seoul-shilla-baby-cot-request": ("x", "amenities"),
    "ttukseom-sledding-hangang-bus-stamp-2026": ("w", "winter"),
}
SITE = "https://lazyest.com"
PICK = "https://pick.lazyest.com/"
LINK = re.compile(r"\[([^\[\]\r\n]+)\]\((https://[^\s()]+)\)")
PULSE = {
    "https://pulse.lazyest.com/curations/issue-96fd3b1fd6ab3e509a81/": "wellness-jeju",
    "https://pulse.lazyest.com/posts/4fdf1d0cd0833474fc4180b/": "wellness-korea",
    "https://pulse.lazyest.com/curations/issue-069fb678038e8a5ef168/": "data-center-pages",
    "https://pulse.lazyest.com/posts/3e4ad65433a10400a4e6c14/": "data-center-release",
}
TRAVEL_PAGES = {
    "palace-tickets-family": ("z", ("palaces",)),
    "seoul-palaces": ("z", ("palaces",)),
    "jeju-east-coast-stay": ("v", ("jeju-bus", "jeju-stay")),
    "japan-mobile-data-options": ("1", ("japan-data",)),
    "wellness-jeju": ("2", ("korea-rest",)),
    "wellness-korea": ("2", ("korea-rest",)),
}
# These three public articles are in Korean. Column two stays in Korean.
WORK_PAGES = {
    "seoul-la-recurring-meeting-dst-2027": ("3", "meeting-2027", LANGUAGES),
    "data-center-pages": ("4", "data-center", ("ko", "en")),
    "data-center-release": ("4", "data-center", ("ko", "en")),
}
DIRECT = {
    "5": (WEB, "hangul", "한영 오타 변환하기 · dkssud → 안녕",
          "Fix a Korean keyboard mix-up · dkssud → 안녕"),
    "6": ("https://lazyest-hyun.github.io/lazyest-qa/", "screen-diff",
          "화면 두 장에서 바뀐 부분 찾기", "Find changes between two screenshots"),
}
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
    **{key: pair[0] for key, pair in TRAVEL_PAGES.items()},
    **{topic: pair[0] for topic, pair in SHOP_AND_FAMILY.items()},
    **{topic: "e" for topic in CHARGING},
    **{topic: spec[0] for topic, spec in WORK_PAGES.items()},
}


class LookupIssue(Exception):
    """A short stable code, without the input."""


def travel_language(tasks, pages):
    for lang in LANGUAGES:
        ending = ".html" if lang == "ko" else f"-{lang}.html"
        if [dest for _, dest in tasks] == [WEB + page + ending for page in pages]:
            return lang
    raise LookupIssue("catalog_changed")


def guide_version(codes):
    if any(code in "3456" for code in codes):
        return 4
    if any(code in "12" for code in codes):
        return 3
    return 2 if any(code in "uyxwzv" for code in codes) else 1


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
        if url in PULSE:
            language, key = "ko", PULSE[url]
        elif url.startswith(PICK):
            language, segment, key, end = url[len(PICK):].split("/")
            if language not in LANGUAGES or segment != "articles" or end:
                raise LookupIssue("catalog_changed")
        else:
            raise LookupIssue("catalog_changed")
        # The Jeonju guide is a language section in this repository.
        target_url = tasks[0][1]
        if key == JEONJU and target_url.startswith(GUIDE):
            target = language
        elif key == GARDEN:
            if len(tasks) != 1 or target_url != WEB + "seoul.html#" + language:
                raise LookupIssue("catalog_changed")
            target = language
        elif key in SHOP_AND_FAMILY:
            code, page = SHOP_AND_FAMILY[key]
            target = target_url.partition("#")[2]
            expected_source = "ko" if code in ("u", "w") else target
            if (len(tasks) != 1 or target not in LANGUAGES or language != expected_source
                    or target_url != WEB + page + ".html#" + target):
                raise LookupIssue("catalog_changed")
        elif key in WORK_PAGES:
            _, page, editions = WORK_PAGES[key]
            if language != "ko" or len(tasks) != 1:
                raise LookupIssue("catalog_changed")
            target = travel_language(tasks, [page])
            if target not in editions:
                raise LookupIssue("catalog_changed")
        elif key in TRAVEL_PAGES:
            _, pages = TRAVEL_PAGES[key]
            target = travel_language(tasks, pages)
            if url not in PULSE and language != target:
                raise LookupIssue("catalog_changed")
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
        if (key, target) in tools:
            raise LookupIssue("catalog_changed")
        if target == language:
            if url in originals:
                raise LookupIssue("catalog_changed")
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


def guide_links(entries, localized, languages):
    """Build list URLs using a first-occurrence mapping for each tool."""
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
            "language": language, "url": WEB + f"#v{version}.{language}.{sequence}",
            "korean_tools": fallback, "partial_tools": partial,
        }

    sequence = "".join(codes)
    version = guide_version(sequence)
    return positions, version, sequence, [side(lang) for lang in languages]


def make_list(entries, localized):
    first = entries[0]["language"]
    if any(row["language"] != first for row in entries):
        raise LookupIssue("choose_list_language")
    positions, _, _, sides = guide_links(entries, localized, [first])
    return {**sides[0], "article_positions": positions}


def make_card(entries, localized, second):
    """Report what each reader can open. Never put the source URLs in the card."""
    if second not in LANGUAGES:
        raise LookupIssue("unsupported_language")
    first = entries[0]["language"]
    if any(row["language"] != first for row in entries):
        raise LookupIssue("choose_card_language")
    if first == second:
        raise LookupIssue("same_card_language")
    positions, version, sequence, sides = guide_links(entries, localized, [first, second])
    return {
        "url": WEB + f"card.html#c{version}.{first}.{second}.{sequence}",
        "article_positions": positions,
        "left": sides[0], "right": sides[1],
    }


def resolve(text, lang=None, card_lang=None, guide_list=False):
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
    updates = (JEONJU, GARDEN, *CHARGING, *SHOP_AND_FAMILY, *TRAVEL_PAGES, *WORK_PAGES)
    recent = any(row["topic"] in updates for row in selected)
    as_of = "2026-12-31" if recent else AS_OF
    result = {"as_of": as_of, "articles": selected, "bundle": bundle, "reason": why}
    if card_lang is not None:
        result["card"] = make_card(selected, localized, card_lang)
    if guide_list:
        result["guide_list"] = make_list(selected, localized)
    return result


# Task ID, list code, corresponding local topic and names in LANGUAGES order.
TASKS = {
    "bag-count": ("b", None, (
        "짐 수량", "Bag count", "行李件數",
        "荷物の個数", "行李件数", "Jumlah bagasi",
    )),
    "jeonju": ("j", "jeonju-hanok-stay-location", (
        "전주 한옥 주차", "Jeonju parking", "全州韓屋停車",
        "全州の韓屋と駐車場", "全州韩屋停车", "Parkir hanok Jeonju",
    )),
    "gangneung": ("g", "gangneung-without-car", (
        "강릉 버스", "Gangneung buses", "江陵公車",
        "江陵のバス", "江陵公交", "Bus Gangneung",
    )),
    "seomun": ("d", "daegu-seomun-market-night", (
        "서문시장", "Seomun Market", "西門市場",
        "西門市場", "西门市场", "Pasar Seomun",
    )),
    "museum": ("s", "seoul-museum-reservations", (
        "어린이박물관", "Children’s Museum", "兒童博物館",
        "子ども博物館", "儿童博物馆", "Museum Anak",
    )),
    "busan": ("p", "busan-fish-market-closed-days", (
        "부산 수산시장", "Busan fish markets", "釜山魚市",
        "釜山の魚市場", "釜山鱼市", "Pasar ikan Busan",
    )),
    "housekeeping": ("h", "hotel-long-stay-cleaning", (
        "토요코인 청소", "Toyoko Inn cleaning", "東橫INN清掃",
        "東横インの清掃", "东横INN清扫", "Pembersihan kamar Toyoko Inn",
    )),
    "cancellation": ("c", "toyoko-cancel-time-window", (
        "토요코인 취소", "Toyoko Inn cancellation", "取消東橫INN訂房",
        "東横インの予約キャンセル", "取消东横INN预订", "Pembatalan Toyoko Inn",
    )),
    "hotel-bags": ("t", "hotel-luggage-before-checkin", (
        "일본 호텔 짐 보관", "Luggage storage in Japan", "日本飯店寄放行李",
        "日本のホテルに荷物を預ける", "日本酒店行李寄存", "Titip bagasi di hotel Jepang",
    )),
    "kinshicho": ("k", "lotte-kinshicho-checkout-luggage-cost", (
        "긴시초 짐 보관료", "Kinshicho luggage fees", "錦糸町行李寄放費",
        "錦糸町の荷物預かり料金", "锦糸町行李寄存费", "Biaya titip bagasi di Kinshicho",
    )),
    "toyoko-bags": ("a", "toyoko-luggage-before-checkin", (
        "토요코인 짐 보관", "Toyoko Inn luggage", "東橫INN行李寄放",
        "東横インの荷物預かり", "东横INN行李寄存", "Titip bagasi di Toyoko Inn",
    )),
    "leave": ("l", "annual-leave-calendar-2027-rest-blocks", (
        "2027년 연차", "Korea leave planner 2027", "韓國2027年特休",
        "韓国の2027年の有給休暇", "韩国2027年年假", "Cuti di Korea 2027",
    )),
    "qnet": ("q", "ai-qnet-2027-schedule-revision-test", (
        "큐넷 일정", "Q-Net dates", "Q-Net考試日期",
        "Q-Net試験日", "Q-Net考试日期", "Jadwal Q-Net",
    )),
    "pdf": ("f", "pdf-compress-retain-search-links-real-test-2026", (
        "PDF 검사", "PDF checks", "PDF檢查",
        "PDFの確認", "PDF检查", "Periksa PDF",
    )),
    "photo": ("i", "photo-exif-strip-orientation-real-test-2026", (
        "증명사진", "ID photo", "證件照",
        "証明写真", "证件照", "Pasfoto",
    )),
    "screenshot": ("m", "ai-screenshot-redaction-real-test-2026", (
        "화면 가리기", "Screenshot checks", "截圖遮蔽檢查",
        "スクリーンショットの確認", "截图遮盖检查", "Periksa tangkapan layar",
    )),
    "csv": ("o", "ai-csv-settlement-real-test-2026", (
        "CSV 정산", "CSV reconciliation", "CSV對帳",
        "CSVの照合", "CSV对账", "Rekonsiliasi CSV",
    )),
    "ledger": ("r", "ledger-payout-matching-grain-real-test-2026", (
        "장부 대조", "Payout matching", "核對撥款",
        "入金と台帳の照合", "核对付款", "Pencocokan pencairan dana",
    )),
    "iphone": ("e", "iphone-charge-80-limit", (
        "아이폰 충전", "iPhone charging", "iPhone充電",
        "iPhoneの充電", "iPhone充电", "Pengisian daya iPhone",
    )),
    "seoul": ("n", "changdeok-garden-reservation-plan", (
        "서울 이틀 일정", "Two days in Seoul", "首爾兩日行程",
        "ソウル2日間の予定", "首尔两日行程", "Dua hari di Seoul",
    )),
    "tea": ("u", "tea-bag-leaf-tea", (
        "잎차와 티백", "Loose tea or tea bags", "茶葉與茶包",
        "茶葉とティーバッグ", "茶叶与茶包", "Teh seduh atau teh celup",
    )),
    "nutrition": ("y", "nutrition-label-serving-versus-package", (
        "영양표", "Nutrition labels", "營養標示",
        "栄養表示", "营养标签", "Label gizi",
    )),
    "baby": ("x", "seoul-shilla-baby-cot-request", (
        "신라호텔 유아용품", "Shilla baby items", "新羅飯店嬰兒用品",
        "新羅ホテルのベビー用品", "新罗酒店婴儿用品", "Perlengkapan bayi di Shilla",
    )),
    "sledding": ("w", "ttukseom-sledding-hangang-bus-stamp-2026", (
        "한강 눈썰매", "Hangang sledding", "漢江雪橇",
        "漢江の雪そり", "汉江雪橇", "Seluncur salju di Hangang",
    )),
    "palaces": ("z", "palace-tickets-family", (
        "고궁 입장료", "Seoul palace tickets", "首爾宮殿門票",
        "ソウルの古宮の入場料", "首尔宫殿门票", "Tiket istana Seoul",
    )),
    "jeju": ("v", "jeju-east-coast-stay", (
        "제주 버스와 숙소", "Jeju buses and rooms", "濟州公車與住宿",
        "済州のバスと宿", "济州公交与住宿", "Bus dan penginapan di Jeju",
    )),
    "japan-data": ("1", "japan-mobile-data-options", (
        "일본 데이터", "Mobile data in Japan", "日本上網用量",
        "日本でのデータ通信量", "日本上网流量", "Data seluler di Jepang",
    )),
    "wellness": ("2", "wellness-jeju", (
        "웰니스 관광지", "Korea wellness trips", "韓國療癒旅遊",
        "韓国のウェルネス旅行", "韩国康养旅行", "Wisata kebugaran di Korea",
    )),
    "meeting": ("3", "seoul-la-recurring-meeting-dst-2027", (
        "주간 회의 시차", "Weekly meeting times", "每週會議時差",
        "定例会議の時差", "每周会议时差", "Waktu rapat mingguan",
    )),
    "data-center": ("4", "data-center-pages", (
        "데이터센터 가이드북 쪽 찾기", "Data center guide", "資料中心指南頁碼",
        "データセンター資料のページ", "数据中心指南页码", "Halaman panduan pusat data",
    )),
    "hangul": ("5", None, (
        "한영 오타 복구", "Korean keyboard mix-up", "韓英鍵盤輸入錯誤",
        "韓英キーボードの入力ミス", "韩英键盘输入错误", "Salah ketik Korea",
    )),
    "screen-diff": ("6", None, (
        "화면 전후 비교", "Compare screenshots", "比較前後畫面",
        "画面の変更点", "比较前后画面", "Bandingkan layar",
    )),
}

# Search hints are never accepted as IDs or included in shared addresses.
HINTS = {
    "meeting": "서울 LA 정기회의 회의 시간 시차 서머타임 반복 미국 캘린더 2027 "
               "time zone DST daylight saving recurring meetings ICS 定例会議 例會 例会",
    "data-center": "국문 영문 쪽수 전력계통영향평가 KOTRA 26-260 26-261 data centre pages "
                   "grid impact assessment 데이터센터 투자 가이드",
    "hangul": "한영 키보드 두벌식 자판 변환 dkssud 한국어 영문 converter typo QWERTY",
    "screen-diff": "화면 사진 캡처 스크린샷 이미지 차이 픽셀 PNG 변경점 QA screenshot diff",
}


def fold(value):
    """Normalize only for local task discovery. Article matching stays exact."""
    return " ".join(unicodedata.normalize("NFKC", value).casefold().replace("’", "'").split())


def task_row(key, language, localized):
    code, topic, names = TASKS[key]
    language_name = names[LANGUAGES.index(language)]
    if code == "b":
        actions = [{"label": language_name, "url": WEB + "luggage.html#" + language}]
        status = "available"
    elif code in DIRECT:
        actions = []
        if language in ("ko", "en"):
            root, page, ko, en = DIRECT[code]
            suffix = ".html" if language == "ko" else "-en.html"
            actions.append({"label": ko if language == "ko" else en, "url": root + page + suffix})
        status = "available" if actions else "unavailable"
    else:
        edition = localized.get((topic, language))
        actions = edition["actions"] if edition else []
        status = "unavailable" if not edition else "available"
        if edition and len(actions) < len(localized[topic, "ko"]["actions"]):
            status = "partial"
        if code == "j" and edition:
            actions = [{"label": language_name, "url": WEB + "jeonju.html#" + language}]
    return {"id": key, "name": language_name, "language": language, "status": status,
            "actions": actions}


def selected_language(language):
    if language is None:
        raise LookupIssue("choose_task_language")
    if language not in LANGUAGES:
        raise LookupIssue("unsupported_language")
    return language


def browse(language, query=None):
    """Return matching public choices, even when the requested edition is incomplete."""
    selected_language(language)
    _, localized = indexes()
    terms = []
    if query is not None:
        line = query.removesuffix("\n").removesuffix("\r")
        if not 1 <= len(line) <= 96 or not line.isprintable() or not fold(line):
            raise LookupIssue("expected_one_keyword_line")
        terms = fold(line).split()
    choices = []
    for key, (_, _, names) in TASKS.items():
        item = task_row(key, language, localized)
        labels = [t["label"] for t in item["actions"]]
        search = fold(" ".join([key, key.replace("-", " "), *names, *labels, HINTS.get(key, "")]))
        if all(term in search for term in terms):
            choices.append(item)
    return {"language": language, "tasks": choices}


def task_list(text, language, card_lang=None):
    """Build a list only for exact task names. A keyword search never selects on its own."""
    selected_language(language)
    if card_lang is not None:
        selected_language(card_lang)
        if language == card_lang:
            raise LookupIssue("same_card_language")
    lines = text.replace("\r\n", "\n").removesuffix("\n").split("\n")
    if not 1 <= len(lines) <= 8 or not lines[0]:
        raise LookupIssue("expected_one_to_eight")
    names = {}
    for key, (_, _, labels) in TASKS.items():
        for label in (key, *labels):
            if names.setdefault(fold(label), key) != key:
                raise LookupIssue("catalog_changed")
    selected = []
    for line in lines:
        key = names.get(fold(line))
        if not key or not line.isprintable() or len(line) > 96:
            raise LookupIssue("unknown_task")
        if key in selected:
            raise LookupIssue("repeated_task")
        selected.append(key)

    _, localized = indexes()
    sequence = "".join(TASKS[key][0] for key in selected)
    version = guide_version(sequence)

    def side(code):
        choices = [task_row(key, code, localized) for key in selected]
        # The web list can show Korean when an edition is missing.
        # Require a supported first side. Report every gap on the other side.
        fallback = [i for i, task in enumerate(choices, 1) if task["status"] == "unavailable"]
        partial = [i for i, task in enumerate(choices, 1) if task["status"] == "partial"]
        return {"language": code, "url": WEB + f"#v{version}.{code}.{sequence}",
                "korean_tools": fallback, "partial_tools": partial, "tasks": choices}

    first = side(language)
    if first["korean_tools"]:
        raise LookupIssue("no_matching_tool")
    result = {"guide_list": first}
    if card_lang is not None:
        result["card"] = {
            "url": WEB + f"card.html#c{version}.{language}.{card_lang}.{sequence}",
            "left": {k: v for k, v in first.items() if k != "tasks"},
            "right": side(card_lang),
        }
    return result


def read_input():
    raw = sys.stdin.buffer.read(4097)
    if len(raw) > 4096:
        raise LookupIssue("input_too_long")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--lang", help="Request an edition: " + ", ".join(LANGUAGES))
    parser.add_argument("--card-lang", help="Add a bilingual QR card link with a second language")
    parser.add_argument("--guide-list", action="store_true", help="Include an ordered list for articles")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--browse", action="store_true", help="List task names and availability")
    mode.add_argument("--search", action="store_true", help="Look up keywords on one UTF-8 line")
    mode.add_argument("--tasks", action="store_true", help="Build a list from 1 to 8 task IDs or names")
    args = parser.parse_args()
    try:
        if args.browse or args.search:
            if args.card_lang is not None or args.guide_list:
                raise LookupIssue("choose_tasks_first")
            result = browse(args.lang, read_input().decode("utf-8") if args.search else None)
        elif args.tasks:
            result = task_list(read_input().decode("utf-8"), args.lang, args.card_lang)
        else:
            raw = read_input()
            if not raw.isascii():
                raise LookupIssue("unlisted_address")
            result = resolve(raw.decode("ascii"), args.lang, args.card_lang, args.guide_list)
    except UnicodeDecodeError:
        print(json.dumps({"error": "invalid_utf8"}))
        return 2
    except (OSError, ValueError, LookupIssue) as exc:
        error = str(exc) if isinstance(exc, LookupIssue) else "catalog_unavailable"
        print(json.dumps({"error": error}))
        return 2
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
