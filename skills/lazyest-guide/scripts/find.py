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
DIGEST = "bf5cc8bdddae469eb26ab78f069ceab63b52a4ca8f4698cf1b853e2fa26b7338"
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
# The public site uses case-sensitive codes for each fixed starting point.
# Never append input or a free-form place name to a shared link.
QA = "https://lazyest-hyun.github.io/lazyest-qa/"
START_POINTS = {
    "7": (WEB, "benefits", "", ("ko",)),
    "8": (WEB, "pack-cost", "", LANGUAGES),
    "9": (WEB, "place-card", "", LANGUAGES),
    "0": (WEB, "type-korean", "", LANGUAGES),
    "A": (WEB, "monitor", "#two", LANGUAGES),
    "B": (WEB, "monitor", "#hub", LANGUAGES),
    "C": (WEB, "clipboard", "#clear", LANGUAGES),
    "D": (QA, "file-groups", "", ("ko", "en")),
    "E": (WEB, "monitor", "#two.hh", LANGUAGES),
    "F": (WEB, "monitor", "#two.hc", LANGUAGES),
    "G": (WEB, "monitor", "#hub.60.any", LANGUAGES),
    "H": (WEB, "clipboard", "#one", LANGUAGES),
    "I": (WEB, "clipboard", "#keep", LANGUAGES),
    "J": (WEB, "clipboard", "#sync", LANGUAGES),
    "K": (WEB, "place-card", "#national", LANGUAGES),
    "L": (WEB, "place-card", "#children", LANGUAGES),
    "M": (WEB, "place-card", "#modern", LANGUAGES),
    "N": (WEB, "place-card", "#chang", LANGUAGES),
    "O": (WEB, "place-card", "#garden", LANGUAGES),
    "P": (WEB, "place-card", "#royal", LANGUAGES),
    "Q": (WEB, "place-card", "#jagalchi", LANGUAGES),
    "R": (WEB, "place-card", "#shindonga", LANGUAGES),
    "S": (WEB, "place-card", "#gukje", LANGUAGES),
    "T": (WEB, "place-card", "#bupyeong", LANGUAGES),
    "U": (WEB, "place-card", "#sokcho", LANGUAGES),
    "V": (WEB, "place-card", "#gangneung", LANGUAGES),
    "W": (WEB, "place-card", "#anmok", LANGUAGES),
    "X": (WEB, "place-card", "#seomun", LANGUAGES),
    "Y": (WEB, "place-card", "#dongmun", LANGUAGES),
    "Z": (WEB, "place-card", "#seongsan", LANGUAGES),
}
ARTICLE_STARTS = {
    "gov24-benefit-auto-application-pilot-2026": "7",
    "milk-carton-portion-cost": "8",
    "usb-c-hub-two-monitors": "A",
    "usb-c-hub-display": "B",
    "windows-clipboard-pinned-clear": "C",
    "file-content-duplicate-sha256-real-test-2026": "D",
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
    **ARTICLE_STARTS,
}


class LookupIssue(Exception):
    """A short stable code, without the input."""


def travel_language(tasks, pages):
    for lang in LANGUAGES:
        ending = ".html" if lang == "ko" else f"-{lang}.html"
        if [dest for _, dest in tasks] == [WEB + page + ending for page in pages]:
            return lang
    raise LookupIssue("catalog_changed")


def start_url(code, language):
    root, page, fragment, available = START_POINTS[code]
    if language not in available:
        return None
    suffix = "" if language == "ko" else "-" + language
    return root + page + suffix + ".html" + fragment


def guide_version(codes):
    if any(code in START_POINTS for code in codes):
        return 5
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
        elif key in ARTICLE_STARTS:
            code = ARTICLE_STARTS[key]
            supported = START_POINTS[code][3]
            editions = [lang for lang in supported if start_url(code, lang) == target_url]
            if len(tasks) != 1 or len(editions) != 1:
                raise LookupIssue("catalog_changed")
            target = editions[0]
            if language != (target if code == "C" else "ko"):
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
    updates = (JEONJU, GARDEN, *CHARGING, *SHOP_AND_FAMILY, *TRAVEL_PAGES, *WORK_PAGES, *ARTICLE_STARTS)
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
    "benefits": ("7", "gov24-benefit-auto-application-pilot-2026", (
        "정부24 혜택",
        "Gov24 services",
        "政府24服務",
        "政府24の給付",
        "政府24服务",
        "Layanan Gov24",
    )),
    "milk": ("8", "milk-carton-portion-cost", (
        "우유 한 잔 값과 묶음 결제액 비교",
        "Compare milk prices per glass and at checkout",
        "比較每杯牛奶的價格與結帳金額",
        "牛乳1杯の値段と支払額を比較",
        "比较每杯牛奶的价格和实付金额",
        "Bandingkan biaya per gelas susu dan total belanja",
    )),
    "directions": ("9", None, (
        "한글 지명 찾기와 길 묻기 카드",
        "Korean place names and directions cards",
        "韓文地名查詢與問路卡",
        "ハングル地名検索と道案内カード",
        "韩文地名查询与问路卡",
        "Nama tempat Korea dan kartu tanya arah",
    )),
    "type-korean": ("0", None, (
        "한글 키보드와 타자 연습",
        "Type and practice Korean",
        "韓文輸入與練習",
        "ハングルの入力と練習",
        "韩文输入与练习",
        "Ketik dan latih Hangeul",
    )),
    "displays": ("A", "usb-c-hub-two-monitors", (
        "Mac mini M4 모니터 두 대 연결하기",
        "Connect two displays to a Mac mini M4",
        "用 Mac mini M4 連接兩部螢幕",
        "Mac mini M4 にモニターを2台つなぐ",
        "用 Mac mini M4 连接两台显示器",
        "Hubungkan dua monitor ke Mac mini M4",
    )),
    "usb-hub": ("B", "usb-c-hub-display", (
        "USB-C 허브와 케이블 구입비 비교",
        "Compare USB-C hub and cable costs",
        "比較 USB-C 集線器和線材價格",
        "USB-C ハブとケーブルの合計額を比べる",
        "比较 USB-C 扩展坞和线材费用",
        "Bandingkan harga hub USB-C dan kabel",
    )),
    "clipboard": ("C", "windows-clipboard-pinned-clear", (
        "클립보드 고정과 삭제 연습",
        "Practise pinning and deleting in Windows",
        "練習釘選和刪除剪貼簿項目",
        "クリップボードのピン留めと削除を練習",
        "练习固定和删除剪贴板项目",
        "Latihan menyematkan dan menghapus item",
    )),
    "file-groups": ("D", "file-content-duplicate-sha256-real-test-2026", (
        "중복 파일 찾기",
        "File duplicates",
        "重複檔案",
        "重複ファイル",
        "重复文件",
        "Berkas ganda",
    )),
    "two-hdmi": ("E", None, (
        "Mac mini M4 · HDMI 두 대",
        "Mac mini M4 · HDMI × 2",
        "Mac mini M4 · HDMI 兩台",
        "Mac mini M4 · HDMI 2台",
        "Mac mini M4 · HDMI 两台",
        "Mac mini M4 · HDMI × 2",
    )),
    "hdmi-usbc": ("F", None, (
        "Mac mini M4 · HDMI와 USB-C",
        "Mac mini M4 · HDMI & USB-C",
        "Mac mini M4 · HDMI 和 USB-C",
        "Mac mini M4 · HDMI と USB-C",
        "Mac mini M4 · HDMI 和 USB-C",
        "Mac mini M4 · HDMI & USB-C",
    )),
    "hub-4k60": ("G", None, (
        "USB-C · 4K 60Hz 허브",
        "USB-C · 4K 60 Hz hub",
        "USB-C · 4K 60 Hz 集線器",
        "USB-C · 4K 60 Hz ハブ",
        "USB-C · 4K 60 Hz 扩展坞",
        "USB-C · Hub 4K 60 Hz",
    )),
    "delete-one": ("H", None, (
        "클립보드 연습 문제 · 한 항목만 삭제",
        "Clipboard exercise · Delete one item",
        "剪貼簿練習 · 刪除一項",
        "クリップボードの練習 · 1件だけ削除",
        "剪贴板练习 · 删除一项",
        "Latihan papan klip · Hapus satu item",
    )),
    "keep-pin": ("I", None, (
        "클립보드 연습 문제 · 고정 항목 유지",
        "Clipboard exercise · Keep a pin",
        "剪貼簿練習 · 保留釘選項目",
        "クリップボードの練習 · ピン留めして残す",
        "剪贴板练习 · 保留固定项目",
        "Latihan papan klip · Simpan sematan",
    )),
    "sync-choice": ("J", None, (
        "클립보드 연습 문제 · 동기화 방식",
        "Clipboard exercise · Sync options",
        "剪貼簿練習 · 同步選項",
        "クリップボードの練習 · 同期の選択",
        "剪贴板练习 · 同步选项",
        "Latihan papan klip · Opsi sinkronisasi",
    )),
    "ask-national": ("K", None, (
        "길 묻기 · 국립중앙박물관",
        "Ask directions · National Museum of Korea",
        "問路 · 國立中央博物館",
        "道を聞く · 国立中央博物館",
        "问路 · 国立中央博物馆",
        "Tanya arah · Museum Nasional Korea",
    )),
    "ask-children": ("L", None, (
        "길 묻기 · 국립중앙박물관 어린이박물관",
        "Ask directions · Children’s Museum at the National Museum of Korea",
        "問路 · 國立中央博物館 兒童博物館",
        "道を聞く · 国立中央博物館 子ども博物館",
        "问路 · 国立中央博物馆 儿童博物馆",
        "Tanya arah · Museum Anak di Museum Nasional Korea",
    )),
    "ask-modern": ("M", None, (
        "길 묻기 · 국립현대미술관 서울",
        "Ask directions · MMCA Seoul",
        "問路 · 國立現代美術館 首爾館",
        "道を聞く · 国立現代美術館 ソウル",
        "问路 · 国立现代美术馆 首尔馆",
        "Tanya arah · MMCA Seoul",
    )),
    "ask-chang": ("N", None, (
        "길 묻기 · 창덕궁",
        "Ask directions · Changdeokgung Palace",
        "問路 · 昌德宮",
        "道を聞く · 昌徳宮",
        "问路 · 昌德宫",
        "Tanya arah · Istana Changdeokgung",
    )),
    "ask-garden": ("O", None, (
        "길 묻기 · 창덕궁 후원",
        "Ask directions · Changdeokgung Secret Garden",
        "問路 · 昌德宮 後苑",
        "道を聞く · 昌徳宮 後苑",
        "问路 · 昌德宫 后苑",
        "Tanya arah · Taman Rahasia Changdeokgung",
    )),
    "ask-royal": ("P", None, (
        "길 묻기 · 경복궁",
        "Ask directions · Gyeongbokgung Palace",
        "問路 · 景福宮",
        "道を聞く · 景福宮",
        "问路 · 景福宫",
        "Tanya arah · Istana Gyeongbokgung",
    )),
    "ask-jagalchi": ("Q", None, (
        "길 묻기 · 자갈치시장",
        "Ask directions · Jagalchi Market",
        "問路 · 札嘎其市場",
        "道を聞く · チャガルチ市場",
        "问路 · 札嘎其市场",
        "Tanya arah · Pasar Jagalchi",
    )),
    "ask-shindonga": ("R", None, (
        "길 묻기 · 신동아시장",
        "Ask directions · Shindonga Market",
        "問路 · 新東亞市場",
        "道を聞く · 新東亜市場",
        "问路 · 新东亚市场",
        "Tanya arah · Pasar Shindonga",
    )),
    "ask-gukje": ("S", None, (
        "길 묻기 · 국제시장",
        "Ask directions · Gukje Market",
        "問路 · 國際市場",
        "道を聞く · 国際市場",
        "问路 · 国际市场",
        "Tanya arah · Pasar Gukje",
    )),
    "ask-bupyeong": ("T", None, (
        "길 묻기 · 부평깡통시장",
        "Ask directions · Bupyeong Kkangtong Market",
        "問路 · 富平罐頭市場",
        "道を聞く · 富平カントン市場",
        "问路 · 富平罐头市场",
        "Tanya arah · Pasar Bupyeong Kkangtong",
    )),
    "ask-sokcho": ("U", None, (
        "길 묻기 · 속초관광수산시장",
        "Ask directions · Sokcho Tourist & Fishery Market",
        "問路 · 束草觀光水產市場",
        "道を聞く · 束草観光水産市場",
        "问路 · 束草观光水产市场",
        "Tanya arah · Pasar Wisata dan Ikan Sokcho",
    )),
    "ask-gangneung": ("V", None, (
        "길 묻기 · 강릉 중앙시장",
        "Ask directions · Gangneung Jungang Market",
        "問路 · 江陵中央市場",
        "道を聞く · 江陵中央市場",
        "问路 · 江陵中央市场",
        "Tanya arah · Pasar Jungang Gangneung",
    )),
    "ask-anmok": ("W", None, (
        "길 묻기 · 안목해변",
        "Ask directions · Anmok Beach",
        "問路 · 安木海灘",
        "道を聞く · 安木海岸",
        "问路 · 安木海滩",
        "Tanya arah · Pantai Anmok",
    )),
    "ask-seomun": ("X", None, (
        "길 묻기 · 서문시장",
        "Ask directions · Seomun Market",
        "問路 · 西門市場",
        "道を聞く · 西門市場",
        "问路 · 西门市场",
        "Tanya arah · Pasar Seomun",
    )),
    "ask-dongmun": ("Y", None, (
        "길 묻기 · 동문재래시장",
        "Ask directions · Dongmun Traditional Market",
        "問路 · 東門傳統市場",
        "道を聞く · 東門在来市場",
        "问路 · 东门传统市场",
        "Tanya arah · Pasar Tradisional Dongmun",
    )),
    "ask-seongsan": ("Z", None, (
        "길 묻기 · 성산일출봉",
        "Ask directions · Seongsan Ilchulbong",
        "問路 · 城山日出峰",
        "道を聞く · 城山日出峰",
        "问路 · 城山日出峰",
        "Tanya arah · Seongsan Ilchulbong",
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
    "benefits": "정부24 자동신청 지원 대상 지역 혜택알리미 공공서비스 Gov24 government benefits",
    "milk": "멸균 우유 두유 1L 200mL 한 컵 가격 묶음 배송비 milk price per glass",
    "directions": "한글 지명 길찾기 간판 한국 여행지 Korean place names ask directions",
    "type-korean": "한글 입력 자판 타자 두벌식 키보드 연습 Korean typing Hangul keyboard Dubeolsik",
    "displays": "맥미니 맥 미니 M4 모니터 2대 듀얼 연결 Mac mini dual display Thunderbolt",
    "usb-hub": "USB-C 허브 가격 비교 벨킨 Belkin AVC009 INC009 4K hub costs USB C",
    "clipboard": "클립보드 모두 지우기 고정 항목 기록 삭제 Windows 11 Win+V clear history",
    "file-groups": "중복 파일 찾기 같은 내용 사진 이름 크기 비교 identical duplicate files",
    "two-hdmi": "HDMI 모니터 2대 두대 맥 미니 Mac mini displays",
    "hdmi-usbc": "HDMI USB-C 모니터 2대 맥 미니 Mac mini monitors",
    "hub-4k60": "4K 60Hz 허브 모니터 케이블 hub display",
    "delete-one": "클립보드 하나만 지우기 삭제 clipboard delete single note",
    "keep-pin": "클립보드 재시작 고정 해제 남기는 방법 clipboard keep pinned restart",
    "sync-choice": "클립보드 자동 수동 동기화 clipboard sync automatic manual",
    "ask-national": "seoul NMK 한국 국립중앙박물관 韩国国立中央博物馆 韓國國立中央博物館 National Museum",
    "ask-children": "seoul NMK Children Children's Museum Children Museum 어린이박물관 こども博物館 子供博物館 儿童馆 兒童館",
    "ask-modern": "seoul National Museum of Modern and Contemporary Art MMCA 서울 현대미술관 서울관 서울관 MMCA ソウル館 서울현대미술관",
    "ask-chang": "seoul Changdeok Palace チャンドックン 昌德宮 Changdeokgung",
    "ask-garden": "seoul Huwon Secret Garden Changdeokgung Palace 비원 秘苑 秘密花園 秘密花园 后园 後園 チャンドックン 후원",
    "ask-royal": "seoul Kyongbokkung Gyeongbok Palace キョンボックン",
    "ask-jagalchi": "busan Jagalchi Fish Market Chagalchi 札嘎其水產市場 札嘎其水产市场 札嘎其魚市場 扎嘎其 札嘎其 자갈치수산시장 チャガルチ 자갈치",
    "ask-shindonga": "busan Shindonga Fish Market Sindonga Sindong-a Shin Dong A 신동아수산시장 新東亞水產市場 新东亚水产市场 シンドンア",
    "ask-gukje": "busan Kukje Market International Market クッチェ ククチェ",
    "ask-bupyeong": "busan Kkangtong Market Bupyeong Market Bupyeong Tin Can Market 부평시장 깡통시장 富平市場 富平市场 富平罐頭夜市 富平罐头夜市 プピョン",
    "ask-sokcho": "sokcho 중앙시장 속초중앙시장 Sokcho Jungang Market Sokcho Central Market Sokcho Tourist and Fishery Market Sokcho Fish Market 束草中央市場 束草中央市场 ソクチョ Pasar Jungang Sokcho",
    "ask-gangneung": "gangneung 중앙시장 Gangneung Central Market カンヌン 江陵市場",
    "ask-anmok": "gangneung Anmokhaebyeon Beach 안목해수욕장 安木海邊 安木海边 安木海水浴場 安木ビーチ アンモク",
    "ask-seomun": "daegu 西門夜市 西门夜市 Seomun Night Market 서문야시장 서문시장야시장 ソムン市場",
    "ask-dongmun": "jeju 동문시장 동문야시장 Dongmun Market Dongmun Night Market 東門市場 东门市场 東門夜市 东门夜市 東門傳統市場 トンムン",
    "ask-seongsan": "seogwipo Seongsan Sunrise Peak Sunrise Peak Jeju Seongsan ソンサンイルチュルボン 城山日出峯",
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
    elif code in START_POINTS:
        target = start_url(code, language)
        actions = [{"label": language_name, "url": target}] if target else []
        status = "available" if actions else "unavailable"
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
