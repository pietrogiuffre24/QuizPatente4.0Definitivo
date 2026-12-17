import json,re,collections,urllib.request,io
D=json.load(open('database_quiz.json',encoding='utf-8'))
extra=D['extra']; b=[q for q in extra if str(q.get('topic','')).startswith('b')]
raw=urllib.request.urlopen('https://www.neca.it/assets/pdf/ListatoAB.pdf',timeout=90).read()
from pypdf import PdfReader
N=re.sub(r'\s+',' ','\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(raw)).pages))
def seg(k):
 s=N[k:k+700]; return re.split(r'\s\d{1,2} •| DOMANDE (VERE|FALSE)| Blocco:',s)[0].strip(' .;')
for i in ['base_3932','base_5383','base_4553']:
 idx=next(j for j,q in enumerate(extra) if q['id']==i)
 for q in extra[idx-4:idx+5]: print('NEIGH',i,q['id'],q['topic'],q.get('answer'),q.get('image'),repr(q['text']))
 prev=extra[idx-1]['text']; nxt=extra[idx+1]['text']
 a=N.lower().find(prev.lower()[:60]); c=N.lower().find(nxt.lower()[:60],a if a>=0 else 0)
 print('WINDOW',i,a,c,repr(N[a:c+200]) if a>=0 and c>a else '')
# ripristina base_4553 dal listato
pat='Secondo le norme di precedenza possono impegnare'
occ=[m.start() for m in re.finditer(re.escape(pat),N,re.I)]
print('OCC4553',occ,[seg(k) for k in occ])
cands=[seg(k) for k in occ if 'incrocio' in seg(k).lower() and 60<len(seg(k))<260]
q=next(x for x in b if x['id']=='base_4553')
if cands:
 q['text']=cands[0]; t=q['text'].rstrip('.')
 q['explanation']=f"È vero: {t[0].lower()+t[1:]}. Questa è l'affermazione corretta per questo argomento."
 print('RESTORED4553',q['text'])
with open('database_quiz.json','w',encoding='utf-8') as f: json.dump(D,f,ensure_ascii=False,separators=(',',':'))
print('B',len(b),sorted(collections.Counter(x['topic'] for x in b).items()))
print('EXPL',sum(1 for x in b if str(x.get('explanation') or '').strip()),'/',len(b))
