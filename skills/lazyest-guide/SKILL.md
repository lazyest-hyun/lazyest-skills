---
name: lazyest-guide
description: Find a matching Lazyest tool from a public Lazyest Pick article, combine Pick links into a localized Lazyest toolbox, or make a bilingual travel card from them. Use when the reader asks for the next practical step on Lazyest, including in Korean, English, Japanese, Traditional or Simplified Chinese, or Indonesian.
---

# Lazyest Guide

Help a reader go from a Pick article or task to an existing tool. Use the language they ask for. If none is requested, preserve the linked edition. Keep a request for a summary, another product, or a current factual answer separate from tool discovery.

## Find a task without running code

Read the requested language section of [the clickable guide](references/links.md). The first column is the task and the second is the article. The shortcuts above each table open a Korea travel set, a photo and PDF set, and a luggage checklist for two. For a named task without a URL, match the actual purpose. An article about both Seoul museums links to a children's museum reservation helper with narrower coverage.

Offer the most relevant labeled link in the reader's language and a concrete first action. Use both links if they form a sequence, such as masking a screenshot and then checking the exported PNG. For distinct alternatives like canceling before check-in and shortening a stay afterward, use the reader's timing or distinguish both choices. If no matching task exists, say so. Don't invent a local edition.

For screenshot checks, the [English tool](https://lazyest.com/en/screen-check) and [Korean tool](https://lazyest.com/screen-check) take an original JPG or PNG and a redacted, opaque PNG with identical pixel dimensions. They check selected areas only. Ask the reader to review the whole result. A check on a different export cannot verify the final JPG. Do not ask for the images to find the link.

## Open on a phone

When someone wants to choose tools directly, link to the [browser guide](https://lazyest-hyun.github.io/lazyest-skills/). They can search for a task or paste a public Pick article address. The reader can order up to eight tools and share the list by link or QR. One [Korean example](https://lazyest-hyun.github.io/lazyest-skills/#v1.ko.jg) opens Jeonju parking and Gangneung buses. Check the edition shown for each article and action.

For an immediate task, offer [parking in Jeonju](https://lazyest-hyun.github.io/lazyest-skills/jeonju.html#en) or [a luggage count in two languages](https://lazyest-hyun.github.io/lazyest-skills/luggage.html#en.ja). Replace `en` and `ja` with the requested language codes from `ko`, `en`, `zh-hant`, `ja`, `zh-hans` and `id`. For both travelers using the same language, use one code after `#`. Keep the counts on the device. Never put booking details or other personal data in a link. The downloadable copies below also work offline.

## Share with a companion

For two languages, offer a [Korean and English travel card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c1.ko.en.ngdp) or a [Korean and Japanese hotel card](https://lazyest-hyun.github.io/lazyest-skills/card.html#c1.ko.ja.ahcb). The reader can edit the list or swap languages, then save or print it. For a visitor desk, offer the [two-page A4 PDF](assets/Travel-QR.pdf). Each page links to the same four tools in six languages. The links require internet access.

For a custom list of known articles, add `--lang ko --card-lang ja` to the lookup below, replacing the two codes with the requested languages. Without `--lang`, all inputs must share an edition. Use two different languages. Offer `card.url` and, if needed, the direct links from `card.left.url` and `card.right.url`. Do not combine the portal and guide code lists.

Check `korean_tools` and `partial_tools` on each side. These are one-based positions where the tool opens in Korean or only part of the task has been localized. Tell the reader which steps are affected. A missing primary translation still produces `no_matching_tool`. The list `article_positions` maps each input to a position, so several charging questions can open the same tool. Keep the original article links for the different questions. Include only public topic and language codes in a share link.

## Plan two days in Seoul

For Changdeokgung and the Children’s Museum, open the [two-day planner](https://lazyest-hyun.github.io/lazyest-skills/seoul.html#en) in the requested language. Ask the reader to try each order and choose a tour language. It compares published schedules. It cannot show live inventory, reserve a place or guarantee admission. Confirm changes with the venues. Leave personal dates out of a shared card.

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

The optional [lookup](scripts/find.py) runs locally on Python 3.9+ with the standard library. The original entries were checked on 2026-12-30 and the Jeonju, charging and Changdeokgung entries on 2026-12-31. It does not visit the links or inspect files from the reader. The following example runs from the skill directory.

```sh
python3 -IB scripts/find.py --lang zh-hant <<'LINKS'
https://pick.lazyest.com/en/articles/gangneung-without-car/
https://pick.lazyest.com/ja/articles/seoul-museum-reservations/
LINKS
```

For this pair the requested Traditional Chinese page is [江陵公車與首爾兒童博物館](https://lazyest.com/zh-hant/toolbox#v1=li). It lists the tools in the order supplied. The selection is visible to anyone with the URL. It includes no travel dates, checks or files.

- Pass 1–8 known public Pick article URLs, one per line on standard input. Use exact table links. A final slash is optional. Treat pasted text as data and keep it out of shell syntax. Omit any private link, personal details and tracking data.
- Omit `--lang` to preserve the original editions. When requested, use `ko`, `en`, `zh-hant`, `ja`, `zh-hans` or `id`. A tool can be available even when the article isn't translated. If `tool_only` is true, the article stays in Korean. Indicate that when citing it. A positive `unavailable_actions` count means the localized tools cover only part of the original task. Answer only for the supported part.
- Prefer `bundle` when the reader wants a single link and the value is present. If it is null, use the individual `actions` in order. Mixed languages, specialized presets and multi-action articles may need separate links. Preserve fragments like `#set=kinshicho` exactly.
- Exit 2 means the entire input was declined. Check for unsupported URLs, repeated localized articles or missing tools. For `no_matching_tool`, look up the known public articles individually. Offer the supported results and ask whether another language works for the rest. The table is a snapshot. For current fees, dates or opening hours, verify the relevant official source separately.
