import json, collections, re, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8'))
qs=db.get('extra') or []
print('TOTAL',len(qs))
print('GROUPS',collections.Counter(q.get('group') for q in qs))
print('TOPICS',collections.Counter((q.get('group'),q.get('topic')) for q in qs))
BAD_END={'il','lo','la','i','gli','le','un','uno','una','di','a','da','in','con','su','per','tra','fra','e','o','che','del','della','dei','delle','al','alla','ai','alle','nel','nella','nei','nelle','sul','sulla','sui','sulle','dal','dalla','è','sono','deve','devono','può','possono','non','si','come','quando','dove','quale','quali','questo','questa','questi','queste','suo','sua','loro','anche','più','meno','molto','tutto','tutti','ogni','altro','altra','stesso','stessa','primo','secondo','ordine','veicolo','veicoli'}
def words(s): return re.findall(r"[A-Za-zÀ-ÿ']+",s.lower())
def suspicious(q):
    t=(q.get('text') or '').strip(); w=words(t); reasons=[]
    if len(t)<15: reasons.append('empty_short')
    if w and w[-1] in BAD_END: reasons.append('bad_end:'+w[-1])
    if t and t[-1] not in '.?!:;)"' and len(t)>40 and w and w[-1] in BAD_END: reasons.append('no_terminal')
    if 'secondo l\'ordine' in t.lower(): reasons.append('ordine')
    return reasons
def fig_mention(t): return bool(re.search(r'raffigurat|in figura|nella figura|della figura|figura rappresenta|incrocio rappresentato|segnale raffigurato|pannello raffigurato',t,re.I))
def img_ok(q):
    im=q.get('image')
    if not im: return False
    p=os.path.join(ROOT,str(im).lstrip('/'))
    return os.path.exists(p)
stats={}; examples=[]
for q in qs:
    g=q.get('group') or '?'; s=stats.setdefault(g,collections.Counter()); s['total']+=1
    r=suspicious(q)
    if r: s['truncated_suspect']+=1; examples.append((g,q,r))
    t=q.get('text') or ''
    if fig_mention(t) and not q.get('image'): s['fig_mention_no_image']+=1; examples.append((g,q,['fig_no_image']))
    if q.get('image') and not img_ok(q): s['image_missing_file']+=1; examples.append((g,q,['image_missing:'+str(q.get('image'))]))
    if not (q.get('explanation') or '').strip() or len((q.get('explanation') or '').strip())<20: s['explanation_missing_short']+=1
    if q.get('type')=='mc' and (not q.get('options') or any(not str(o).strip() for o in q.get('options') or [])): s['options_bad']+=1
for g in sorted(stats): print('STAT',g,dict(stats[g]))
print('B14_FIRST')
for q in [x for x in qs if x.get('topic')=='b14'][:5]: print(json.dumps(q,ensure_ascii=False))
print('EXAMPLES',len(examples))
for g,q,r in examples[:300]: print('EX',g,q.get('topic'),q.get('id'),r,'ans=',q.get('answer'),'img=',q.get('image'),'text=',(q.get('text') or '')[:260])
