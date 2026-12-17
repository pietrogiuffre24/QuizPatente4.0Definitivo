import json,re,collections,urllib.request,io
D=json.load(open('database_quiz.json',encoding='utf-8'))
extra=D['extra']; b=[q for q in extra if str(q.get('topic','')).startswith('b')]
raw=urllib.request.urlopen('https://www.neca.it/assets/pdf/ListatoAB.pdf',timeout=90).read()
from pypdf import PdfReader
N=re.sub(r'\s+',' ','\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(raw)).pages))
for pat in ['patente da meno di tre anni','chilogrammi','massa complessiva a pieno carico']:
 occ=[m.start() for m in re.finditer(re.escape(pat),N,re.I)]
 print('OCC',pat,len(occ))
 for k in occ: print('CTX',pat,repr(N[max(0,k-220):k+260]))
# base_4553: testo originale completo era l'ordine C,A,D,L
q=next(x for x in b if x['id']=='base_4553')
q['text']="Nell'intersezione di figura l'ordine di precedenza è: C, A, D, L"
t=q['text']; q['explanation']=f"È vero: {t[0].lower()+t[1:]}. Questa è l'affermazione corretta per questo argomento. Guarda bene la figura collegata alla domanda."
print('4553',q)
for i in ['base_3932','base_5383']:
 idx=next(j for j,x in enumerate(extra) if x['id']==i)
 for x in extra[idx-5:idx+6]: print('NEIGH',i,x['id'],x['topic'],x.get('answer'),repr(x['text']))
with open('database_quiz.json','w',encoding='utf-8') as f: json.dump(D,f,ensure_ascii=False,separators=(',',':'))
print('B',len(b),'EXPL',sum(1 for x in b if str(x.get('explanation') or '').strip()),'/',len(b),sorted(collections.Counter(x['topic'] for x in b).items()))
