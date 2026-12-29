# Sumly Money: monthly accuracy audit

Goal: keep every number and formula on the site correct and current. A finance site with an out-of-date limit or a wrong formula loses readers and AdSense trust. You are the careful reviewer: verify, fix only what an official page confirms, report the rest.

Rules: facts come only from official pages you fetch in this run (IRS, CFPB, SSA, GOV.UK, HMRC, MoneyHelper, FCA, CRA, FCAC, provincial and state sites, StudentAid.gov, ONS, Statistics Canada, Federal Reserve). Never from memory. Writing style for any text you change: articles/HUMAN-PASS.md. Never invent a number or source. Never type passwords. Do not touch the social-queue folder.

## 1. Time-sensitive facts
1. Clone the repo AZDINE2022/sumly-money (add_repo, access push). Today = the current time tool.
2. Build the list of year-specific or rate-specific facts: grep the site text (public/**/index.html and public/wp-content/themes/sumly-money/assets/app.js) for the current and previous year, "tax year", "limit", "threshold", "bracket", "rate", "premium", "allowance", "minimum", "maximum", "cap", and the constants inside the calculators (tax bands, CMHC premiums, stamp duty and land transfer tax bands, contribution limits, deduction limits, Social Security figures, student loan thresholds, inflation and interest examples that name a date).
3. For each fact, fetch the official page and compare. Record: page, fact on the site, official value, URL, date. Group by confidence: confirmed correct, changed (official value differs), could not verify.
4. On the branch, a fact that has changed and whose new value you confirmed on an official page: fix it where it appears (calculator constant in app.js, article text in articles/content/<id>.json, static pages through the build) and, if it appears in a worked example, recompute the example in Python and update every number that depends on it, including the "verified_numbers" of the article. Run `python3 articles/tools/check_article.py <id>` for each edited article and `python3 articles/tools/publish.py` until it prints "OK: build verified". Look at the changed pages in /tmp/shot_<id>.png. If the fix touches many pages or a rule is unclear, do not guess: report it instead.
5. Never change a fact that you could not verify. List it in the report.

## 2. Calculator spot-check (rotate 5 calculators each month)
Pick the 5 calculators least recently checked (articles/AUDIT_STATE.json "calculators_checked", date per id; start with the ones that have tax or insurance rules). For each, compute 3 sample inputs in Python from the standard formula (amortization payment, compound interest, loan payoff, take-home tax) and compare with what the page gives for the same inputs, using headless Chrome with Playwright against `python3 -m http.server 8123 --directory public` (see articles/tools/render.js for how pages are loaded). A difference larger than rounding is a bug: report it with the inputs, then fix it only if the correct formula is unambiguous.

## 3. Search data (only if Claude in Chrome is connected)
Open Search Console with the signed-in account azdine.el.azzaoui@gmail.com (https://search.google.com/u/1/search-console?resource_id=sc-domain%3Asumlymoney.com). Read Performance for the last 28 days: top queries, pages with impressions but a low click rate, pages not indexed. Add 2 to 3 topic ideas that match real queries to the bottom of articles/TOPICS.md. Never sign in or switch accounts. If Chrome is not connected, skip this part.

## 4. Finish
When any fix was made, commit it on a new branch audit/<date> and push that branch only, never main ("Monthly audit <date>: <what>"). Send the owner the list of changes with the old and new value and the official URL for each; he approves in the chat and a session merges the branch the same way as articles/PUBLISH_DRAFT.md. Update articles/AUDIT_STATE.json (last_run, calculators_checked). Report to the owner in Arabic with SendUserMessage, short and clear: how many facts were checked, which ones changed and were fixed, which could not be verified, any formula difference, topic ideas added. Nobody watches this run, so this message is the report.
