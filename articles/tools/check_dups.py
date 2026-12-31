#!/usr/bin/env python3
"""Fail the build if any page repeats the author card, the sources block, the header photo or an element id."""
import glob, re, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import PUB
bad = []
for f in glob.glob(PUB + '/**/*.html', recursive=True):
    h = open(f, encoding='utf8').read()
    a = h[h.find('<main'):h.find('</main>')]
    n = [a.count(k) for k in ('Sources and further reading</h2>', 'Founder and editor of Sumly Money', 'class="imgsrc"', 'class="ph"', 'Figures and rules in this article')]
    d = [x for x, c in collections.Counter(re.findall(r'\sid="([^"]+)"', a)).items() if c > 1]
    d += [x for x, k in collections.Counter(re.findall(r'src="(/photos/[^"]+)"', a)).items() if k > 1]
    if max(n) > 1 or a.count('class="pg"') > 1 or d: bad.append((f[len(PUB):], n, d[:3]))
for b in bad: print('DUPLICATE', b)
print('duplicate check: bad', len(bad))
sys.exit(1 if bad else 0)
