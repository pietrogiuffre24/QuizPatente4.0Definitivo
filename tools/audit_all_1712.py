import json,collections,re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qs=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8')).get('extra') or []
files=[]
for dp,dn,fn in os.walk(ROOT):
    dn[:]=[d for d in dn if d!='.git']
    for f in fn: files.append(os.path.relpath(os.path.join(dp,f),ROOT).replace(os.sep,'/'))
fset=set(files)
STRONG={'di','che','e','alle','per','il','ordine','se','da','la','con','o','del','una','seguenti','le','su','un','nel','alla','come','quando','non','gli','della','dei','in','a'}
def words(s): return re.findall(r"[A-Za-z\u00c0-\u00ff']+",s.lower())
strong=[]; empty=[]
for q in qs:
    t=(q.get('text') or '').strip(); w=words(t)
    if len(t)<15: empty.append(q)
    elif q.get('type')!='mc' and w and w[-1] in STRONG and not re.search(r'categoria [A-Z]$',t) and not re.search(r'patente [A-Z]$',t): strong.append((q,w[-1]))
print('STRONG_COUNT',collections.Counter((q.get('group'),bw) for q,bw in strong))
print('STRONG_TOTAL_GROUP',collections.Counter(q.get('group') for q,bw in strong))
for bw in sorted(set(b for q,b in strong)):
    print('STRONG_EX',bw)
    for q,b in [x for x in strong if x[1]==bw][:8]: print('SX',bw,q.get('group'),q.get('topic'),q.get('id'),'ans=',q.get('answer'),'txt=',repr(q.get('text')))
print('EMPTY_ALL',len(empty))
for q in empty: print('EM',q.get('group'),q.get('topic'),q.get('id'),'type=',q.get('type'),'ans=',q.get('answer'),'img=',q.get('image'),'opts=',q.get('options'),'txt=',repr(q.get('text')))
print('MC_CHECK')
for q in qs:
    if q.get('type')=='mc':
        o=q.get('options') or []
        if len(o)<2 or any(len(str(x).strip())<1 for x in o): print('MCBAD',q.get('group'),q.get('topic'),q.get('id'),o,repr(q.get('text')))
print('DUP_IDS',[k for k,v in collections.Counter(q.get('id') for q in qs).items() if v>1][:20])
print('EXPL_LEN',[(g,min(len((q.get('explanation') or '')) for q in qs if q.get('group')==g),collections.Counter(len((q.get('explanation') or ''))<20 for q in qs if q.get('group')==g)) for g in sorted(set(q.get('group') for q in qs))])
for g in sorted(set(q.get('group') for q in qs)):
    ex=[q for q in qs if q.get('group')==g and (q.get('explanation') or '')][:2]
    for q in ex: print('EXPL_EX',g,q.get('topic'),q.get('id'),repr((q.get('explanation') or '')[:220]))
rc=[q for q in qs if q.get('group')=='rcqc' and q.get('image') and str(q.get('image')) not in fset]
alt=0; altex=[]
for q in rc:
    m=re.search(r'(\d+)\.png$',str(q.get('image')))
    cands=[]
    if m:
        n=int(m.group(1)); cands=[f'img/base/figura_{n}.png',f'img/base/figura_{n:03d}.png',f'img/figura_{n}.png',f'img/sup/figura_{n}.png']
    hit=[c for c in cands if c in fset]
    if hit: alt+=1
    elif len(altex)<10: altex.append((q.get('id'),q.get('image'),cands))
print('RCQC_IMG_MISSING',len(rc),'ALT_BASE_EXISTS',alt,'NOALT_EX',altex)
print('NAUTICA_FILES',sorted(f for f in files if f.startswith('img/nautica/'))[:200])
print('REVISIONE_CQC_FILES',[f for f in files if 'revisione' in f])
idx=open(os.path.join(ROOT,'index.html'),encoding='utf-8',errors='ignore').read()
print('INDEX_LEN',len(idx))
for marker in ['qp-fix-1712','database_quiz','qp_local_','revisione-cqc','nautica','figura_','explanation','Spiegazione']:
    pos=[m.start() for m in re.finditer(re.escape(marker),idx)]
    print('MARKER',marker,'count',len(pos),'pos',pos[:20])
for start in [m.start() for m in re.finditer('qp-fix-1712',idx)][:6]:
    print('PATCH_CHUNK',start,repr(idx[max(0,start-300):start+2600]))
pos=idx.find('database_quiz')
print('DB_CHUNK',repr(idx[max(0,pos-500):pos+3500]))
print('AUDIT4_DONE')
