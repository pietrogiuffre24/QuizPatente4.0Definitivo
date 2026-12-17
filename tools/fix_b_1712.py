import json,re,collections,urllib.request,io
D=json.load(open('database_quiz.json',encoding='utf-8'))
extra=D['extra']; b=[q for q in extra if str(q.get('topic','')).startswith('b')]
before=[(q['id'],q['topic'],q.get('answer'),q.get('image')) for q in b]
print('B',len(b),sorted(collections.Counter(q['topic'] for q in b).items()))
print('EXPL',sum(1 for q in b if str(q.get('explanation') or '').strip()),'/',len(b))
for i in ['base_3932','base_4553']:
 idx=next(j for j,q in enumerate(extra) if q['id']==i)
 for q in extra[idx-3:idx+4]: print('NEIGH',i,q['id'],q['topic'],q.get('answer'),q.get('image'),repr(q['text']))
raw=urllib.request.urlopen('https://www.neca.it/assets/pdf/ListatoAB.pdf',timeout=90).read()
from pypdf import PdfReader
N=re.sub(r'\s+',' ','\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(raw)).pages))
for s in ['km/h DOMANDE','ordine di precedenza è: C, A, D, L','precedenza è: C, A, D, L']:
 k=N.lower().find(s.lower()); print('NECA_CTX',s,k,repr(N[max(0,k-500):k+300]) if k>=0 else '')
tails=[' 5 DEFINIZIONI STRADALI',' Distanziamento minimo obbligatorio',' Confine di stato',' Corsie di preselezione',' Limiti massimi generali di velocità',' Velocità (consumi',' Precedenza nei sensi unici alternati',' Divieto di transito',' Sosta vietata',' Fine del divieto',' Pannelli integrativi',' Segnali di indicazione',' Norme di comportamento']
cleaned=[]
for q in b:
 t=q['text']
 for tail in tails:
  if tail in t and len(t.split(tail)[0])>25:
   q['text']=t.split(tail)[0].strip(' .;'); cleaned.append((q['id'],t,q['text'])); break
# casi noti da log NECA
manual={'base_1228':"Il segnale raffigurato è un DIVIETO DI TRANSITO",'base_4553':"Nell'intersezione di figura l'ordine di precedenza è: C, A, D, L"}
for q in b:
 if q['id'] in manual and q['text']!=manual[q['id']]: cleaned.append((q['id'],q['text'],manual[q['id']])); q['text']=manual[q['id']]
print('CLEANED',len(cleaned))
for x in cleaned: print('CLEAN',x)
# rigenera spiegazione solo per testi puliti
ids={x[0] for x in cleaned}
for q in b:
 if q['id'] in ids:
  t=q['text'].rstrip('.')
  q['explanation']=(f"È vero: {t[0].lower()+t[1:]}. Questa è l'affermazione corretta per questo argomento." if q.get('answer') is True else f"È falso: non è corretto affermare che {t[0].lower()+t[1:]}. La risposta corretta è FALSO.")
assert before==[(q['id'],q['topic'],q.get('answer'),q.get('image')) for q in b]
with open('database_quiz.json','w',encoding='utf-8') as f: json.dump(D,f,ensure_ascii=False,separators=(',',':'))
bad={'di','a','da','in','con','su','per','tra','fra','il','lo','la','un','una','del','della','al','alla','categoria','che','e','o','non'}
rem=[q for q in b if (re.findall(r"[A-Za-zÀ-ÿ']+",q['text'].lower()) and re.findall(r"[A-Za-zÀ-ÿ']+",q['text'].lower())[-1] in bad) or len(q['text'])<25]
print('REMAIN_CAND',len(rem))
for q in rem: print('REM',q['topic'],q['id'],repr(q['text']))
for i in ['base_78','base_19','base_800','base_1228','base_3932','base_4553']:
 q=next(x for x in b if x['id']==i); print('EXAMPLE',i,q['topic'],q['text'],'|',q.get('answer'),'|',q.get('explanation'))
