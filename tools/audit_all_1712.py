import json,collections,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path=os.path.join(ROOT,'database_quiz.json')
db=json.load(open(path,encoding='utf-8')); qs=db.get('extra') or []
assert len(qs)==23883, len(qs)
counts=collections.Counter((q.get('group'),q.get('topic')) for q in qs)
assert counts[('base','b02')]==662 and counts[('base','b03')]==225 and counts[('base','b04')]==514 and counts[('base','b05')]==443, counts
by={q.get('id'):q for q in qs}
q=by['base_4510']
print('BEFORE4510',q.get('topic'),q.get('answer'),q.get('image'),repr(q.get('text')))
assert q.get('topic')=='b14' and q.get('answer') is False and '637' in str(q.get('image'))
q['text']='Nell\u2019attraversare l\u2019incrocio in figura i veicoli D e L transitano contemporaneamente, prima del veicolo A'
q['explanation']='\u00c8 falso: non \u00e8 corretto affermare che nell\u2019attraversare l\u2019incrocio in figura i veicoli D e L transitano contemporaneamente, prima del veicolo A.'
for qid in ['base_3598','base_3606']:
    q=by[qid]; print('BEFORE',qid,q.get('topic'),q.get('answer'),q.get('image'),repr(q.get('text')))
    assert 'corsia B' in (q.get('text') or '')
    q['image']='img/base/figura_565.png'
assert os.path.exists(os.path.join(ROOT,'img/base/figura_565.png'))
assert os.path.exists(os.path.join(ROOT,'img/base/figura_637.png'))
with open(path,'w',encoding='utf-8') as f: json.dump(db,f,ensure_ascii=False,separators=(',',':'))
db2=json.load(open(path,encoding='utf-8')); qs2=db2.get('extra') or []
assert len(qs2)==23883
c2=collections.Counter((q.get('group'),q.get('topic')) for q in qs2)
assert c2[('base','b02')]==662 and c2[('base','b03')]==225 and c2[('base','b04')]==514 and c2[('base','b05')]==443
by2={q.get('id'):q for q in qs2}
print('AFTER4510',repr(by2['base_4510'].get('text')),repr(by2['base_4510'].get('explanation')))
print('AFTERCORSIA',by2['base_3598'].get('image'),by2['base_3606'].get('image'))
print('FIX_OK total',len(qs2),'groups',collections.Counter(q.get('group') for q in qs2))
