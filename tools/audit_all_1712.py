import json,collections,re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8'))
qs=db.get('extra') or []
print('META',db.get('meta'))
print('TOTAL',len(qs),'GROUPS',collections.Counter(q.get('group') for q in qs))
print('TYPES',collections.Counter(q.get('type') for q in qs))
print('TOPICS',sorted(collections.Counter((q.get('group'),q.get('topic')) for q in qs).items()))
files=[]
for dp,dn,fn in os.walk(ROOT):
    dn[:]=[d for d in dn if d!='.git']
    for f in fn: files.append(os.path.relpath(os.path.join(dp,f),ROOT).replace(os.sep,'/'))
fset=set(files)
print('FILEDIRS',collections.Counter(f.split('/')[0] for f in files))
print('IMGDIRS',collections.Counter('/'.join(f.split('/')[:2]) for f in files if f.startswith('img/')))
def imgok(im):
    if not im: return False
    s=str(im).strip().lstrip('/')
    return s in fset or ('xp/'+s) in fset
BAD={'il','lo','la','i','gli','le','un','uno','una','di','a','da','in','con','su','per','tra','fra','e','o','che','del','della','dei','delle','al','alla','ai','alle','dal','dalla','nel','nella','sul','sulla','come','quando','se','non','altro','altra','seguente','seguenti','ordine','veicolo','veicoli'}
def words(s): return re.findall(r"[A-Za-z\u00c0-\u00ff']+",s.lower())
def susp(q):
    t=(q.get('text') or '').strip(); w=words(t); r=[]
    if len(t)<15: r.append('empty_short')
    if w and w[-1] in BAD: r.append('bad_end:'+w[-1])
    if t.endswith((',',';',':','(','-')): r.append('ends_punct')
    if t.count('(')>t.count(')'): r.append('unclosed_paren')
    return r
def fig(t): return bool(re.search(r'raffigurat|in figura|nella figura|della figura|figura \d|incrocio rappresentato',t,re.I))
stats={}; trunc=[]; fignone=[]; imgmiss=[]
for q in qs:
    g=q.get('group') or '?'; s=stats.setdefault(g,collections.Counter()); s['total']+=1; r=susp(q)
    if r: s['truncated']+=1; trunc.append((g,q,r))
    if fig(q.get('text') or '') and not q.get('image'): s['fig_no_image']+=1; fignone.append((g,q))
    if q.get('image') and not imgok(q.get('image')): s['image_missing']+=1; imgmiss.append((g,q))
    if len((q.get('explanation') or '').strip())<20: s['expl_missing']+=1
for g in sorted(stats): print('STAT',g,dict(stats[g]))
print('TRUNC_BADWORDS',collections.Counter(r[0] for g,q,r in trunc))
for g in sorted(stats):
    print('TRUNC_EXAMPLES',g)
    for gg,q,r in [x for x in trunc if x[0]==g][:40]: print('TR',g,q.get('topic'),q.get('id'),r,'ans=',q.get('answer'),'img=',q.get('image'),'txt=',repr(q.get('text')))
print('FIG_NO_IMAGE_ALL')
for g,q in fignone: print('FN',g,q.get('topic'),q.get('id'),'ans=',q.get('answer'),'txt=',repr(q.get('text')))
print('IMAGE_MISSING_PREFIX',collections.Counter((g,'/'.join(str(q.get('image')).split('/')[:2])) for g,q in imgmiss))
for g in sorted(stats):
    print('IMG_MISS_EXAMPLES',g)
    for gg,q in [x for x in imgmiss if x[0]==g][:25]:
        base=os.path.basename(str(q.get('image'))); alt=[f for f in files if os.path.basename(f)==base][:5]
        print('IM',g,q.get('topic'),q.get('id'),'img=',q.get('image'),'alt=',alt,'txt=',repr((q.get('text') or '')[:160]))
print('EXPL_BY_TOPIC',sorted(collections.Counter((q.get('group'),q.get('topic')) for q in qs if len((q.get('explanation') or '').strip())<20).items()))
print('B14_INCROCIO')
for q in qs:
    t=(q.get('text') or '').lower()
    if q.get('topic')=='b14' and ('637' in str(q.get('image')) or 'passano' in t or 'ordine' in t): print('B14',q.get('id'),'ans=',q.get('answer'),'img=',q.get('image'),'txt=',repr(q.get('text')))
phrases=["incrocio in figura i veicoli","secondo l'ordine il veicolo","fig637","figura_637","Fig. 637","database_quiz"]
for rel in files:
    if not rel.lower().endswith(('.html','.js','.json','.py','.txt','.md','.yml')): continue
    p=os.path.join(ROOT,rel)
    if os.path.getsize(p)>9000000: continue
    s=open(p,encoding='utf-8',errors='ignore').read()
    for ph in phrases:
        idx=[m.start() for m in re.finditer(re.escape(ph),s)]
        if idx:
            print('SEARCH',rel,repr(ph),'count',len(idx))
            for i in idx[:4]: print('CTX',rel,repr(s[max(0,i-220):i+320].replace(chr(10),' ')))
print('AUDIT_DONE')
