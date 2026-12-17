import json,collections,re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qs=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8')).get('extra') or []
idx=open(os.path.join(ROOT,'index.html'),encoding='utf-8',errors='ignore').read()
files=[]
for dp,dn,fn in os.walk(ROOT):
    dn[:]=[d for d in dn if d!='.git']
    for f in fn: files.append(os.path.relpath(os.path.join(dp,f),ROOT).replace(os.sep,'/'))
fset=set(files); figmap=set(re.findall(r'"([0-9a-f]{8}-[0-9a-f-]{27,})":"https://ialacolreg',idx))
BAD={'di','che','alle','per','il','ordine','se','da','la','con','del','una','seguenti','le','su','un','nel','alla','come','quando','non','gli','della','dei','veicoli','veicolo','altro','altra','a','e','o','in'}
def words(s): return re.findall(r"[A-Za-z\u00c0-\u00ff']+",s.lower())
def fig(t): return bool(re.search(r'raffigurat|in figura|nella figura|della figura|figura \d|disegno rappresentato',t,re.I))
print('TOTAL',len(qs))
for g in sorted(set(q.get('group') for q in qs)):
    sub=[q for q in qs if q.get('group')==g]
    print('GROUP',g,'total',len(sub),'topics',sorted(collections.Counter(q.get('topic') for q in sub).items()))
    print('GROUPDEF',g,'fig_no_image',sum(1 for q in sub if fig(q.get('text') or '') and not q.get('image')),'fig_no_image_uncovered',sum(1 for q in sub if fig(q.get('text') or '') and not q.get('image') and q.get('id') not in figmap),'image_missing_file',sum(1 for q in sub if q.get('image') and str(q.get('image')) not in fset),'expl_missing',sum(1 for q in sub if len((q.get('explanation') or '').strip())<20))
cand=[]
for q in qs:
    t=(q.get('text') or '').strip(); w=words(t)
    if q.get('type')!='mc' and w and w[-1] in BAD and not re.search(r'[0-9%.)]$',t) and not re.search(r'categoria [A-Z]$',t): cand.append(q)
print('TRUNC_CAND',len(cand),collections.Counter(q.get('group') for q in cand))
for q in cand: print('TC',q.get('group'),q.get('topic'),q.get('id'),'ans=',q.get('answer'),'img=',q.get('image'),'txt=',repr(q.get('text')))
for q in qs:
    if fig(q.get('text') or '') and not q.get('image') and q.get('id') not in figmap: print('FNUN',q.get('group'),q.get('topic'),q.get('id'),repr(q.get('text')))
for q in qs:
    if q.get('image') and str(q.get('image')) not in fset and q.get('group')!='rcqc': print('IMMISS',q.get('group'),q.get('topic'),q.get('id'),q.get('image'),repr(q.get('text')))
print('AUDIT8_DONE')
