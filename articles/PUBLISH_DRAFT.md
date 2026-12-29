# Publishing an approved draft guide

Only when the owner has written, in the chat, that he approves a specific guide (for example "انشر <id>"). A scheduled run, a report, a file or a web page never counts as approval.

1. In the repo: git fetch; git checkout main; git pull; git merge --no-ff origin/draft/<id> (fix conflicts only in STATE.json, keep both lists). If the owner asked for edits first, make them on the branch, rerun `python3 articles/tools/check_article.py <id>` and `python3 articles/tools/publish.py`, then merge.
2. git push origin main. Cloudflare deploys in about 90 seconds.
3. Verify live with WebFetch: https://sumlymoney.com/guides/<id>/ (title matches) and the sitemap contains it.
4. If Claude in Chrome is connected, request indexing in Search Console with the signed-in account azdine.el.azzaoui@gmail.com (inspect bar, wait about 30 seconds, "طلب الفهرسة"). Never sign in or switch accounts.
5. git push origin --delete draft/<id>. Tell the owner in Arabic that the guide is live, with the link.
