import json,collections,re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qs=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8')).get('extra') or []
idx=open(os.path.join(ROOT,'index.html'),encoding='utf-8',errors='ignore').read()
for q in qs:
    if '637' in str(q.get('image')): print('FIG637',q.get('id'),'ans=',q.get('answer'),'len=',len(q.get('text') or ''),'txt=',repr(q.get('text')),'expl=',repr(q.get('explanation')))
for ph in ['firebasedatabase','/questions','questions.json','extra','b14','figura_637','qp40']:
    pos=[m.start() for m in re.finditer(re.escape(ph),idx)]
    print('PH',ph,len(pos),pos[:15])
    for i in pos[:5]: print('CTX',ph,repr(idx[max(0,i-240):i+380].replace(chr(10),' ')))
def fig(t): return bool(re.search(r'raffigurat|in figura|nella figura|della figura|figura \d',t,re.I))
fn=[q for q in qs if q.get('group')=='nautica' and fig(q.get('text') or '') and not q.get('image')]
for q in fn[:8]: print('NAUTFN',q.get('topic'),q.get('id'),'opts=',q.get('options'),'ans=',q.get('answer'),'txt=',repr(q.get('text')))
for g,top in [('sup','s06'),('cap','k1'),('cap','k4'),('nautica','n5'),('nautica','n1')]:
    for q in [x for x in qs if x.get('group')==g and x.get('topic')==top][:3]: print('SAMPLE',g,top,q.get('id'),'img=',q.get('image'),'txt=',repr(q.get('text')))
print('AUDIT7_DONE')
