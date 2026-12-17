import json,collections,re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qs=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8')).get('extra') or []
idx=open(os.path.join(ROOT,'index.html'),encoding='utf-8',errors='ignore').read()
xp=open(os.path.join(ROOT,'xp/index.html'),encoding='utf-8',errors='ignore').read()
for name,s in [('index',idx),('xp',xp)]:
    for ph in ['attraversare','incrocio in figura','corsia B','sprite','revisione-cqc','qpFixNative','slice(0,50)','slice(0, 50)','substring(0,50)','__c=','__c =']:
        pos=[m.start() for m in re.finditer(re.escape(ph),s)]
        print('PHRASE',name,ph,len(pos),pos[:10])
        for i in pos[:3]: print('PCTX',name,ph,repr(s[max(0,i-260):i+420].replace(chr(10),' ')))
for q in qs:
    t=(q.get('text') or '').lower()
    if 'attraversare' in t and 'incrocio' in t: print('ATTRAV',q.get('group'),q.get('topic'),q.get('id'),'ans=',q.get('answer'),'img=',q.get('image'),'txt=',repr(q.get('text')))
for q in qs:
    t=(q.get('text') or '').lower()
    if 'corsia b' in t or ('corsia' in t and q.get('topic')=='b06'): print('CORSIA',q.get('group'),q.get('topic'),q.get('id'),'ans=',q.get('answer'),'img=',q.get('image'),'txt=',repr(q.get('text')))
figmap=set(re.findall(r'"([0-9a-f]{8}-[0-9a-f-]{27,})":"https://ialacolreg',idx))
print('FIGMAP_KEYS',len(figmap))
def fig(t): return bool(re.search(r'raffigurat|in figura|nella figura|della figura|figura \d|incrocio rappresentato',t,re.I))
fn=[q for q in qs if fig(q.get('text') or '') and not q.get('image')]
print('FN_COVERED',collections.Counter((q.get('group'),q.get('id') in figmap) for q in fn))
for q in fn:
    if q.get('id') not in figmap: print('FN_UNCOV',q.get('group'),q.get('topic'),q.get('id'),repr(q.get('text')))
print('TOPIC_SAMPLES')
for g in sorted(set(q.get('group') for q in qs)):
    for top in sorted(set(q.get('topic') for q in qs if q.get('group')==g)):
        q=next(x for x in qs if x.get('group')==g and x.get('topic')==top)
        print('TS',g,top,'n=',sum(1 for x in qs if x.get('group')==g and x.get('topic')==top),'id=',q.get('id'),'img=',q.get('image'),'txt=',repr((q.get('text') or '')[:110]))
print('AUDIT6_DONE')
