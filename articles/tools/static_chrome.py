# -*- coding: utf-8 -*-
"""Write the menu, footer, breadcrumb, byline, sources, author card and the home/quiz body into the raw HTML,
with real URLs, so crawlers that do not run JavaScript see them. Idempotent. Needs /tmp/chrome_parts.json (static_chrome.js)."""
import json, re, os, glob, sys, html as _h
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import PUB
parts = json.load(open('/tmp/chrome_parts.json', encoding='utf8'))
tpl = open(PUB + '/guides/emergency-fund/index.html', encoding='utf8').read()
URLS = json.loads(re.search(r'window\.SUMLY_URLS=(\{.*?\});window\.SUMLY_REV', tpl, re.S).group(1))
URLS['home'] = '/'
unmapped = set()
def real(h):
    def r(m):
        i = m.group(2)
        if i in URLS: return 'href=' + m.group(1) + URLS[i] + m.group(1)
        unmapped.add(i); return m.group(0)
    h = re.sub(r"href=(['\"])#([a-z0-9-]+)\1", r, h)
    return h
sn, ft, ck = real(parts['sn']), real(parts['ft']), real(parts['ck'])
# the cookie banner text stays; only its link becomes real
CK_OLD = re.compile(r'(<div class="ck" id="ck"[^>]*>).*?(</div>\n<footer)', re.S)
n = 0
for f in glob.glob(PUB + '/**/index.html', recursive=True) + [PUB + '/404.html']:
    s = open(f, encoding='utf8').read(); o = s
    s = re.sub(r'<nav id="sn" aria-label="Main">.*?</nav>', lambda m: '<nav id="sn" aria-label="Main">' + sn + '</nav>', s, 1, flags=re.S)
    s = re.sub(r'<footer id="ft"[^>]*>.*?</footer>', lambda m: '<footer id="ft">' + ft + '</footer>', s, 1, flags=re.S)
    s = s.replace('<a class="logo" href="#home">', '<a class="logo" href="/">')
    s = s.replace('<a href="#privacy">Privacy policy</a>', '<a href="%s">Privacy policy</a>' % URLS.get('privacy', '/privacy/'))
    rel = '/' + os.path.relpath(f, PUB).replace('index.html', '').replace('\\', '/')
    pg = parts['pages'].get(rel)
    if pg and 'main' in pg:
        s = re.sub(r'(<main id="app"[^>]*>).*?(</main>)', lambda m: m.group(1) + '\n' + real(pg['main']) + '\n' + m.group(2), s, 1, flags=re.S)
    elif pg and pg.get('src'):
        # breadcrumb in place of the back link, byline after the h1, sources and author card before </article>
        if pg['bcr']:
            if '<nav class="bcr"' in s: s = re.sub(r'<nav class="bcr".*?</nav>', lambda m: real(pg['bcr']), s, 1, flags=re.S)
            else: s = re.sub(r'<a class="back" href="/blog/">&larr; Blog</a>', lambda m: real(pg['bcr']), s, 1)
        s = re.sub(r'<p class="by">.*?</p>', '', s, 1, flags=re.S)
        s = re.sub(r'(</h1>)', lambda m: m.group(1) + real(pg['by']), s, 1)
        s = re.sub(r'<h2[^>]*>Sources and further reading</h2>.*?</aside>(?=\s*</article>)', '', s, 1, flags=re.S)
        s = re.sub(r'\s*</article></main>', lambda m: '</article></main>', s, 1)
        s = s.replace('</article></main>', real(pg['src']) + '\n</article></main>', 1)
        s = re.sub(r'<script type="application/ld\+json" id="ld">.*?</script>\n?', '', s, 1, flags=re.S)
        mt = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S); can = re.search(r'<link rel="canonical" href="([^"]+)"', s); og = re.search(r'<meta property="og:image" content="([^"]+)"', s)
        if mt and can:
            title = _h.unescape(re.sub(r'<[^>]+>', '', mt.group(1))).strip()
            ld = {"@context": "https://schema.org", "@graph": [
                {"@type": "Article", "headline": title, "mainEntityOfPage": can.group(1), "inLanguage": "en",
                 "author": {"@type": "Person", "name": "Azdine El Azzaoui", "url": "https://sumlymoney.com/about/"},
                 "publisher": {"@type": "Organization", "name": "Sumly Money", "url": "https://sumlymoney.com/"},
                 **({"image": og.group(1)} if og else {})},
                {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://sumlymoney.com/"},
                    {"@type": "ListItem", "position": 2, "name": "Blog", "item": "https://sumlymoney.com/blog/"},
                    {"@type": "ListItem", "position": 3, "name": title, "item": can.group(1)}]}]}
            s = s.replace('</head>', '<script type="application/ld+json" id="ld">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>\n</head>', 1)
    if s != o: open(f, 'w', encoding='utf8').write(s); n += 1
print('static chrome written to', n, 'pages; unmapped ids:', sorted(unmapped))
