import json,re,os,collections
D=json.load(open('database_quiz.json',encoding='utf-8'))
print('TOP',type(D),list(D)[:30] if isinstance(D,dict) else len(D))
qs=[]
def walk(x,path=''):
 if isinstance(x,dict):
  if 'text' in x and ('topic' in x or 'options' in x): qs.append((path,x))
  for k,v in x.items(): walk(v,path+'/'+str(k))
 elif isinstance(x,list):
  for i,v in enumerate(x): walk(v,path+f'[{i}]')
walk(D)
print('QUESTIONS_ALL',len(qs))
print('PATHS',collections.Counter(p.split('[')[0] for p,q in qs).most_common(20))
b=[q for p,q in qs if str(q.get('topic','')).startswith('b')]
print('B_TOPIC_QUESTIONS',len(b))
print('B_BY_TOPIC',sorted(collections.Counter(q.get('topic') for q in b).items()))
print('B_EXPL_EMPTY',sum(1 for q in b if not str(q.get('explanation') or '').strip()),'B_EXPL_FULL',sum(1 for q in b if str(q.get('explanation') or '').strip()))
bad=re.compile(r'(di|a|da|in|con|su|per|tra|fra|il|lo|la|i|gli|le|un|uno|una|del|dello|della|dei|degli|delle|al|allo|alla|ai|agli|alle|nel|nella|categoria|che|e|o|non)$',re.I)
for name,arr in [('B',b)]:
 empty=[q for q in arr if not str(q.get('text') or '').strip()]
 trunc=[q for q in arr if str(q.get('text') or '').strip() and (bad.search(str(q['text']).strip().split()[-1]) or len(str(q['text']).strip())<25)]
 raff=[q for q in arr if re.search(r'raffigurat|in figura',str(q.get('text') or ''),re.I) and not q.get('image')]
 miss=[q for q in arr if q.get('image') and not str(q['image']).startswith('http') and not os.path.exists(str(q['image']).lstrip('/'))]
 print(name,'EMPTY',len(empty),'TRUNC_CAND',len(trunc),'RAFF_NOIMG',len(raff),'IMG_MISSING',len(miss))
 for q in trunc: print('TRUNC',q.get('topic'),q.get('id'),repr(q.get('text')),'img=',q.get('image'),'correct=',q.get('correct'))
 for q in raff[:80]: print('RAFF',q.get('topic'),q.get('id'),repr(q.get('text')))
 for q in miss[:80]: print('MISSIMG',q.get('topic'),q.get('id'),q.get('image'),repr(q.get('text'))[:120])
idx=open('index.html',encoding='utf-8',errors='ignore').read()
print('INDEX_BYTES',len(idx),'qp-fix-1612',idx.count('qp-fix-1612'))
