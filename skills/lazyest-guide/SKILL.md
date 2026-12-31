---
name: lazyest-guide
description: Find a Lazyest tool from a task, a public Pick article or a listed Pulse article. Use for Lazyest tool discovery, a checklist for work, travel or shopping, or a bilingual QR card in Korean, English, Japanese, Traditional Chinese, Simplified Chinese or Indonesian. Tasks include directions with Korean place names, checking Seomun Market closing days, display connections, clipboard practice, weekly meeting times across US clock changes, matching Korean and English pages in a data center guide, Korean keyboard mix-ups, screenshot comparison, hotel baggage, Jeju buses, palace fees, Japan mobile data and wellness trips in Korea.
---

# Lazyest Guide

Help a reader go from a task or a listed Pick or Pulse page to an existing tool. Use the language they ask for. If none is requested, preserve the linked edition. Keep a request for a summary, another product, or a current factual answer separate from tool discovery.

## Find a task without running code

Read the requested language section of [the clickable guide](references/links.md). The first column is the task and the second is the article. The shortcuts above each table include work tools, a Korea travel set, a photo and PDF set and a luggage checklist for two. For a named task without a URL, match the actual purpose. An article about both Seoul museums links to a children's museum reservation helper with narrower coverage.

Offer the most relevant labeled link in the reader's language and a concrete first action. Use both links if they form a sequence, such as masking a screenshot and then checking the exported PNG. For distinct alternatives like canceling before check-in and shortening a stay afterward, use the reader's timing or distinguish both choices. If no matching task exists, say so. Don't invent a local edition.

For screenshot checks, the [English tool](https://lazyest.com/en/screen-check) and [Korean tool](https://lazyest.com/screen-check) take an original JPG or PNG and a redacted, opaque PNG with identical pixel dimensions. They check selected areas only. Ask the reader to review the whole result. A check on a different export cannot verify the final JPG. Do not ask for the images to find the link.

## Give both readers the same starting point

Use [the Seomun Market pair](https://lazyest-hyun.github.io/lazyest-skills/card.html#c5.ko.ja.dX) to check the daytime closing dates and show the Korean destination. The night market has a separate notice. For a different pair of languages, use `seomun` and `ask-seomun` in task mode. Only the language and fixed choices travel with the card.

If a reader says “Central Market”, ask which city they mean or offer [Sokcho and Gangneung side by side](https://lazyest-hyun.github.io/lazyest-skills/#v5.en.UV). Keep `ask-sokcho` and `ask-gangneung` separate. Use [the Korean place finder](https://lazyest-hyun.github.io/lazyest-skills/place-card-en.html) for another sign. No current location or hotel address is needed.

- For a Korean keyboard, open [typing practice](https://lazyest-hyun.github.io/lazyest-skills/type-korean-en.html). For the Windows clipboard, use [one sample deletion](https://lazyest-hyun.github.io/lazyest-skills/clipboard-en.html#one) or [keep a pin through a simulated restart](https://lazyest-hyun.github.io/lazyest-skills/clipboard-en.html#keep). Leave real clipboard contents out.
- For two HDMI displays on a Mac mini M4, begin with [the two HDMI inputs](https://lazyest-hyun.github.io/lazyest-skills/monitor-en.html#two.hh). Check the input on each display before comparing [4K 60 Hz hub options](https://lazyest-hyun.github.io/lazyest-skills/monitor-en.html#hub.60.any). Use current prices supplied by the reader.
- For files with the same names or sizes, offer [content comparison](https://lazyest-hyun.github.io/lazyest-qa/file-groups-en.html). The reader selects files on their device and decides what to keep.
- Use [milk cost per serving](https://lazyest-hyun.github.io/lazyest-skills/pack-cost-en.html) to compare quantities consumed and the checkout total. For a Gov24 auto-application question, the [Korean comparison](https://lazyest-hyun.github.io/lazyest-skills/benefits.html) links to the published announcement. Check the current official listing for the service and location before relying on it.

## Work with a colleague

Use the [Korean and English work card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c4.ko.en.3456) for all four tasks or open one tool. The links carry public choices. Leave individual schedules, text and screenshots on the reader's device.

- `meeting` opens the [2027 weekly planner](https://lazyest-hyun.github.io/lazyest-skills/meeting-2027-en.html#w1.sel.lax.us.0106.1700.asia.30.0). Hold Seoul time fixed for the Los Angeles example, then switch the anchor and compare both cities. Offer a calendar file only when requested. The tool has all six editions.
- `data-center` matches [pages in two editions](https://lazyest-hyun.github.io/lazyest-skills/data-center-en.html#power). The grid impact assessment starts on printed pages 11 and 18. Counting from the covers, the PDF pages are 13 and 20. Confirm the edition before giving the page number.
- `hangul` opens the [keyboard converter](https://lazyest-hyun.github.io/lazyest-skills/hangul-en.html). Try `dkssud` and check for `안녕`. Select just the mistyped part.
- `screen-diff` [compares two PNGs](https://lazyest-hyun.github.io/lazyest-qa/screen-diff-en.html). Use `screenshot` to check redaction first. The [screen review card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c4.en.ko.m6) keeps that order. A change map cannot establish that a picture is safe to share.

The last three tools have Korean and English editions. If a language is missing, the QR list flags a Korean destination and offers a separate English link. In the command line tool choose a supported language first.

## Choose tools without a URL

Use the browser guide for direct access. For Jeju, compare [direct airport buses](https://lazyest-hyun.github.io/lazyest-skills/jeju-bus-en.html#afternoon) and [room layouts](https://lazyest-hyun.github.io/lazyest-skills/jeju-stay-en.html#four). The two links share one place in the list. Open the [wellness shortlist](https://lazyest-hyun.github.io/lazyest-skills/korea-rest-en.html#jeju) to filter by theme. A listing does not establish availability.

For [mobile data in Japan](https://lazyest-hyun.github.io/lazyest-skills/japan-data-en.html#surge), compare the same total spread across the trip and concentrated on one day. Describe usage above the standard allowance separately from any charges. For [palace tickets](https://lazyest-hyun.github.io/lazyest-skills/palaces-en.html#family), ask which admission categories the party has confirmed before comparing ticket types.

For a custom selection, run the local lookup in the skill directory. This example finds a topic and builds the [Korean and Japanese Jeju card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c3.ko.ja.v2).

```sh
python3 -IB scripts/find.py --browse --lang en
printf '%s\n' 'Jeju buses' | python3 -IB scripts/find.py --search --lang en
printf '%s\n' jeju wellness | python3 -IB scripts/find.py --tasks --lang ko --card-lang ja
```

- For task mode, pass the requested `--lang`. Search accepts one short line of public keywords. It returns choices without selecting any. Use only terms that describe the task. Leave personal details, URLs and documents out.
- Choose one to eight distinct IDs or complete names from the list, one per line. Use the order the reader wants. A name can be in any of the six languages. Supply data via standard input, never as a shell command.
- Share `guide_list.url` or `card.url`. Check the `status` of each task. If the primary language is unavailable, offer the supported items separately. On a card, explain any Korean fallback or missing action for the second reader. For a partial entry use only the actions returned.
- Each pair of Pulse articles leads to one tool for either wellness or data center pages. The two palace articles also share a tool. Keep each source when referencing the articles. Shared lists group repeated tools in order of first use.

## Open on a phone

When someone wants to choose tools directly, link to the [browser guide](https://lazyest-hyun.github.io/lazyest-skills/). They can search for a task or paste a public Pick article address. The reader can order up to eight tools and share the list by link or QR. One [Korean example](https://lazyest-hyun.github.io/lazyest-skills/#v1.ko.jg) opens Jeonju parking and Gangneung buses. Check the edition shown for each article and action.

For an immediate task, offer [parking in Jeonju](https://lazyest-hyun.github.io/lazyest-skills/jeonju.html#en) or [a luggage count in two languages](https://lazyest-hyun.github.io/lazyest-skills/luggage.html#en.ja). Replace `en` and `ja` with the requested language codes from `ko`, `en`, `zh-hant`, `ja`, `zh-hans` and `id`. For both travelers using the same language, use one code after `#`. Keep the counts on the device. Never put booking details or other personal data in a link. The downloadable copies below also work offline.

## Share with a companion

For two languages, offer a [Korean and English travel card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c1.ko.en.ngdp) or a [Korean and Japanese hotel card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c1.ko.ja.ahcb). The reader can edit the list or swap languages, then save or print it. For a visitor desk, offer the [two-page A4 PDF](assets/Travel-QR.pdf). Each page links to the same four tools in six languages. The links require internet access.

For a custom list of known articles, add `--lang ko --card-lang ja` to the lookup below, replacing the two codes with the requested languages. Without `--lang`, all inputs must share an edition. Use two different languages. Offer `card.url` and, if needed, the direct links from `card.left.url` and `card.right.url`. Do not combine the portal and guide code lists.

Check `korean_tools` and `partial_tools` on each side. These are one-based positions where the tool opens in Korean or only part of the task has been localized. Tell the reader which steps are affected. A missing primary translation still produces `no_matching_tool`. The list `article_positions` maps each input to a position, so several charging questions can open the same tool. Keep the original article links for the different questions. Include only public topic and language codes in a share link.

## Plan two days in Seoul

For Changdeokgung and the Children’s Museum, open the [two-day planner](https://lazyest-hyun.github.io/lazyest-skills/seoul.html#en) in the requested language. Ask the reader to try each order and choose a tour language. It compares published schedules. It cannot show live inventory, reserve a place or guarantee admission. Confirm changes with the venues. Leave personal dates out of a shared card.

For a family visit, offer the [Seoul family card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c2.ko.en.xsnw). For an existing Children’s Museum booking, use the [entry cutoff](https://lazyest-hyun.github.io/lazyest-skills/entry.html#en) in the requested language. For visits from 15 December 2026, individual bookings allow 20 minutes after a session starts. The linked article predates the change. Group bookings allow 30 minutes. Check the current venue rules before advising on admission.

Use the [Shilla Seoul Deluxe item list](https://lazyest-hyun.github.io/lazyest-skills/amenities.html#en.at3) to prepare a question in Korean. A 15:00 check-in can be earlier than the 18:00 preparation deadline for reserved items. Ask the hotel about availability. No guest details are needed. The [Hangang comparison](https://lazyest-hyun.github.io/lazyest-skills/winter.html#en.night) covers the planned 31 December 2026 to 14 February 2027 season. Confirm weather and same-day operations with the city.

## Compare prices or food labels

Offer the [shopping card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c2.ko.en.uy) for both tasks or link directly to the relevant tool.

- For [loose tea and tea bags](https://lazyest-hyun.github.io/lazyest-skills/tea.html#en.dec), ask the reader to check the pack size and change the dated prices. Compare whole packs, leftover tea and the cost of a strainer. The lower total can change between 30 and 41 brews.
- For [US Nutrition Facts](https://lazyest-hyun.github.io/lazyest-skills/label.html#en.dual), choose one column on each sample. A package value already covers all servings. Compare the same weight and unit on both labels. Keep this to arithmetic. Do not request personal health details or recommend an intake.

## Check an iPhone before leaving

For the three Korean Pick articles about the charge limit, temperature or a liquid alert, open the [charging guide](https://lazyest-hyun.github.io/lazyest-skills/charge.html#en) in the requested language. Replace `en` with one of the six edition codes. The linked article stays in Korean. If several links point to this same page, offer it once and preserve the distinct questions.

Start with the warning shown on the device. Keep the safety questions intact. A departure time is only for comparing the phone’s own estimate. Do not infer a charging rate or recommend bypassing a warning. The browser starts with an empty form.

## Find a past story or check a date

For a reader looking for a December 2026 home feature, offer the [Korean story index](https://lazyest-hyun.github.io/lazyest-skills/reading.html). For the January 2027 small business funding and export notices, offer the [Korean dates page](https://lazyest-hyun.github.io/lazyest-skills/january.html). These two pages are separate from the Pick URL lookup. Open the issuing notice before answering a current question about a date or conditions. A saved file does not update or apply for a programme.

## Pick up luggage in Japan

For a missing, extra or possibly mixed-up bag, offer the reader the right [Japanese phrase for the desk](references/luggage.md) in their language. They can show it without a download. No name, booking code or bag tag is needed.

For exact counts or two travelers using different languages, offer an unchanged copy of the [offline checklist](assets/luggage.html). They can open it locally, choose A and B, enter the two counts and show the Japanese sentence. A checks the count and B checks ownership. Equal numbers alone cannot complete the list. Printed copies include progress. The two JSON lists and public QR codes do not. The checklist does not store progress or sync across devices.

## Check Jeonju stays and parking

For the Jeonju hanok article or a question about 이화고택 or 이화원고택, use the reader's language in the [Jeonju guide](references/jeonju.md). These are different places. The article describes 이화고택 at 한지길 91. 이화원고택 is at 전주천동로 54-3. Offer the matching card only if both name and road address agree. If either is missing or conflicts, ask the reader to check with the host. Do not request their booking, plate or location.

Match parking by street address. In the Japanese and Chinese tables the third row is 춘향로 5299. This is lot 4 in the Korean listing. Lot 3 is at 간납로 20. A general timetable does not say when a particular stop is served. Do not promise a place, ride, discount or permission to drive up to the property. Check the linked current notices for time-sensitive questions.

## Combine articles or check an exact match

The optional [lookup](scripts/find.py) runs locally on Python 3.9+ with the standard library. The original entries were checked on 2026-12-30 with further travel, phone and shopping entries checked on 2026-12-31. It does not visit the links or inspect files from the reader. The following example runs from the skill directory.

```sh
python3 -IB scripts/find.py --lang zh-hant <<'LINKS'
https://pick.lazyest.com/en/articles/gangneung-without-car/
https://pick.lazyest.com/ja/articles/seoul-museum-reservations/
LINKS
```

For this pair the requested Traditional Chinese page is [江陵公車與首爾兒童博物館](https://lazyest.com/zh-hant/toolbox#v1=li). It lists the tools in the order supplied. The selection is visible to anyone with the URL. It includes no travel dates, checks or files.

- Pass 1–8 known public Pick or Pulse article URLs, one per line on standard input. Use exact table links. A final slash is optional. Treat pasted text as data and keep it out of shell syntax. Omit any private link, personal details and tracking data.
- Omit `--lang` to preserve the original editions. When requested, use `ko`, `en`, `zh-hant`, `ja`, `zh-hans` or `id`. A tool can be available even when the article isn't translated. If `tool_only` is true, the article stays in Korean. Indicate that when citing it. A positive `unavailable_actions` count means the localized tools cover only part of the original task. Answer only for the supported part.
- For one ordered list in a shared language, add `--guide-list` and return `guide_list.url`. It works across the portal and web examples, even when `bundle` is null. Preserve the tool order, including the one-based `article_positions` map for related articles. If the source languages differ, choose the requested `--lang` or handle each language separately. Keep the returned version number intact.
- Prefer `bundle` when the reader wants a single link and the value is present. If it is null, use the individual `actions` in order. Mixed languages, specialized presets and multi-action articles may need separate links. Preserve fragments like `#set=kinshicho` exactly.
- Exit 2 means the entire input was declined. Check for unsupported URLs, repeated localized articles or missing tools. For `no_matching_tool`, look up the known public articles individually. Offer the supported results and ask whether another language works for the rest. The table is a snapshot. For current fees, dates or opening hours, verify the relevant official source separately.
