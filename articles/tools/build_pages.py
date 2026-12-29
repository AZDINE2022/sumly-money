# -*- coding: utf-8 -*-
import json, re, os, sys, glob, html as H, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import G, ORDER, PUB
from build_new import SEE
TPL = open(PUB + '/guides/emergency-fund/index.html', encoding='utf8').read()
# the template page may already carry the static chrome written by static_chrome.py: undo it
TPL = re.sub(r'<nav class="bcr".*?</nav>', '<a class="back" href="/blog/">&larr; Blog</a>', TPL, 1, re.S)
TPL = re.sub(r'<p class="by">.*?</p>', '', TPL, 1, re.S)
TPL = re.sub(r'<h2[^>]*>Sources and further reading</h2>.*?</aside>(?=\s*</article>)', '', TPL, 1, re.S)
URL = lambda i: '/guides/%s/' % i

def realize(h):
    # href="#id" -> real URL, using the site's own map
    urls = json.loads(re.search(r'window\.SUMLY_URLS=(\{.*?\});window\.SUMLY_REV', TPL, re.S).group(1))
    urls.update({i: URL(i) for i in ORDER})
    def r(m):
        i = m.group(2)
        return 'href=' + m.group(1) + urls[i] + m.group(1) if i in urls else m.group(0)
    out = re.sub(r"href=(['\"])#([a-z0-9-]+)\1", r, h)
    missing = set(re.findall(r"href=['\"]#([a-z0-9-]+)['\"]", out))
    assert not missing, missing
    return out

def esc(s): return H.escape(s, quote=True)

def make_page(id_, article_html=None):
    g = G[id_]
    h = TPL
    seo = g['seo']
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(seo[0]), h, 1, re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(seo[1]), h, 1)
    h = h.replace('<meta property="og:title" content="How to Build an Emergency Fund"><meta property="og:description" content="How much to save, where to keep it and how to build an emergency fund step by step.">',
                  '<meta property="og:title" content="%s"><meta property="og:description" content="%s">' % (esc(seo[0]), esc(seo[1])))
    h = h.replace('emergency-fund.jpg', id_ + '.jpg')
    h = h.replace('https://sumlymoney.com/guides/emergency-fund/', 'https://sumlymoney.com' + URL(id_))
    h = h.replace('window.SUMLY_ID="emergency-fund"', 'window.SUMLY_ID="%s"' % id_)
    body = article_html if article_html is not None else realize(g['h'])
    a = h.index('<a class="back" href="/blog/">')
    b = h.index('</article></main>')
    h = h[:a] + '<a class="back" href="/blog/">&larr; Blog</a><h1 style="font-size:clamp(26px,7vw,36px)">%s</h1><article class="art g">\n%s\n' % (esc(g['t']), body) + h[b:]
    return h

def add_urls(h):
    miss = [i for i in ORDER if '"%s":"\\/guides\\/%s\\/"' % (i, i) not in h]
    if not miss: return h
    add = ''.join('"%s":"\\/guides\\/%s\\/",' % (i, i) for i in miss)
    h = h.replace('"apr":"\\/guides\\/what-is-apr\\/",', '"apr":"\\/guides\\/what-is-apr\\/",' + add, 1)
    addr = ''.join('"\\/guides\\/%s\\/":"%s",' % (i, i) for i in miss)
    h = h.replace('"\\/guides\\/what-is-apr\\/":"apr",', '"\\/guides\\/what-is-apr\\/":"apr",' + addr, 1)
    return h

def write_pages(articles=None):
    articles = articles or {}
    for i in ORDER:
        d = PUB + '/guides/%s' % i
        os.makedirs(d, exist_ok=True)
        open(d + '/index.html', 'w', encoding='utf8').write(add_urls(make_page(i, articles.get(i))))
    # every other page: extend the id/URL maps so SPA links resolve
    for f in glob.glob(PUB + '/**/*.html', recursive=True):
        rel = os.path.relpath(f, PUB)
        if rel.startswith('guides/') and rel.split('/')[1] in ORDER: continue
        s = open(f, encoding='utf8').read()
        n = add_urls(s)
        if n != s: open(f, 'w', encoding='utf8').write(n)

def add_see_also():
    for id_, txt in SEE.items():
        f = PUB + '/guides/%s/index.html' % id_
        s = open(f, encoding='utf8').read()
        t = realize(txt)
        if t in s: continue
        assert s.count('<h2>Common questions</h2>') == 1, id_
        s = s.replace('<h2>Common questions</h2>', t + '<h2>Common questions</h2>')
        open(f, 'w', encoding='utf8').write(s)

def update_blog_and_sitemap():
    add_see_also()
    # blog index (alphabetical by title, as WordPress listed it)
    f = PUB + '/blog/index.html'
    s = open(f, encoding='utf8').read()
    items = re.findall(r'<li><a href="([^"]+)">(.*?)</a></li>', s)
    d = {u: t for u, t in items}
    for i in ORDER: d[URL(i)] = esc(G[i]['t'])
    lis = ''.join('<li><a href="%s">%s</a></li>' % (u, t) for u, t in sorted(d.items(), key=lambda kv: H.unescape(kv[1]).lower()))
    s = re.sub(r'<ul>(<li><a href="/guides/.*?</li>)</ul>', '<ul>' + lis + '</ul>', s, 1, re.S)
    open(f, 'w', encoding='utf8').write(s)
    # sitemap
    f = PUB + '/sitemap.xml'
    s = open(f, encoding='utf8').read()
    for i in ORDER:
        loc = 'https://sumlymoney.com' + URL(i)
        if loc in s: continue
        s = s.replace('</urlset>', '  <url><loc>%s</loc><lastmod>%s</lastmod><priority>0.8</priority></url>\n</urlset>' % (loc, G[i]['date']))
    open(f, 'w', encoding='utf8').write(s)
    # static counts
    for f in (PUB + '/about/index.html', PUB + '/how-we-calculate/index.html'):
        s = open(f, encoding='utf8').read()
        n = re.sub(r'\b\d+ guides', '%d guides' % len([d for d in os.listdir(PUB + '/guides') if os.path.exists(PUB + '/guides/' + d + '/index.html')]), s)
        if n != s: open(f, 'w', encoding='utf8').write(n)

if __name__ == '__main__':
    write_pages(); update_blog_and_sitemap(); print('pages written')
