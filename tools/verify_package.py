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
base_payload=read(PKG+'/data/base.js'); base_rows=json.loads(base_payload[base_payload.find(']=')+2:].rstrip(';\n')); b_expl=sum(1 for r in base_rows if (r.get('explanation') or '').strip()); print('VERIFY_B_TOTAL',len(base_rows),'B_EXPLANATIONS',b_expl); assert len(base_rows)==7052 and b_expl==7052; by_id={r.get('id'):r for r in base_rows}; assert all(by_id[s].get('text') and by_id[s].get('explanation') for s in ('base_78','base_800','base_1228')); [print('VERIFY_SAMPLE',s,repr(by_id[s].get('text')),'EXPL',repr((by_id[s].get('explanation') or '')[:180])) for s in ('base_78','base_800','base_1228')]; print('VERIFY_B_COUNTS',{t:counts[('base',t)] for t in ('b02','b03','b04','b05')}); print('VERIFY_RCQC_COUNTS',sum(v for (g,t),v in counts.items() if g=='rcqc' and t.startswith('m')),sum(v for (g,t),v in counts.items() if g=='rcqc' and t.startswith('p'))); avvia=read(PKG+'/AVVIA-QuizPatente.html'); assert all(n in avvia for n in ('Utente 1','Utente 2','Utente 3','>AVANTI</button>','Premi AVANTI quando hai letto','La risposta giusta','data/labels.js',"if (quiz.mode === 'exam') { setTimeout(nextQuestion, 250); return; }")); assert 'setTimeout(nextQuestion, 1100)' not in avvia; print('VERIFY_UI_OK utenti=1/2/3 avanti_manuale=1 simulazione_auto=1'); pkg_files=[os.path.join(root,fn) for root,dirs,files in os.walk(PKG) for fn in files]; external=[(p,pat) for p in pkg_files if p.lower().endswith(('.html','.js','.txt','.json','.svg')) for pat in ('http://','https://','fetch(','serviceWorker','firebase','fonts.googleapis','XMLHttpRequest') if pat in read(p)]; print('VERIFY_PACKAGE_FILES',len(pkg_files)); print('VERIFY_EXTERNAL_REFS',len(external),external[:20]); assert not external; print('VERIFY_OK')
