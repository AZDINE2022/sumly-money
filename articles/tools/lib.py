# -*- coding: utf-8 -*-
"""Shared paths and article loading for the article pipeline."""
import json, glob, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PUB = ROOT + '/public'
CONTENT = ROOT + '/articles/content'
def load():
    arts = []
    for f in glob.glob(CONTENT + '/*.json'):
        if os.path.basename(f).startswith('_'): continue
        arts.append(json.load(open(f, encoding='utf8')))
    arts.sort(key=lambda a: a['seq'])
    return arts
ARTS = load()
G = {a['id']: a for a in ARTS}
ORDER = [a['id'] for a in ARTS]
def see_map():
    raw = json.load(open(CONTENT + '/_see.json', encoding='utf8'))
    return {k: ''.join(v) for k, v in raw.items()}
