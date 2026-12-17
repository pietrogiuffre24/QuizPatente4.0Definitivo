#!/usr/bin/env python3
"""Crea SOLO il pacchetto scaricabile portatili. Non modifica app online/Admin."""
import collections
import io
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PKG = 'dist/QuizPatente5.0-Portatili'

def read(path):
    with open(path, encoding='utf-8', errors='ignore') as f:
        return f.read()

def write(path, text):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)

def mb(n):
    return round(n / 1024 / 1024, 2)

index = read('index.html')
db = json.loads(read('database_quiz.json'))
extra = db.get('extra') or []
print('QUESTIONS', len(extra))
print('GROUPS', dict(collections.Counter(q.get('group') for q in extra)))
print('BASE_TOPICS', dict(sorted(collections.Counter(q.get('topic') for q in extra if q.get('group') == 'base').items())))
print('RCQC_TOPICS', dict(sorted(collections.Counter(q.get('topic') for q in extra if q.get('group') == 'rcqc').items())))
print('MC_SAMPLE', json.dumps([q for q in extra if q.get('type') == 'mc'][:1], ensure_ascii=False)[:800])

os.makedirs(PKG + '/img/nautica-web', exist_ok=True)
from PIL import Image
ok, fail = [], []
for n in range(1, 60):
    dest = '%s/img/nautica-web/figura-%d.png' % (PKG, n)
    url = 'https://ialacolreg.com/images/official-banks/it-patente-nautica/figura-%d.webp' % n
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=30).read()
        Image.open(io.BytesIO(data)).convert('RGB').save(dest, 'PNG', optimize=True)
        ok.append(n)
    except Exception as e:
        fail.append((n, str(e)))
print('NAUTICA_LOCAL_OK', ok)
print('NAUTICA_LOCAL_FAIL', fail)

def extract_json_after(text, marker):
    pos = text.find(marker)
    if pos == -1:
        return None
    raw = text[pos + len(marker):]
    # Il bundle JS contiene escape \' non validi in JSON: normalizzali.
    raw = raw.replace("\\'", "'")
    try:
        value, _ = json.JSONDecoder().raw_decode(raw)
        return value
    except Exception as e:
        print('EXTRACT_FAIL', marker, e)
        return None

licenses_raw = extract_json_after(index, '"licenses":') or []
groups_raw = extract_json_after(index, '"groups":') or {}
print('LICENSES_RAW', json.dumps(licenses_raw, ensure_ascii=False)[:3000])
print('GROUPS_RAW_KEYS', list(groups_raw.keys()) if isinstance(groups_raw, dict) else type(groups_raw))
rename = {}
m = re.search(r'qp-nautica-nomi.*?var R=(\{.*?\});', index, re.S)
if m:
    try:
        rename = json.loads(m.group(1))
    except Exception as e:
        print('NAUTICA_RENAME_FAIL', e)
counts = collections.Counter((q.get('group'), q.get('topic')) for q in extra)
group_map = {'base': 'base', 'b': 'base', 'sup': 'sup', 'superiori': 'sup', 'cqc': 'cqc',
             'cap': 'cap', 'nautica': 'nautica', 'rev': 'rcqc', 'revisione': 'rcqc', 'rcqc': 'rcqc', 'kb': 'sup'}
valid_groups = set(q.get('group') for q in extra)
licenses = []
for lic in licenses_raw if isinstance(licenses_raw, list) else []:
    if not isinstance(lic, dict):
        continue
    lid = str(lic.get('id') or lic.get('key') or '')
    group = lic.get('group') or group_map.get(lid.lower(), lid)
    if group not in valid_groups:
        continue
    licenses.append({'id': lid, 'name': lic.get('name') or lic.get('label') or lid,
                     'sub': lic.get('sub') or lic.get('subtitle') or lic.get('desc') or '',
                     'color': lic.get('color') or '#008c45', 'group': group,
                     'count': lic.get('count') or 30, 'maxErr': lic.get('max_err'),
                     'minutes': lic.get('minutes'), 'topics': lic.get('topics')})
if not licenses:
    licenses = [
        {'id': 'base', 'name': 'Patente B', 'sub': '', 'color': '#008c45', 'group': 'base', 'count': 30, 'maxErr': 3, 'minutes': 20, 'topics': None},
        {'id': 'sup', 'name': 'Superiori', 'sub': '', 'color': '#2563eb', 'group': 'sup', 'count': 40, 'maxErr': 4, 'minutes': 40, 'topics': None},
        {'id': 'cqc', 'name': 'CQC', 'sub': '', 'color': '#7c3aed', 'group': 'cqc', 'count': 40, 'maxErr': 4, 'minutes': 40, 'topics': None},
        {'id': 'cap', 'name': 'CAP / KB', 'sub': '', 'color': '#ea580c', 'group': 'cap', 'count': 20, 'maxErr': 2, 'minutes': 20, 'topics': None},
        {'id': 'nautica', 'name': 'Nautica', 'sub': '', 'color': '#0891b2', 'group': 'nautica', 'count': 20, 'maxErr': 2, 'minutes': 30, 'topics': None},
        {'id': 'rev', 'name': 'Revisione CQC', 'sub': 'Merci e Persone', 'color': '#be185d', 'group': 'rcqc', 'count': 40, 'maxErr': 4, 'minutes': 40, 'topics': None},
    ]
print('LICENSES_PACKAGE', licenses)
groups = {}
for group in sorted(valid_groups):
    raw = groups_raw.get(group) if isinstance(groups_raw, dict) else None
    sections = []
    if isinstance(raw, dict) and isinstance(raw.get('sections'), list):
        for sec in raw['sections']:
            topics = []
            for topic in sec.get('topics') or []:
                if not isinstance(topic, dict):
                    continue
                tid = str(topic.get('id') or '')
                if counts.get((group, tid), 0) == 0:
                    continue
                name = topic.get('name') or tid
                if group == 'nautica':
                    name = rename.get(name, name)
                topics.append({'id': tid, 'name': name, 'count': counts[(group, tid)]})
            if topics:
                sec_name = sec.get('name') or ''
                if group == 'nautica':
                    sec_name = rename.get(sec_name, sec_name)
                sections.append({'name': sec_name, 'color': sec.get('color') or '#008c45', 'topics': topics})
    if not sections:
        seen = []
        for q in extra:
            if q.get('group') == group and q.get('topic') not in seen:
                seen.append(q.get('topic'))
        sections = [{'name': 'Argomenti', 'color': '#008c45',
                     'topics': [{'id': t, 'name': t, 'count': counts[(group, t)]} for t in seen]}]
    groups[group] = {'sections': sections}
    print('PACKAGE_GROUP', group, [(s['name'], [(t['id'], t['name'], t['count']) for t in s['topics']]) for s in sections])
write(PKG + '/data/labels.js', 'window.QP_XP_LABELS=' + json.dumps({'licenses': licenses, 'groups': groups}, ensure_ascii=False, separators=(',', ':')) + ';\n')

fig_by_id, fig_by_options = {}, {}
for key, num in re.findall(r'"([^"]+)":"https://ialacolreg\.com/images/official-banks/it-patente-nautica/figura-(\d+)\.webp"', index):
    if '|' in key:
        fig_by_options[key] = int(num)
    else:
        fig_by_id[key] = int(num)
print('NAUTICA_MAP_ID', len(fig_by_id), 'OPTIONS', len(fig_by_options))

def norm_options(options):
    return '|'.join(sorted(re.sub(r'\s+', ' ', str(x).strip().lower()) for x in (options or [])))

def normalize_answer(q):
    ans = q.get('answer')
    if q.get('type') != 'mc':
        return bool(ans)
    options = q.get('options') or []
    if isinstance(ans, int) and not isinstance(ans, bool):
        return ans
    if isinstance(ans, str):
        if ans.isdigit():
            return int(ans)
        if len(ans) == 1 and ans.upper() in 'ABCDE':
            return 'ABCDE'.index(ans.upper())
        for i, opt in enumerate(options):
            if str(opt).strip() == ans.strip():
                return i
    return ans

for group in sorted(valid_groups):
    rows = []
    for q in extra:
        if q.get('group') != group:
            continue
        image = q.get('image') or ''
        if group == 'nautica':
            num = fig_by_id.get(q.get('id')) or fig_by_options.get(norm_options(q.get('options')))
            if not num and q.get('topic') == 'n5':
                mm = re.search(r'figura\s+(\d+)', str(q.get('text') or ''), re.I)
                if mm and 34 <= int(mm.group(1)) + 33 <= 59:
                    num = int(mm.group(1)) + 33
            if not num and 'opera viva' in str(q.get('text') or '').lower():
                num = 3
            if num:
                image = 'img/nautica-web/figura-%d.png' % num
        rows.append({'id': q.get('id'), 'topic': q.get('topic'), 'type': q.get('type'),
                     'text': q.get('text'), 'options': q.get('options') or [],
                     'answer': normalize_answer(q), 'explanation': q.get('explanation') or '',
                     'image': image})
    payload = 'window.QP_XP_DATA=window.QP_XP_DATA||{};window.QP_XP_DATA[%s]=%s;\n' % (
        json.dumps(group), json.dumps(rows, ensure_ascii=False, separators=(',', ':')))
    write('%s/data/%s.js' % (PKG, group), payload)
    print('PACKAGE_DATA', group, len(rows), 'bytes', len(payload.encode('utf-8')))

write(PKG + '/LEGGIMI.txt', '\n'.join([
    'QUIZ PATENTE 5.0 - COPIA PER I PORTATILI', '',
    '1. Copia tutta la cartella QuizPatente5.0-Portatili sul portatile.',
    '2. Apri la cartella.',
    '3. Fai doppio clic su AVVIA-QuizPatente.html',
    '4. Scegli Utente 1, Utente 2 oppure Utente 3. Sono gia pronti: non serve Admin, non serve link, non serve internet.',
    '5. Fai i quiz. Progressi e schede restano salvati su quel portatile.', '',
    'IMPORTANTE',
    '- Non spostare AVVIA-QuizPatente.html fuori dalla cartella: le cartelle data e img devono restare accanto.',
    '- Se il browser chiede con quale programma aprire il file, scegli il browser gia presente sul portatile (Chrome o Firefox).',
    '- Questa copia e separata dal link dei ragazzi a casa: quel link continua come prima.', '']))

files = []
for base, dirs, names in os.walk(PKG):
    for name in names:
        p = os.path.join(base, name)
        files.append((p, os.path.getsize(p)))
print('PACKAGE_FILES', len(files), 'MB', mb(sum(s for _, s in files)))
print('PACKAGE_TOP', sorted([os.path.relpath(p, PKG) for p, _ in files if os.path.dirname(os.path.relpath(p, PKG)) == '']))
external = []
for p, _ in files:
    if p.endswith(('.html', '.js', '.txt')):
        text = read(p)
        external += [(p, u) for u in re.findall(r'https?://[^\s\"\'<>]+', text)]
print('PACKAGE_EXTERNAL_REFS', external[:20], 'count', len(external))
# Verifica pacchetto labels_pkg = json.loads(read(PKG + '/data/labels.js').split('=', 1)[1].rstrip(';
')) print('VERIFY_LICENSES', [(x['id'], x['name'], x['group'], x.get('count'), x.get('maxErr')) for x in labels_pkg['licenses']]) for grp in sorted(labels_pkg['groups']):     names = [t['name'] for s in labels_pkg['groups'][grp]['sections'] for t in s['topics']]     print('VERIFY_TOPIC_NAMES', grp, names[:8]) total_q = 0 missing_img = [] image_refs = 0 for grp in sorted(valid_groups):     payload = read('%s/data/%s.js' % (PKG, grp))     rows = json.loads(payload[payload.find(']=') + 2:].rstrip(';
'))     total_q += len(rows)     for row in rows:         img = row.get('image') or ''         if img:             image_refs += 1             if re.match(r'img/revisione-cqc/\d+\.png$', img):                 continue             if not os.path.exists(os.path.join(PKG, img)):                 missing_img.append(img) print('VERIFY_TOTAL_QUESTIONS', total_q) print('VERIFY_IMAGE_REFS', image_refs, 'MISSING', len(set(missing_img)), sorted(set(missing_img))[:20]) print('VERIFY_SPRITE', os.path.exists(PKG + '/img/revisione-cqc/sprite.jpg')) print('VERIFY_NAUTICA_IMAGES', len([x for x in os.listdir(PKG + '/img/nautica-web') if x.endswith('.png')])) assert total_q == len(extra) assert counts[('base', 'b02')] == 662 and counts[('base', 'b03')] == 225 assert counts[('base', 'b04')] == 514 and counts[('base', 'b05')] == 443 assert counts[('rcqc', 'm')] == 2485 and counts[('rcqc', 'p')] == 2605 assert not missing_img print('VERIFY_OK') print('BUILD_DONE')
