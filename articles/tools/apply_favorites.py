#!/usr/bin/env python3
"""A plain "Add to favorites" link to Google's source preferences: under the author card on guides and in the footer.
No third-party script. Idempotent. Run after apply_images.py."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import PUB
APP = PUB + '/wp-content/themes/sumly-money/assets/app.js'
URL = 'https://www.google.com/preferences/favorites?q=sumlymoney.com'
STAR = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="currentColor" style="flex:none"><path d="m12 2.8 2.8 5.8 6.4.9-4.6 4.4 1.1 6.3-5.7-3-5.7 3 1.1-6.3L2.8 9.5l6.4-.9z"/></svg>'
def link(cls):
    return ('<p class="%s" style="margin:16px 0"><a href="%s" target="_blank" rel="noopener" style="display:flex;align-items:center;gap:14px;'
            'padding:14px 16px;border:1px solid rgba(198,244,50,.55);border-radius:18px;background:linear-gradient(135deg,rgba(198,244,50,.16),rgba(106,166,255,.14)),var(--card);'
            'color:var(--ink);text-decoration:none;text-align:left">'
            '<span aria-hidden="true" style="display:grid;place-items:center;flex:none;width:44px;height:44px;border-radius:50%%;background:#C6F432;color:#06111C">%s</span>'
            '<span style="flex:1;min-width:0"><b style="display:block;font-size:16px;line-height:1.3">Add to Google favorites</b>'
            '<small style="display:block;font-size:13px;line-height:1.4;color:var(--mut)">See Sumly Money more often on Google</small></span>'
            '<span aria-hidden="true" style="flex:none;font-size:26px;line-height:1;color:var(--mut)">&rsaquo;</span></a></p>') % (cls, URL, STAR)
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
