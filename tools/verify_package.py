#!/usr/bin/env python3
import collections
import json
import os
import re

PKG = 'dist/QuizPatente5.0-Portatili'

def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()

labels = json.loads(read(PKG + '/data/labels.js').split('=', 1)[1].rstrip(';\n'))
print('VERIFY_LICENSES', [(x['id'], x['name'], x['group'], x.get('count'), x.get('maxErr')) for x in labels['licenses']])
for grp in sorted(labels['groups']):
    names = [t['name'] for s in labels['groups'][grp]['sections'] for t in s['topics']]
    print('VERIFY_TOPIC_NAMES', grp, names[:10])

db = json.loads(read('database_quiz.json'))
extra = db.get('extra') or []
counts = collections.Counter((q.get('group'), q.get('topic')) for q in extra)
total = 0
missing = []
image_refs = 0
for grp in sorted(set(q.get('group') for q in extra)):
    payload = read('%s/data/%s.js' % (PKG, grp))
    rows = json.loads(payload[payload.find(']=') + 2:].rstrip(';\n'))
    total += len(rows)
    for row in rows:
        img = row.get('image') or ''
        if img:
            image_refs += 1
            if re.match(r'img/revisione-cqc/\d+\.png$', img):
                continue
            if not os.path.exists(os.path.join(PKG, img)):
                missing.append(img)
print('VERIFY_TOTAL_QUESTIONS', total)
print('VERIFY_IMAGE_REFS', image_refs, 'MISSING', len(set(missing)), sorted(set(missing))[:20])
print('VERIFY_SPRITE', os.path.exists(PKG + '/img/revisione-cqc/sprite.jpg'))
print('VERIFY_NAUTICA_IMAGES', len([x for x in os.listdir(PKG + '/img/nautica-web') if x.endswith('.png')]))
assert total == len(extra) == 23883
assert counts[('base', 'b02')] == 662 and counts[('base', 'b03')] == 225
assert counts[('base', 'b04')] == 514 and counts[('base', 'b05')] == 443
assert sum(v for (g, t), v in counts.items() if g == 'rcqc' and t.startswith('m')) == 2485; assert sum(v for (g, t), v in counts.items() if g == 'rcqc' and t.startswith('p')) == 2605
assert not missing
print('VERIFY_OK')
