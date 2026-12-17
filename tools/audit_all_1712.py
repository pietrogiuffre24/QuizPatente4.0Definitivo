import json,collections,re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qs=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8')).get('extra') or []
files=[]
for dp,dn,fn in os.walk(ROOT):
    dn[:]=[d for d in dn if d!='.git']
    for f in fn: files.append(os.path.relpath(os.path.join(dp,f),ROOT).replace(os.sep,'/'))
fset=set(files)
STRONG={'di','che','alle','per','il','ordine','se','da','la','con','del','una','seguenti','le','su','un','nel','alla','come','quando','non','gli','della','dei'}
def words(s): return re.findall(r"[A-Za-z\u00c0-\u00ff']+",s.lower())
def norm(s): return re.sub(r'\s+',' ',(s or '').replace('\u2019',"'").strip().lower())
texts=[norm(q.get('text')) for q in qs]
strong=[]
for q in qs:
    t=(q.get('text') or '').strip(); w=words(t)
    if q.get('type')!='mc' and w and w[-1] in STRONG: strong.append(q)
print('STRONG2',len(strong),collections.Counter(q.get('group') for q in strong))
for q in strong:
    nt=norm(q.get('text')); longer=[qs[i].get('id')+':'+(qs[i].get('text') or '') for i,x in enumerate(texts) if x!=nt and x.startswith(nt)][:3]
    print('S2',q.get('group'),q.get('topic'),q.get('id'),'ans=',q.get('answer'),'img=',q.get('image'),'txt=',repr(q.get('text')),'longer=',longer)
def fig(t): return bool(re.search(r'raffigurat|in figura|nella figura|della figura|figura \d|incrocio rappresentato',t,re.I))
for q in qs:
    if fig(q.get('text') or '') and not q.get('image'):
        m=re.search(r'figura (\d+)',q.get('text') or '',re.I); cand='img/nautica/figura_'+m.group(1)+'.png' if m else ''
        print('FN2',q.get('group'),q.get('topic'),q.get('id'),'cand=',cand,cand in fset,'txt=',repr(q.get('text')))
for q in qs:
    if q.get('image') and str(q.get('image')) not in fset and q.get('group')!='rcqc': print('IM2',q.get('group'),q.get('topic'),q.get('id'),'img=',q.get('image'),'txt=',repr(q.get('text')))
idx=open(os.path.join(ROOT,'index.html'),encoding='utf-8',errors='ignore').read()
for a,b in [(0,7000),(1407000,1426000),(1451000,1458000),(1472500,1475784)]:
    for i in range(a,min(b,len(idx)),1800): print('CHUNK',i,repr(idx[i:i+1800]))
print('AUDIT5_DONE')
