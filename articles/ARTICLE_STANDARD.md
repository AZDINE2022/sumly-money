# Sumly Money: article standard (binding for every new guide)

The owner asked for this on 30 Dec 2026 so that he does not have to ask for the same things again. Apply all of it without being asked. It adds to HUMAN-PASS.md, PROCEDURE_ARTICLES.md and, where they differ, replaces the older numbers there.
`tools/check_article.py` enforces the measurable rules for every guide dated 2027-01-01 or later.

## 1. Plan before writing
- One target search phrase (the first item of the keywords) and the question the reader has.
- The official pages that answer it, fetched in this run. Note the exact page URL for each fact.
- The worked example, calculated in Python.
- Which photo, which charts, which tables, which internal links.

## 2. Writing
- HUMAN-PASS.md: draft, audit sentence by sentence, rewrite, audit again.
- Start with the answer. Plain full sentences. No summary ending.
- 1,100 to 1,600 words. No filler to reach a length: add an example, a country case or a step the reader can act on.

## 3. Structure, in this order
1. Key takeaway box with the answer and the main number.
2. Calculator box (`<figure class="fg2"></figure>`).
3. Header photo.
4. Short opening that answers the question and says what the page covers.
5. Sections with sentence-case headings, at least one phrased the way people search.
6. At least one worked example, one table and one in-article chart.
7. Steps or questions the reader can act on.
8. US, UK and Canada where the rule differs by country.
9. What this leaves out. How I checked the numbers. Disclaimer.
10. Common questions: 4 or more.

## 4. Visuals
- Header photo from public/photos/ (the owner's own images), with alt text that describes the picture:
  `<figure class="ph"><img src="/photos/NAME.webp" width="1080" height="480" alt="..." style="width:100%;height:auto;border-radius:16px"></figure>`
  Topics: borrow, rent-or-buy, mortgage (home), pay (salary and tax), retirement, savings (goals), cards (debt and cards), phone (general). Do not use pictures from the web.
- Infographic (`ig`): 2 or more sections, at least one a chart (line, bars, stack, vs, scale or flow).
- At least one more chart inside the text: `bar_figure()` in tools/helpers.py.
- The in-article chart shows something the infographic does not. Do not draw the same figures twice.
- Infographic title: 30 characters or fewer, so it is not cut off.
- Photo figure: `<figure class="ph" style="margin:16px 0">`.
- Charts show only numbers that are also in the text or a table. A caption states the assumption.

## 5. Links
- 8 or more internal links, at least 2 of them to calculators, placed where the reader needs them. Ids from tools/list_ids.py.
- 1 or more older guides link to the new one through content/_see.json.

## 6. Sources
- At least 2 source codes that open the exact official page used, not a home page. Add codes to SRC in app.js.
- Every number is on another page of the site or listed in verified_numbers.
- A figure that depends on a year states the year.

## 7. Search
- Title 45 to 60 characters. Description 120 to 155 characters. The target phrase's main words appear in the title or description and in the opening.
- Pick one main and one secondary keyword. The main one appears in the title, the description, the opening and at least one section heading; the secondary one appears in the text. Write them as normal sentences and never show a keyword list.
- Short id that contains the search words. FAQ questions worded as people ask them.

## 8. Checks before showing the owner
- check_article.py prints OK. publish.py prints "OK: build verified".
- Open /tmp/full_<id>.png and look at every part of the page: photo, both charts, tables, links, sources.
- Send the owner the full page picture, not the text alone. Nothing goes live without his approval.

## Photos
Add every new article id to `articles/photo_map.json` (photo names are the keys of `articles/photo_alt.json`). `apply_images.py` (part of publish.py) then sets the header photo, its alt and title text, the "Image sources" list, the Article image and the image sitemap.
