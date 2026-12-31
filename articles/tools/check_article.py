#!/usr/bin/env python3
"""Quality gate for a new article. usage: python3 check_article.py <id> [<id>...]
Exit code 1 if any problem. Fix the article JSON, never this checker."""
import sys, os, re, json, glob, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import ROOT, PUB, CONTENT, ARTS
APP = open(PUB + '/wp-content/themes/sumly-money/assets/app.js', encoding='utf8').read()
SRC_KEYS = set(re.findall(r'(?:^|[{,])([A-Z]{2,8}):\["', APP[APP.index('SRC={'):APP.index('};', APP.index('SRC={'))]))
_sm = APP[APP.index('const SRCMAP='):]; _sm = _sm[:_sm.index('};')]
TOOLS = set(re.findall(r'[{,](\w+):', _sm)) | {'compound'}
BANNED = 'quietly leverage foster multifaceted prioritize delve crucial pivotal landscape testament underscore tapestry realm robust seamless elevate unlock game-changer'.split()
_dt = APP[APP.index('DT={'):]; _dt = _dt[:_dt.index('};')]
DT_ICONS = set(i for tr in re.findall(r'\["[^"]*","(\w+)","(\w+)"\]', _dt) for i in tr)
DT_ICONS |= {i for x in ARTS for i in x['dt'][1:]}
IG_TYPES = {'bars', 'stats', 'rows', 'vs', 'callout', 'stack', 'list', 'chips', 'line', 'scale', 'flow'}
def text(h): return H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h)))
def corpus(skip):
    c = ''
    for f in glob.glob(PUB + '/**/index.html', recursive=True):
        if '/guides/%s/' % skip in f: continue
        c += text(open(f, encoding='utf8', errors='ignore').read()) + ' '
    for a in ARTS:
        if a['id'] != skip: c += text(a['h']) + ' '
    return c
def check(id_):
    P = []
    a = json.load(open('%s/%s.json' % (CONTENT, id_), encoding='utf8'))
    need = 'id seq date il t h c tools src dt seo ig og'.split()
    for k in need:
        if k not in a: P.append('missing field ' + k)
    if P: return P
    if a['id'] != id_ or not re.fullmatch(r'[a-z0-9-]{8,70}', id_): P.append('bad id')
    if len([x for x in ARTS if x['seq'] == a['seq']]) != 1: P.append('seq not unique')
    h = a['h']; t = text(h)
    words = len(t.split())
    if words < 800: P.append('only %d words, need at least 800' % words)
    if not h.startswith("<div class='tip'><b>Key takeaway</b>"): P.append('must start with the Key takeaway tip')
    for need_s in ['<h2>Common questions</h2>', 'What this leaves out', 'How I checked the numbers', 'general information to help you understand']:
        if need_s not in h: P.append('missing section: ' + need_s)
    if len(re.findall(r'<h3>[^<]*\?</h3>', h.split('<h2>Common questions</h2>')[-1])) < 3: P.append('need at least 3 FAQ questions')
    if h.count('<figure class="fg2"></figure>') != 1: P.append('need exactly one <figure class="fg2"></figure>')
    links = re.findall(r"href=['\"]#([a-z0-9-]+)['\"]", h)
    if len(links) < 3: P.append('need at least 3 internal links (href="#id")')
    if len([l for l in links if l not in [x['id'] for x in ARTS] and not os.path.exists(PUB + '/guides/' + l)]) and False: pass
    for tl in a['tools']:
        if tl not in TOOLS: P.append('unknown tool id ' + tl)
    for s in a['src']:
        if s not in SRC_KEYS: P.append('unknown source code ' + s)
    if len(a['dt']) != 3 or a['dt'][1] not in DT_ICONS or a['dt'][2] not in DT_ICONS: P.append('dt must be [label, icon, icon] with icons used by other guides: ' + ', '.join(sorted(DT_ICONS)))
    if a['c'] not in (0, 1, 2, 3): P.append('c must be 0..3 (0 Mortgages and property, 1 Loans debt and credit, 2 Insurance, 3 Saving and retirement)')
    seo = a['seo']
    if not (len(seo) == 3 and len(seo[0]) <= 72 and 70 <= len(seo[1]) <= 170): P.append('seo: title <=72 chars, description 70 to 170 chars, 3 items (title, description, keywords)')
    for sec in a['ig']['secs']:
        if sec['t'] not in IG_TYPES: P.append('ig section type ' + sec['t'])
    for sec in a['ig']['secs']:
        if sec['t'] == 'line' and not all(isinstance(y, (int, float)) for y in sec.get('yticks', [])): P.append('ig line yticks must be plain numbers')
    if a['date'] >= '2027-01-01' and re.search(r'\b(and not|not only|not just)\b', re.sub('<[^>]+>', ' ', h)): P.append('style: state what is true instead of "and not", "not only" or "not just"')
    if len(a['ig']['secs']) < 2: P.append('ig needs at least 2 sections')
    for k in 'num line sub kicker'.split():
        if k not in a['og']: P.append('og missing ' + k)
    # ARTICLE_STANDARD.md: guides dated 2027 or later
    if a['date'] >= '2027-01-01':
        if words < 1100: P.append('standard: only %d words, need 1100' % words)
        m = re.search(r'<figure class="ph"[^>]*><img src="(/photos/[a-z-]+\.webp)"[^>]*alt="([^"]{15,})"', h)
        if not m or not os.path.exists(PUB + m.group(1)): P.append('standard: header photo from public/photos with alt text')
        if not re.search(r'<figure class="ig"><svg', h): P.append('standard: need an in-article chart (bar_figure)')
        if '<table' not in h: P.append('standard: need a table')
        if len(set(links)) < 8: P.append('standard: %d internal links, need 8' % len(set(links)))
        if len({l for l in links if l in TOOLS}) < 2: P.append('standard: need links to 2 calculators')
        if not any(x['t'] in ('line', 'bars', 'stack', 'vs', 'scale', 'flow') for x in a['ig']['secs']): P.append('standard: infographic needs a chart section')
        app = open(PUB + '/wp-content/themes/sumly-money/assets/app.js', encoding='utf8').read()
        exact = 0
        for code in a['src']:
            u = re.search(r'\b%s:\["[^"]*","(https://[^"]+)"' % code, app)
            if u and len(u.group(1).split('/', 3)[3].strip('/').split('/')) >= 1 and u.group(1).split('/', 3)[3].strip('/'): exact += 1
        if exact < 2: P.append('standard: need 2 sources that open an exact page')
        if not 45 <= len(a['seo'][0]) <= 60 or not 120 <= len(a['seo'][1]) <= 155: P.append('standard: seo title 45-60, description 120-155')
        if len(re.findall(r'<h3>[^<]*\?</h3>', h.split('<h2>Common questions</h2>')[-1])) < 4: P.append('standard: need 4 FAQ questions')
    ids = {l.split()[0] for l in __import__('subprocess').run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'list_ids.py')], capture_output=True, text=True).stdout.splitlines() if l.strip()} | {x['id'] for x in ARTS}
    for l in links:
        if l not in ids: P.append('unknown link id ' + l)
    # writing rules
    alltxt = t + ' ' + json.dumps(a['seo']) + ' ' + a['t']
    for w in BANNED:
        if re.search(r'\b' + w, alltxt, re.I): P.append('banned word: ' + w)
    if '\u2014' in alltxt or '\u2013' in alltxt: P.append('dash character found (em or en dash)')
    if re.search('[\U0001F300-\U0001FAFF\u2600-\u27BF]', alltxt): P.append('emoji')
    body = h.replace("<div class='tip'><b>Key takeaway</b>", '')
    if '<b>' in re.sub(r'<p><b>[^<]*</b></p><div class="mtw">', '', body) or '<strong>' in body: P.append('bold text outside the Key takeaway')
    for m in re.findall(r'<h[23]>(.*?)</h[23]>', h):
        m = text(m); w = m.split()
        if sum(1 for x in w[1:] if x[:1].isupper() and not x.isupper() and x not in ('US', 'UK', 'Canada', 'IRA', 'ISA', 'APR', 'CFPB', 'RRSP', 'TFSA')) >= 2: P.append('Title Case heading: ' + m)
    for bad in [r'\bexperts? (say|agree|recommend)', r'\bstudies show', r'\bmany (people )?believe', r"\bit'?s not [^.]{3,40}, it'?s\b", r'\bnot only\b', r'\bgreat question\b', r'\bI hope this helps\b', r'\bin conclusion\b', r'\bin summary\b']:
        if re.search(bad, t, re.I): P.append('writing rule: ' + bad)
    if re.search(r'(in conclusion|to sum up|in summary)', t[-600:], re.I): P.append('summary ending')
    # numbers: every figure must be on another page, listed in "verified_numbers", or computed
    corp = corpus(id_); ok = set(a.get('verified_numbers', {}).keys())
    miss = set()
    for n in re.findall(r'\d[\d,]*(?:\.\d+)?%?', t):
        n = n.rstrip(',')
        if len(n.replace(',', '').replace('.', '').replace('%', '')) < 3 or re.fullmatch(r'20[2-3]\d', n): continue
        if n not in corp and n not in ok: miss.add(n)
    if miss: P.append('numbers not on any other page and not in verified_numbers (add each with its official source URL or the calculation): ' + ', '.join(sorted(miss)))
    for n, why in a.get('verified_numbers', {}).items():
        if len(why) < 12: P.append('verified_numbers entry too short: ' + n)
    return P
if __name__ == '__main__':
    bad = 0
    for i in sys.argv[1:]:
        p = check(i)
        print(i, 'OK' if not p else '')
        for x in p: print('  PROBLEM', x); bad += 1
    sys.exit(1 if bad else 0)
