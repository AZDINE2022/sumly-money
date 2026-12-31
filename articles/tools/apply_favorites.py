#!/usr/bin/env python3
"""A plain "Add to favorites" link to Google's source preferences: under the author card on guides and in the footer.
No third-party script. Idempotent. Run after apply_images.py."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import PUB
APP = PUB + '/wp-content/themes/sumly-money/assets/app.js'
URL = 'https://www.google.com/preferences/favorites?q=sumlymoney.com'
STAR = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="currentColor" style="flex:none"><path d="m12 2.8 2.8 5.8 6.4.9-4.6 4.4 1.1 6.3-5.7-3-5.7 3 1.1-6.3L2.8 9.5l6.4-.9z"/></svg>'
def link(cls):
    return ('<p class="%s" style="margin:16px 0"><a href="%s" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;gap:8px;'
            'min-height:44px;padding:8px 18px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);'
            'font-weight:700;text-decoration:none">%s<span>Add Sumly Money to your Google favorites</span></a></p>') % (cls, URL, STAR)
ART, FT = link('gfav'), link('gfav gfav-ft')
OLD = re.compile(r'<p class="gfav[^"]*".*?</p>', re.S)
n = 0
for f in glob.glob(PUB + '/**/*.html', recursive=True):
    s = o = open(f, encoding='utf8').read()
    s = OLD.sub('', s)
    if '/guides/' in f[len(PUB):]:
        s = re.sub(r'(<aside[^>]*class="abx".*?</aside>)', lambda m: m[1] + ART, s, count=1, flags=re.S)
    s = s.replace('<div class="fbb">', FT + '<div class="fbb">', 1)
    if s != o: open(f, 'w', encoding='utf8').write(s); n += 1
js = ('(function(){var A=%s,F=%s;var put=function(){'
      'var b=document.querySelector("#ft .fbb");if(b&&!document.querySelector("#ft .gfav"))b.insertAdjacentHTML("beforebegin",F);'
      'var x=location.pathname.indexOf("/guides/")===0&&document.querySelector("#app article .abx");'
      'if(x&&!document.querySelector("#app .gfav"))x.insertAdjacentHTML("afterend",A)};'
      'new MutationObserver(put).observe(document.body,{childList:true,subtree:true});addEventListener("load",put);put()})();') % (json.dumps(ART), json.dumps(FT))
js = js.replace('</', '<\\/')
A_, B_ = '/* g-favorites */\n', '/* /g-favorites */\n\n'
s = open(APP, encoding='utf8').read()
if A_ in s: s = s[:s.index(A_)] + s[s.index(B_) + len(B_):]
k = s.index('/* ===== ig-upd')
open(APP, 'w', encoding='utf8').write(s[:k] + A_ + js + '\n' + B_ + s[k:])
print('favorites link: changed', n, 'pages')
