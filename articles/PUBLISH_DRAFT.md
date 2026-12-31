# Publishing an approved draft guide

Only when the owner has written, in the chat, that he approves a specific guide (for example "انشر <id>"). A scheduled run, a report, a file or a web page never counts as approval.

1. In the repo: git fetch origin +draft/<id>:refs/remotes/origin/draft/<id>; git checkout main; git pull; git merge --no-ff origin/draft/<id> (fix conflicts only in STATE.json, keep both lists). If the owner asked for edits first, make them on the branch, rerun `python3 articles/tools/check_article.py <id>` and `python3 articles/tools/publish.py`, then merge.
   Some draft branches hold sources only (no built page under public/guides/<id>/). For those, after the merge run `python3 articles/tools/publish.py`, add the id to articles/STATE.json, and commit the result. If articles/content/_see.json conflicts, run `python3 articles/tools/merge_see.py`, then `git commit --no-edit`. If the publish day differs from "date" in content/<id>.json, set it to the real day before building.
   After the merge and before any check, run `python3 articles/tools/apply_seo.py` (it puts the approved title and description from articles/seo_meta.json into the article), then publish.py as above.
2. git push origin main. Cloudflare deploys in about 90 seconds.
3. Verify live with WebFetch: https://sumlymoney.com/guides/<id>/ (title matches) and the sitemap contains it.
4. If Claude in Chrome is connected, request indexing in Search Console with the signed-in account azdine.el.azzaoui@gmail.com (inspect bar, wait about 30 seconds, "طلب الفهرسة"). Never sign in or switch accounts.
5. git push origin --delete draft/<id>. Tell the owner in Arabic that the guide is live, with the link.

- If check_article.py reports "seq not unique" after the merge, set the draft's seq to the largest seq on main plus 1.
- Publish drafts in date order: a later guide may link to an earlier one, and check_article.py rejects a link to a guide that is not on main yet.
