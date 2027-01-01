# -*- coding: utf-8 -*-
import json, re, os, sys, hashlib, shutil, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import G, ORDER, PUB, ARTS, see_map
THEME = PUB + '/wp-content/themes/sumly-money/assets'
APP = THEME + '/app.js'
START = '/* ===== guides-2027: checklist, money by age, which account first */'
END = '/* ===== /guides-2027 */'

def js_str(s):
    return json.dumps(s, ensure_ascii=False)

def ig_js(id_, g):
    d = dict(id=id_, kind='secs', title=g['ig']['title'], sub=g['ig']['sub'], tag='US \u00b7 UK \u00b7 Canada', file=g['ig']['file'], secs=g['ig']['secs'], strip=g['ig']['strip'], cap=g['ig']['cap'])
    s = json.dumps(d, ensure_ascii=False)
    return re.sub(r'"(BL|LI|AM)"', r'\1', s)

SEE = see_map()
def js_str_map(d):
    return json.dumps(d, ensure_ascii=False)

def block():
    an = []
    for id_ in ORDER:
        g = G[id_]
        an.append('%s:{t:%s,h:%s,c:%d,tools:%s,src:%s,dt:%s,seo:%s}' % (
            js_str(id_), js_str(g['t']), js_str(g['h']), g['c'], json.dumps(g['tools']), json.dumps(g['src']), json.dumps(g['dt']), json.dumps(g['seo'], ensure_ascii=False)))
    igs = ','.join(ig_js(i, G[i]) for i in ORDER)
    return (START + '\n(function(){\nconst BL="#6AA6FF",LI="#C6F432",AM="#F5B544";\n'
            'window.__UPD=%s;\n'
            'const ORDER=%s;\nconst AN={%s};\n'
            'ORDER.forEach(id=>{const a=AN[id];P[id]=[a.t,a.h];BLOG[a.c][1].push(id);BCG[id]=[a.tools[0]];SEO[id]=a.seo;SRCMAP[id]=a.src;window.__GH.DT[id]=a.dt;GT[id]=a.tools;a.tools.forEach(t=>(TG[t]=TG[t]||[]).unshift(id))});\n'
            'BLOGALL.unshift(...ORDER);\n'
            'IL.splice(0,0,%s);\n'
            'const SEE=%s;\nObject.keys(SEE).forEach(id=>{if(P[id]&&P[id][1].indexOf("<h2>Common questions</h2>")>-1&&P[id][1].indexOf(SEE[id].slice(0,40))<0)P[id][1]=P[id][1].replace("<h2>Common questions</h2>",SEE[id]+"<h2>Common questions</h2>")});\n'
            'window.__IG.add([%s]);\nwindow.__NEWG=ORDER.slice();if(typeof buildMenu==="function")buildMenu();\n})();\n%s\n\n') % (json.dumps({i: G[i]['upd'] for i in ORDER if G[i].get('upd')}), json.dumps(ORDER), ','.join(an), json.dumps([[a['il'],a['id']] for a in sorted(ARTS,key=lambda a:a.get('il_seq',a['seq']))],ensure_ascii=False,separators=(',',':'))[1:-1], js_str_map(SEE), igs, END)

def patch_app():
    s = open(APP, encoding='utf8').read()
    if START in s:
        a = s.index(START); b = s.index(END) + len(END) + 2
        s = s[:a] + s[b:]
    old = '<b>${P[id][0]}</b><span class="ex">'
    new = '<b>${P[id][0]}${(window.__NEWG||[]).includes(id)?\' <em class="nw">New</em>\':""}</b><span class="ex">'
    s = s.replace(old, new)
    k = s.index('/* ===== ig-upd')
    s = s[:k] + block() + s[k:]
    open(APP, 'w', encoding='utf8').write(s)
    return hashlib.sha1(s.encode('utf8')).hexdigest()[:10]

if __name__ == '__main__':
    print(patch_app())
