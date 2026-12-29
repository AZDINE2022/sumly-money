# Content plan for weeks after the first one

Month 1 (29 Dec 2026 to 27 Jan 2027) covered 30 guides and calculators. Week 1 of month 2 (28 Jan to 3 Feb) covers the seven new guides. From week 2 on, work through this list, one carousel per day, in this order:

1. Guides that have no carousel yet (17): build-credit-from-scratch, cmhc-mortgage-insurance, credit-utilization, do-i-need-life-insurance, emergency-fund, how-to-calculate-rental-yield, how-to-read-your-electricity-bill, improve-credit-score, income-tax-brackets-explained, mortgage-stress-test-canada, pay-off-debt-or-invest, roth-vs-traditional-ira, same-mortgage-three-countries, solar-panels-pros-and-cons, tfsa-vs-rrsp, what-does-home-insurance-cover, what-is-pmi.
2. Then the calculators, with the calculator as the link and a worked example from its page: mortgage, take-home pay, savings, retirement, compound interest, credit card payoff, student loan, rent vs buy, and so on.
3. Then a second pass over the older guides with a new angle (a different table or example from the same page).
4. Any guide in articles/STATE.json "published" that is not in social-queue/STATE.json "articles_covered" goes first in the next week (carousel plus a single and two pins), then add its id to articles_covered.

Each day has 5 items: single at 13:00 UTC, carousel at 16:00 UTC, single at 19:00 UTC, pins at 15:00 and 23:00 UTC. Use the file weeks/2027-01-28.json as the model: same keys, same item types.

## Writing rules (HUMAN PASS)
- Start with the point. Short plain sentences. No "It is not X, it is Y".
- No bold, no emoji, no em dashes, no Title Case in headings, no summary ending, no hype words (see BANNED in tools/build_week.py).
- Every number must already appear in a guide or calculator page of the site. build_week.py checks this and lists the numbers it cannot find. Fix the text, never the check.
- Name the source when a figure comes from one (CFPB, IRS, GOV.UK, CRA), as the page does.
- Meta captions never contain a link or a domain-like string. They end with the cta sentence, the hashtags and "#sumlymoney " (one trailing space). build_week.py adds these.
- Singles: title is one fact with its number; panel has either two stats or 2 to 4 bars; note is one short line.
- Carousel: 3 inner slides as (head, big number, body). Head up to about 150 characters, body up to about 150.
- X: x1 under 280 characters, x2 plus the link under 280 (links count 23). Singles and carousels both get a two-post thread; the builder adds the UTM link.
- Pins: title up to 100 characters (include the search words people use), description up to 500 characters, no hashtags, one of these boards: Budgeting and Saving, Mortgages and Home Buying, Debt and Loans, Investing and Retirement, Insurance and Home Energy, Credit and Credit Cards, Taxes and Take-Home Pay.
- Facts about "who says" (CFPB, MoneyHelper, IRS and so on) are copied from the site page, never from memory.
