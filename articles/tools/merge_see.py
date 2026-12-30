#!/usr/bin/env python3
"""Run after a draft merge stops on articles/content/_see.json: keeps the sentences from both sides."""
import json, subprocess
P = 'articles/content/_see.json'
def side(n):
    return json.loads(subprocess.run(['git', 'show', ':%d:%s' % (n, P)], capture_output=True, text=True, check=True).stdout)
ours, theirs = side(2), side(3)
for k, v in theirs.items():
    ours.setdefault(k, [])
    ours[k] += [x for x in v if x not in ours[k]]
json.dump(ours, open(P, 'w'), ensure_ascii=False, indent=1)
subprocess.run(['git', 'add', P], check=True)
print('merged _see.json; now run: git commit --no-edit')
