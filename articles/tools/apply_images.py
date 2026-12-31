#!/usr/bin/env python3
"""Header photo, image title/alt, "Image sources" list, Article image and image sitemap for every guide in
articles/photo_map.json. Alt texts are in articles/photo_alt.json. Idempotent. Run after apply_seo.py."""
import json, re, os, sys, glob, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import PUB, CONTENT
D = os.path.dirname(CONTENT)
MAP = json.load(open(D + '/photo_map.json'))
ALT = json.load(open(D + '/photo_alt.json'))
APP = PUB + '/wp-content/themes/sumly-money/assets/app.js'
SITE = 'https://sumlymoney.com'
SRC = ('<details class="imgsrc" style="margin:18px 0;font-size:14px"><summary>Image sources</summary>'
       '<p>Header image: a generated illustration created for Sumly Money.</p></details>')
OLD = re.compile(r'<figure class="ph"[^>]*>.*?</figure>|<details class="imgsrc".*?</details>', re.S)
TIP = re.compile(r'<div class=.tip.>.*?</div>(?:\s*<figure class="fg2"[^>]*>.*?</figure>)?', re.S)
def figure(i, title):
    n = MAP[i]
    return ('<figure class="ph" style="margin:16px 0"><img src="/photos/%s.webp" width="960" height="540" alt="%s" title="%s" '
            'decoding="async" style="width:100%%;height:auto;border-radius:16px"></figure>') % (n, H.escape(ALT[n]), H.escape(title))

done = {}
for f in glob.glob(PUB + '/guides/*/index.html'):
    s = o = open(f, encoding='utf8').read()
    i = f.split('/')[-2]
    if i not in MAP: continue
    title = H.unescape(re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)[1])).strip()
    a = s.index('<article'); a = s.index('>', a) + 1; b = s.index('</article>', a)
    body = OLD.sub('', s[a:b])
    m = TIP.search(body); k = m.end() if m else 0
    body = body[:k] + (figure(i, title) if MAP[i] else '') + body[k:]
    # one "Sources and further reading" + author card block only, with the image list in front of it
    blocks = list(re.finditer(r'<h2[^>]*>Sources and further reading</h2>.*?</aside>\s*', body, re.S))
    for x in reversed(blocks[:-1]):
        body = body[:x.start()] + body[x.end():]
    h = re.search(r'<h2[^>]*>Sources and further reading</h2>', body)
    j = h.start() if h else len(body)
    body = body[:j].rstrip() + (SRC if MAP[i] else '') + '\n' + body[j:]
    assert body.count('Sources and further reading</h2>') <= 1 and body.count('class="abx"') <= 1, i
    s = s[:a] + body + s[b:]
    def ld(x):
        j = json.loads(x[2])
        nodes = j.get('@graph', [j]) if isinstance(j, dict) else j
        hit = False
        for n in nodes:
            if str(n.get('@type', '')).endswith(('Article', 'BlogPosting')):
                n['image'] = ['%s/photos/%s.webp' % (SITE, MAP[i])] if MAP[i] else '%s/wp-content/themes/sumly-money/assets/og/%s.jpg' % (SITE, i); hit = True
        return x[1] + '%s</script>' % json.dumps(j, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') if hit else x[0]
    s = re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)</script>', ld, s, flags=re.S)
    if MAP[i]: done[i] = title
    if s != o: open(f, 'w', encoding='utf8').write(s)

# runtime: the app redraws the article from P[id][1], so put the same photo there
js = ('(function(){var M=%s,A=%s,S=%s;var e=function(x){return x.replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;")};'
      'Object.keys(M).forEach(function(id){if(!P[id])return;var n=M[id];if(!n){P[id][1]=P[id][1].replace(/<figure class="ph"[\\s\\S]*?<\\/figure>|<details class="imgsrc"[\\s\\S]*?<\\/details>/g,"");return}'
      'var f=\'<figure class="ph" style="margin:16px 0"><img src="/photos/\'+n+\'.webp" width="960" height="540" alt="\'+e(A[n])+\'" title="\'+e(P[id][0])+\'" decoding="async" style="width:100%%;height:auto;border-radius:16px"></figure>\';'
      'var h=P[id][1].replace(/<figure class="ph"[\\s\\S]*?<\\/figure>|<details class="imgsrc"[\\s\\S]*?<\\/details>/g,"");'
      'var m=h.match(/<div class=.tip.>[\\s\\S]*?<\\/div>(?:\\s*<figure class="fg2"[^>]*>[\\s\\S]*?<\\/figure>)?/),k=m?m.index+m[0].length:0;'
      'P[id][1]=h.slice(0,k)+f+h.slice(k)+S})})();') % tuple(json.dumps(x, ensure_ascii=False).replace('</', '<\\/') for x in (MAP, ALT, SRC))
A_, B_ = '/* guide-photos */\n', '/* /guide-photos */\n\n'
s = open(APP, encoding='utf8').read()
if A_ in s: s = s[:s.index(A_)] + s[s.index(B_) + len(B_):]
k = s.index('/* ===== ig-upd')
open(APP, 'w', encoding='utf8').write(s[:k] + A_ + js + '\n' + B_ + s[k:])

sm = PUB + '/sitemap.xml'
x = open(sm, encoding='utf8').read()
x = re.sub(r'<image:image>.*?</image:image>', '', x)
if 'xmlns:image=' not in x:
    x = x.replace('<urlset ', '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" ', 1)
for i in done:
    x = re.sub(r'(<loc>%s/guides/%s/</loc>.*?)(</url>)' % (SITE, i), lambda m: m[1] + '<image:image><image:loc>%s/photos/%s.webp</image:loc></image:image>' % (SITE, MAP[i]) + m[2], x, count=1)
open(sm, 'w', encoding='utf8').write(x)
print('photos applied to', len(done), 'pages')
