import json, collections, re, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8'))
qs=db.get('extra') or []
print('TOTAL',len(qs))
print('GROUPS',collections.Counter(q.get('group') for q in qs))
BAD={'il','lo','la','i','gli','le','un','uno','una','di','a','da','in','con','su','per','tra','fra','e','o','che','del','della','dei','delle','al','alla','ai','alle','nel','nella','nei','nelle','sul','sulla','sui','sulle','dal','dalla','è','sono','deve','devono','può','possono','non','si','come','quando','dove','quale','quali','questo','questa','suo','sua','anche','più','meno','ogni','altro','altra'}
def words(s): return re.findall(r"[A-Za-zÀ-ÿ']+",s.lower())
def susp(q):
    t=(q.get('text') or '').strip(); w=words(t); r=[]
    if len(t)<15: r.append('empty_short')
    if w and w[-1] in BAD: r.append('bad_end:'+w[-1])
    if t.endswith((',',';',':','(')): r.append('ends_punct')
    if t.count('(')>t.count(')'): r.append('unclosed_paren')
    if "secondo l'ordine il veicolo" in t.lower(): r.append('ordine_veicolo')
    return r
def fig(t): return bool(re.search(r'raffigurat|in figura|nella figura|della figura|incrocio rappresentato',t,re.I))
def imgok(q):
    im=q.get('image')
    return bool(im) and os.path.exists(os.path.join(ROOT,str(im).lstrip('/')))
stats={}; ex=[]
for q in qs:
    g=q.get('group') or '?'; s=stats.setdefault(g,collections.Counter()); s['total']+=1; r=susp(q)
    if r: s['truncated']+=1; ex.append((g,q,r))
    if fig(q.get('text') or '') and not q.get('image'): s['fig_no_image']+=1; ex.append((g,q,['fig_no_image']))
    if q.get('image') and not imgok(q): s['image_missing']+=1
    if len((q.get('explanation') or '').strip())<20: s['expl_missing']+=1
for g in sorted(stats): print('STAT',g,dict(stats[g]))
print('ORDINE_SEARCH')
for q in qs:
    if "secondo l'ordine" in (q.get('text') or '').lower(): print(json.dumps(q,ensure_ascii=False))
print('B14_FIRST3')
for q in [x for x in qs if x.get('topic')=='b14'][:3]: print(json.dumps(q,ensure_ascii=False))
print('IMAGE_MISSING_EXAMPLES')
c=collections.Counter()
for q in qs:
    if q.get('image') and not imgok(q) and c[q.get('group')]<5: c[q.get('group')]+=1; print('IMGEX',q.get('group'),q.get('topic'),q.get('id'),q.get('image'),(q.get('text') or '')[:160])
print('EXPL_EXAMPLES')
c=collections.Counter()
for q in qs:
    if len((q.get('explanation') or '').strip())<20 and c[q.get('group')]<3: c[q.get('group')]+=1; print('EXPLEX',q.get('group'),q.get('topic'),q.get('id'),repr(q.get('explanation')),(q.get('text') or '')[:160])
print('EXAMPLES',len(ex))
for g,q,r in ex[:400]: print('EX',g,q.get('topic'),q.get('id'),r,'ans=',q.get('answer'),'img=',q.get('image'),'text=',(q.get('text') or '')[:300])
print('FIG637_ALL')
for q in qs:
    if '637' in str(q.get('image')): print(json.dumps(q,ensure_ascii=False))
print('SHORT_TEXT_ALL')
for q in qs:
    if len((q.get('text') or '').strip())<70: print('SHORT',q.get('group'),q.get('topic'),q.get('id'),'ans=',q.get('answer'),'img=',q.get('image'),'text=',q.get('text'))
print('IMAGE_PATTERNS')
print(collections.Counter((q.get('group'),str(q.get('image')).split('/')[0] if q.get('image') else None) for q in qs))
print('EXPL_BY_TYPE')
print(collections.Counter((q.get('group'),q.get('type'),len((q.get('explanation') or '').strip())<20) for q in qs))
print('INDEX_SEARCH')
idx=open(os.path.join(ROOT,'index.html'),encoding='utf-8',errors='ignore').read()
for needle in ["Nell'attraversare l'incrocio in figura i veicoli","Nell’attraversare l’incrocio in figura i veicoli",'figura_637','Fig. 637']:
    print('NEEDLE',needle,idx.count(needle))
    for m in re.finditer(re.escape(needle),idx): print(idx[max(0,m.start()-220):m.start()+260].replace(chr(10),' '))
print('TOPIC_COUNTS')
print(collections.Counter((q.get('group'),q.get('topic')) for q in qs))
