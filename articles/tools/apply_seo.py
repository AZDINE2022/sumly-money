#!/usr/bin/env python3
"""Apply articles/seo_meta.json (id -> [title, description]) to built pages, app.js and article sources. Idempotent."""
import json, re, os, sys, glob, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import PUB, CONTENT
M = json.load(open(os.path.join(os.path.dirname(CONTENT), 'seo_meta.json'), encoding='utf8'))
HF = json.load(open(os.path.join(os.path.dirname(CONTENT), 'seo_headings.json'), encoding='utf8'))
APP = PUB + '/wp-content/themes/sumly-money/assets/app.js'
def norm(h): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', h))).strip()
def heads(body, i):
    m = dict(HF.get(i, []))
    return re.sub(r'(<h([23])\b[^>]*>)(.*?)(</h\2>)', lambda x: x[1] + H.escape(m[norm(x[3])], quote=False) + x[4] if norm(x[3]) in m else x[0], body, flags=re.S)
for f in glob.glob(PUB + '/**/index.html', recursive=True):
    s = o = open(f, encoding='utf8').read()
    m = re.search(r'window\.SUMLY_ID="([^"]+)"', s)
    if not m: continue
    s = re.sub(r'<main.*?</main>', lambda x: heads(x[0], m[1]), s, 1, re.S)
    if m[1] not in M:
        if s != o: open(f, 'w', encoding='utf8').write(s)
        continue
    t, d = (H.escape(x, quote=True) for x in M[m[1]])
    s = re.sub(r'<title>.*?</title>', lambda _: '<title>%s</title>' % t, s, 1, re.S)
    for attr, val in (('name="description"', d), ('property="og:title"', t), ('property="og:description"', d), ('name="twitter:title"', t), ('name="twitter:description"', d)):
        s = re.sub(r'(<meta %s content=")[^"]*(")' % attr, lambda x: x[1] + val + x[2], s, 1)
    if s != o: open(f, 'w', encoding='utf8').write(s)
# runtime: seo() in app.js prefers these values
s = open(APP, encoding='utf8').read()
FIX = '''(function(){var n=function(x){return x.replace(/\\s+/g," ").trim()};function run(){var l=window.__HFIX[window.SUMLY_ID||"home"];if(!l)return;var m=new Map(l);document.querySelectorAll("#app h2,#app h3").forEach(function(h){var t=m.get(n(h.textContent));if(t)h.textContent=t})}var e=document.getElementById("app");if(!e)return;new MutationObserver(run).observe(e,{childList:true,subtree:true});run()})();
'''
a, b = '/* seo-meta */', '/* /seo-meta */\n'
if a in s: s = s[:s.index(a)] + s[s.index(b) + len(b):]
s = a + 'window.__SEOFIX=' + json.dumps(M, ensure_ascii=False).replace('</', '<\\/') + ';\nwindow.__HFIX=' + json.dumps(HF, ensure_ascii=False).replace('</', '<\\/') + ';\n' + FIX + b + s
old, new = 'const s=SEO[h]||SEO.home;', 'const s=(window.__SEOFIX||{})[h]||SEO[h]||SEO.home;'
assert old in s or new in s, 'seo() not found'
open(APP, 'w', encoding='utf8').write(s.replace(old, new))
for f in glob.glob(CONTENT + '/*.json'):
    i = os.path.basename(f)[:-5]
    if i.startswith('_') or (i not in M and i not in HF): continue
    j = json.load(open(f, encoding='utf8')); before = (j['seo'][:2], j['h'])
    if i in M: j['seo'][:2] = M[i]
    j['h'] = heads(j['h'], i)
    if (j['seo'][:2], j['h']) != before:
        json.dump(j, open(f, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('seo applied to', len(M), 'ids')
