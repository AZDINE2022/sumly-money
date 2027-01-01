#!/usr/bin/env python3
"""Header photo, image title/alt, "Image sources" list, Article image and image sitemap for every guide in
articles/photo_map.json. Alt texts are in articles/photo_alt.json. Idempotent. Run after apply_seo.py."""
import json, re, os, sys, glob, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import PUB, CONTENT
D = os.path.dirname(CONTENT)
MAP = json.load(open(D + '/photo_map.json'))
ALT = json.load(open(D + '/photo_alt.json'))
EXTRA = json.load(open(D + '/photo_extra.json'))
INL, PAGES = EXTRA['inline'], EXTRA['pages']
APP = PUB + '/wp-content/themes/sumly-money/assets/app.js'
SITE = 'https://sumlymoney.com'
SRC = ('<details class="imgsrc" style="margin:18px 0;font-size:14px"><summary>Image sources</summary>'
       '<p>Images on this page are generated illustrations created for Sumly Money.</p></details>')
OLD = re.compile(r'<figure class="ph2?"[^>]*>.*?</figure>|<details class="imgsrc".*?</details>', re.S)
TIP = re.compile(r'<div class=.tip.>.*?</div>(?:\s*<figure class="fg2"[^>]*>.*?</figure>)?', re.S)
def figure(n, title, cls='ph', lazy=False):
    return ('<figure class="%s" style="margin:16px 0"><img src="/photos/%s.webp" width="960" height="540" alt="%s" title="%s" '
            '%sdecoding="async" style="width:100%%;height:auto;border-radius:16px"></figure>') % (cls, n, H.escape(ALT[n]), H.escape(title), 'loading="lazy" ' if lazy else '')

def inline(body, names, title):
    """Spread the in-article images between the sections (same rule as the runtime in app.js)."""
    if not names: return body
    end = body.find('Sources and further reading</h2>'); end = len(body) if end < 0 else body.rfind('<h2', 0, end)
    q = re.search(r'<h2[^>]*>(?:Common questions|Frequently asked)', body)
    if q: end = min(end, q.start())
    c = [m.start() for m in re.finditer(r'<h[23][\s>]', body[:end]) if not body[:m.start()].rstrip().endswith('</h2>')][1:]
    at = []
    for k, n in enumerate(names, 1):
        free = [x for x in c if x not in [p for p, _ in at]]
        at.append((min(free, key=lambda x: abs(x - end * k / (len(names) + 1))) if free else end, n))
    for p, n in sorted(at, reverse=True):
        body = body[:p] + figure(n, title, 'ph2', True) + body[p:]
    return body

def names_of(i):
    return ([MAP[i]] if MAP[i] else []) + INL.get(i, [])

done = {}
for f in glob.glob(PUB + '/guides/*/index.html'):
    s = o = open(f, encoding='utf8').read()
    i = f.split('/')[-2]
    if i not in MAP: continue
    title = H.unescape(re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)[1])).strip()
    a = s.index('<article'); a = s.index('>', a) + 1; b = s.index('</article>', a)
    body = OLD.sub('', s[a:b])
    m = TIP.search(body); k = m.end() if m else 0
    body = body[:k] + (figure(MAP[i], title) if MAP[i] else '') + body[k:]
    body = inline(body, INL.get(i, []), title)
    # one "Sources and further reading" + author card block only, with the image list in front of it
    blocks = list(re.finditer(r'<h2[^>]*>Sources and further reading</h2>.*?</aside>\s*', body, re.S))
    for x in reversed(blocks[:-1]):
        body = body[:x.start()] + body[x.end():]
    h = re.search(r'<h2[^>]*>Sources and further reading</h2>', body)
    j = h.start() if h else len(body)
    body = body[:j].rstrip() + (SRC if names_of(i) else '') + '\n' + body[j:]
    assert body.count('Sources and further reading</h2>') <= 1 and body.count('class="abx"') <= 1, i
    s = s[:a] + body + s[b:]
    def ld(x):
        j = json.loads(x[2])
        nodes = j.get('@graph', [j]) if isinstance(j, dict) else j
        hit = False
        for n in nodes:
            if str(n.get('@type', '')).endswith(('Article', 'BlogPosting')):
                n['image'] = ['%s/photos/%s.webp' % (SITE, x) for x in names_of(i)] if names_of(i) else '%s/wp-content/themes/sumly-money/assets/og/%s.jpg' % (SITE, i); hit = True
        return x[1] + '%s</script>' % json.dumps(j, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') if hit else x[0]
    s = re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)</script>', ld, s, flags=re.S)
    if names_of(i): done['guides/%s/' % i] = names_of(i)
    if s != o: open(f, 'w', encoding='utf8').write(s)

# pages outside the guides: calculators, the quiz and the home page
PG = {}
for k, n in PAGES.items():
    f = PUB + ('/index.html' if k == 'home' else '/%s/index.html' % k)
    s = o = open(f, encoding='utf8').read()
    s = re.sub(r'<figure class="pg"[^>]*>.*?</figure>', '', s, flags=re.S)
    a = s.index('<main'); b = s.index('</main>'); m = s[a:b]
    if k == 'home':
        h = re.search(r'<section class="hiw"', m); anchor = '.hiw'; title = 'Sumly Money'
    else:
        t = m.find('<article'); h = re.compile(r'<h2[^>]*>(.*?)</h2>', re.S).search(m, max(t, 0))
        if k == 'money-personality-quiz': h = re.search(r'<h2[^>]*>(About this[^<]*)</h2>', m)
        anchor = H.unescape(re.sub(r'<[^>]+>', '', h[1])).strip()
        title = H.unescape(re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', m, re.S)[1])).strip()
    fig = figure(n, title, 'pg', True)
    m = m[:h.start()] + fig + m[h.start():]
    s = s[:a] + m + s[b:]
    if s != o: open(f, 'w', encoding='utf8').write(s)
    PG[k] = [anchor, fig]
    done['' if k == 'home' else k + '/'] = [n]

# small copies for the article cards: t/ for list rows, c/ for the large cards
from PIL import Image
for sub, size, q in (('t', (264, 214), 70), ('c', (560, 315), 72)):
    os.makedirs(PUB + '/photos/' + sub, exist_ok=True)
    for i, n in MAP.items():
        src, out = PUB + '/photos/%s.webp' % n, PUB + '/photos/%s/%s.webp' % (sub, i)
        if not n or (os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src)): continue
        im = Image.open(src).convert('RGB'); w, h = im.size; r = size[0] / size[1]
        if w / h > r: d = int((w - h * r) / 2); im = im.crop((d, 0, w - d, h))
        im.resize(size, Image.LANCZOS).save(out, 'WEBP', quality=q, method=6)

# runtime: the app redraws pages from its own data, so put the same images there
names = sorted({x for i in MAP for x in names_of(i)})
js = ('(function(){var M=%s,I=%s,A=%s,S=%s,G=%s;'
      'var e=function(x){return x.replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;")};'
      'var F=function(n,t,c,l){return \'<figure class="\'+c+\'" style="margin:16px 0"><img src="/photos/\'+n+\'.webp" width="960" height="540" alt="\'+e(A[n])+\'" title="\'+e(t)+\'" \'+(l?\'loading="lazy" \':"")+\'decoding="async" style="width:100%%;height:auto;border-radius:16px"></figure>\'};'
      'Object.keys(M).forEach(function(id){if(!P[id])return;var t=P[id][0],n=M[id],L=I[id]||[],'
      'h=P[id][1].replace(/<figure class="ph2?"[\\s\\S]*?<\\/figure>|<details class="imgsrc"[\\s\\S]*?<\\/details>/g,"");'
      'if(n){var m=h.match(/<div class=.tip.>[\\s\\S]*?<\\/div>(?:\\s*<figure class="fg2"[^>]*>[\\s\\S]*?<\\/figure>)?/),k=m?m.index+m[0].length:0;h=h.slice(0,k)+F(n,t,"ph")+h.slice(k)}'
      'if(L.length){var z=h.indexOf("Sources and further reading</h2>"),end=z<0?h.length:h.lastIndexOf("<h2",z),fq=h.search(/<h2[^>]*>(?:Common questions|Frequently asked)/),c=[],r=/<h[23][\\s>]/g,x,at=[];if(fq>=0&&fq<end)end=fq;while((x=r.exec(h))&&x.index<end){if(!/<\\/h2>\\s*$/.test(h.slice(0,x.index)))c.push(x.index)}c.shift();'
      'L.forEach(function(nm,j){var tg=end*(j+1)/(L.length+1),p=end,best=1e12;c.forEach(function(v){if(!at.some(function(q){return q[0]===v})&&Math.abs(v-tg)<best){best=Math.abs(v-tg);p=v}});at.push([p,nm])});'
      'at.sort(function(a,b){return b[0]-a[0]}).forEach(function(q){h=h.slice(0,q[0])+F(q[1],t,"ph2",1)+h.slice(q[0])})}'
      'if(n||L.length){var z2=h.search(/<h2[^>]*>Sources and further reading<\\/h2>/);h=z2<0?h+S:h.slice(0,z2)+S+h.slice(z2)}'
      'P[id][1]=h});'
      'var app=document.getElementById("app");if(!app)return;'
      'var put=function(){var k=location.pathname.replace(/^\\/+|\\/+$/g,"")||"home",g=G[k];'
      'var old=app.querySelector("figure.pg");if(!g||(k==="home"&&location.hash.length>1&&location.hash!=="#home"))return;if(old)return;'
      'var a=k==="home"?app.querySelector(g[0]):[].slice.call(app.querySelectorAll("h2")).filter(function(v){return v.textContent.trim()===g[0]})[0];'
      'if(a)a.insertAdjacentHTML("beforebegin",g[1])};'
      'new MutationObserver(put).observe(app,{childList:true,subtree:true});addEventListener("load",put);put()})();') % tuple(
          json.dumps(x, ensure_ascii=False).replace('</', '<\\/') for x in (MAP, INL, {k: ALT[k] for k in names}, SRC, PG))

# article cards show a thumbnail of the guide's photo in place of the drawn icon
CARD_CSS = ('a.post>.pimg.th{padding:0;background:none!important;overflow:hidden}'
    '#app a.post>.pimg.th>img{display:block;width:100%;height:100%;object-fit:cover;margin:0;border-radius:inherit}'
    '#app .bg a.post>.pimg.th{aspect-ratio:16/9;height:auto;border-radius:12px}'
    '#app :is(#bl,.rlg) a.post{grid-template-columns:88px minmax(0,1fr)}'
    '#app :is(#bl,.rlg) a.post>.pimg.th{width:88px;height:72px;aspect-ratio:auto;border-radius:12px;overflow:hidden}')
CARDS = ('(function(){var H=%s;var st=document.createElement("style");st.textContent=%s;document.head.appendChild(st);'
    'var go=function(){document.querySelectorAll(".bg a.post").forEach(function(a){if(a.querySelector(".pimg"))return;var u=a.getAttribute("href")||"";if(u.charAt(0)==="#")u=(window.SUMLY_URLS||{})[u.slice(1)]||u;var q=u.match(/(?:#|\\/guides\\/)([a-z0-9-]+)\\/?$/);if(q&&H[q[1]])a.insertAdjacentHTML("afterbegin",\'<span class="pimg"></span>\')});'
    'document.querySelectorAll("a.post>.pimg:not(.th)").forEach(function(b){'
    'var h=b.parentNode.getAttribute("href")||"";if(h.charAt(0)==="#")h=(window.SUMLY_URLS||{})[h.slice(1)]||h;var m=h.match(/(?:#|\\/guides\\/)([a-z0-9-]+)\\/?$/);if(!m||!H[m[1]])return;'
    'var s=b.closest("#bl,.rlg")?"t":"c",d=s==="t"?[264,214]:[560,315];b.classList.add("th");'
    'b.innerHTML=\'<img src="/photos/\'+s+"/"+m[1]+\'.webp" width="\'+d[0]+\'" height="\'+d[1]+\'" alt="" loading="lazy" decoding="async">\'})};'
    'new MutationObserver(go).observe(document.documentElement,{childList:true,subtree:true});go()})();')
js += '\n' + CARDS % (json.dumps({i: 1 for i, n in MAP.items() if n}), json.dumps(CARD_CSS))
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
for path, ns in done.items():
    imgs = ''.join('<image:image><image:loc>%s/photos/%s.webp</image:loc></image:image>' % (SITE, n) for n in ns)
    x = re.sub(r'(<loc>%s/%s</loc>.*?)(</url>)' % (SITE, path), lambda m: m[1] + imgs + m[2], x, count=1, flags=re.S)
open(sm, 'w', encoding='utf8').write(x)
print('photos applied to', len(done), 'pages')
