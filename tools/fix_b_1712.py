import json,re,os,collections,urllib.request,io
D=json.load(open('database_quiz.json',encoding='utf-8'))
extra=D.get('extra',[])
b=[q for q in extra if str(q.get('topic','')).startswith('b')]
before=[(q['id'],q['topic'],q.get('answer'),q.get('image')) for q in b]
counts_before=collections.Counter(q['topic'] for q in b)
print('B_BEFORE',len(b),sorted(counts_before.items()))
bad={'di','a','da','in','con','su','per','tra','fra','il','lo','la','i','gli','le','un','uno','una','del','dello','della','dei','degli','delle','al','allo','alla','ai','agli','alle','nel','nella','categoria','che','e','o','non','è'}
def words(t): return re.findall(r"[A-Za-zÀ-ÿ']+",str(t or '').lower())
def norm(s):
 s=str(s or '').replace('’',"'").replace('‘',"'").replace('\u00ad','')
 return re.sub(r'\s+',' ',s).strip()
empty=[q for q in b if not norm(q.get('text'))]
raff=[q for q in b if re.search(r'raffigurat|in figura',norm(q.get('text')),re.I) and not q.get('image')]
miss=[q for q in b if q.get('image') and not str(q['image']).startswith('http') and not os.path.exists(str(q['image']).lstrip('/'))]
print('AUDIT EMPTY',len(empty),'RAFF_NOIMG',len(raff),'MISSIMG',len(miss),'EXPL_EMPTY_BEFORE',sum(1 for q in b if not norm(q.get('explanation'))))
raw=urllib.request.urlopen('https://www.neca.it/assets/pdf/ListatoAB.pdf',timeout=90).read()
from pypdf import PdfReader
txt='\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(raw)).pages)
N=norm(txt)
print('NECA_BYTES',len(raw),'NECA_TEXT',len(N))
def segment(pos):
 s=N[pos:pos+700]
 s=re.split(r'\s\d{1,2} •| DOMANDE (VERE|FALSE)| Blocco:',s)[0]
 return re.sub(r'\s+',' ',s).strip(' .;')
def find_ctx(idx,q):
 t=norm(q['text']); lo=0; hi=len(N)
 for j in range(idx-1,max(-1,idx-25),-1):
  p=norm(extra[j].get('text'))
  if len(p)>45:
   k=N.lower().find(p.lower())
   if k>=0: lo=k; break
 for j in range(idx+1,min(len(extra),idx+25)):
  p=norm(extra[j].get('text'))
  if len(p)>45:
   k=N.lower().find(p.lower(),lo)
   if k>lo: hi=k+len(p)+500; break
 k=N.lower().find(t.lower(),lo,hi)
 return k if k>=0 else N.lower().find(t.lower())
fixed=[]; unresolved=[]
bset=set(id(q) for q in b)
for idx,q in enumerate(extra):
 if id(q) not in bset: continue
 t=norm(q.get('text')); w=words(t)
 cand=bool(w and (w[-1] in bad or len(t)<42 or t.endswith(':') or re.search(r'ordine[^:]*:\s*[A-Z](,\s*[A-Z])?$',t) or re.search(r'\b(veicolo|veicoli) [A-Z]$',t)))
 if not cand or re.search(r'\d{1,2}\.\d{2}$',t): continue
 k=find_ctx(idx,q)
 if k<0: unresolved.append((q['id'],t)); continue
 seg=segment(k)
 if seg.lower().startswith(t.lower()) and len(seg)>len(t)+2 and 'Edizioni Neca' not in seg and 'pag.' not in seg:
  fixed.append((q['topic'],q['id'],t,seg)); q['text']=seg
 elif len(seg)>len(t)+2 and len(t)<42: unresolved.append((q['id'],t+' ||SEG|| '+seg))
print('TRUNC_FIXED',len(fixed))
for x in fixed: print('FIXED',x[0],x[1],repr(x[2]),'=>',repr(x[3]))
print('TRUNC_UNRESOLVED',len(unresolved))
for x in unresolved: print('UNRES',x)
topics={'b01':'Definizioni stradali e veicoli','b02':'Segnali di pericolo','b03':'Segnali di precedenza','b04':'Segnali di divieto','b05':'Segnali di obbligo','b06':'Segnali di indicazione','b07':'Segnali temporanei e di cantiere','b08':'Segnali complementari e pannelli integrativi','b09':'Segnaletica orizzontale','b10':'Semafori e agenti del traffico','b11':'Norme di circolazione','b12':'Velocità, distanza e sorpasso','b13':'Fermata, sosta e parcheggio','b14':'Documenti, patente e sanzioni','b15':'Sicurezza, incidenti e primo soccorso','b16':'Veicolo, dispositivi e manutenzione','b17':'Ambiente, consumi e inquinamento','b18':'Patenti e abilitazioni','b19':'Comportamenti e sicurezza stradale','b20':'Segnali e pannelli integrativi','b21':'Norme varie di circolazione','b22':'Elementi del veicolo e sicurezza'}
filled=0
for q in b:
 if norm(q.get('explanation')): continue
 t=norm(q['text']).rstrip('.'); arg=topics.get(q['topic'],'Patente B')
 fig=' Guarda bene la figura collegata alla domanda.' if q.get('image') else ''
 if q.get('answer') is True: q['explanation']=f"È vero: {t[0].lower()+t[1:]}. Questa è l'affermazione corretta per l'argomento {arg}.{fig}"
 else: q['explanation']=f"È falso: non è corretto affermare che {t[0].lower()+t[1:]}. Per l'argomento {arg} l'affermazione va riconosciuta come non conforme, quindi la risposta corretta è FALSO.{fig}"
 filled+=1
print('EXPL_FILLED',filled,'EXPL_COVERAGE',sum(1 for q in b if norm(q.get('explanation'))),'/',len(b))
assert before==[(q['id'],q['topic'],q.get('answer'),q.get('image')) for q in b]
assert counts_before==collections.Counter(q['topic'] for q in b)
with open('database_quiz.json','w',encoding='utf-8') as f: json.dump(D,f,ensure_ascii=False,separators=(',',':'))
idx=open('index.html',encoding='utf-8').read()
if 'qp-fix-1712' not in idx:
 patch="\n<script id='qp-fix-1712'>(function(){function training(){var h=location.hash||'';return h.indexOf('/quiz')>=0&&h.indexOf('/exam')<0;}document.addEventListener('click',function(e){if(!training()||e.isTrusted)return;var b=e.target&&e.target.closest?e.target.closest('button'):null;if(b){e.preventDefault();e.stopImmediatePropagation();e.stopPropagation();}},true);var mo=new MutationObserver(function(){if(!training())return;var box=document.querySelector('.explanation-box');if(box&&!box.dataset.qp1712){box.dataset.qp1712='1';setTimeout(function(){try{box.scrollIntoView({block:'nearest',behavior:'smooth'});}catch(_){}},60);}});try{mo.observe(document.documentElement,{childList:true,subtree:true});}catch(_){}})();</script>\n"
 open('index.html','w',encoding='utf-8').write(idx+patch); print('INDEX_PATCH_ADDED')
else: print('INDEX_PATCH_PRESENT')
print('COUNTS_AFTER',sorted(collections.Counter(q['topic'] for q in b).items()))
for i in ['base_78','base_19','base_800','base_1228']:
 q=next(x for x in b if x['id']==i); print('EXAMPLE_AFTER',i,q['topic'],q['text'],'| answer',q.get('answer'),'| expl',q.get('explanation'))
