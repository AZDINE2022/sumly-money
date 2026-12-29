#!/usr/bin/env python3
"""Prints every id you can link to with href="#id" in an article, and the other tools' ids."""
import re, json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
t = open(ROOT + '/public/guides/emergency-fund/index.html', encoding='utf8').read()
u = json.loads(re.search(r'window\.SUMLY_URLS=(\{.*?\});window\.SUMLY_REV', t, re.S).group(1))
for k, v in sorted(u.items()): print(k, v)
