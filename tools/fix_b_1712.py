import json,re,os,collections,urllib.request,io
D=json.load(open('database_quiz.json',encoding='utf-8'))
b=[q for q in D.get('extra',[]) if str(q.get('topic','')).startswith('b')]
print('B',len(b),sorted(collections.Counter(q['topic'] for q in b).items()))
bad={'di','a','da','in','con','su','per','tra','fra','il','lo','la','i','gli','le','un','uno','una','del','dello','della','dei','degli','delle','al','allo','alla','ai','agli','alle','nel','nella','categoria','che','e','o','non','è'}
def words(t): return re.findall(r"[A-Za-zÀ-ÿ']+",str(t or '').lower())
empty=[q for q in b if not str(q.get('text') or '').strip()]
trunc=[q for q in b if words(q.get('text')) and (words(q['text'])[-1] in bad or len(str(q['text']).strip())<30)]
raff=[q for q in b if re.search(r'raffigurat|in figura',str(q.get('text') or ''),re.I) and not q.get('image')]
miss=[q for q in b if q.get('image') and not str(q['image']).startswith('http') and not os.path.exists(str(q['image']).lstrip('/'))]
print('EMPTY',len(empty),'TRUNC',len(trunc),'RAFF_NOIMG',len(raff),'MISSIMG',len(miss),'EXPL_EMPTY',sum(1 for q in b if not str(q.get('explanation') or '').strip()))
for q in trunc: print('TRUNC',q['topic'],q['id'],repr(q['text']),'img',q.get('image'),'corr',q.get('correct'))
for q in raff: print('RAFF',q['topic'],q['id'],repr(q['text']))
for q in miss: print('MISS',q['topic'],q['id'],q['image'])
for i in ['base_78','base_19','base_800','base_1228']:
 q=next((x for x in b if x['id']==i),None); print('EXAMPLE',i,q)
try:
 data=urllib.request.urlopen('https://www.neca.it/assets/pdf/ListatoAB.pdf',timeout=60).read(); print('NECA_BYTES',len(data))
 from pypdf import PdfReader
 txt='\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(data)).pages)
 open('/tmp/neca.txt','w',encoding='utf-8').write(txt); print('NECA_TEXT',len(txt))
 norm=re.sub(r'\s+',' ',txt)
 for q in trunc:
  p=re.sub(r'\s+',' ',str(q['text']).strip()); j=norm.lower().find(p.lower()); print('NECA_MATCH',q['id'],j,repr(norm[j:j+300]) if j>=0 else '')
 for s in ['Con la patente di categoria','Il motociclo è un','indica l ingresso di un','Il segnale raffigurato è un']:
  j=norm.lower().find(s.lower()); print('NECA_SAMPLE',s,j,repr(norm[j:j+260]) if j>=0 else '')
except Exception as e: print('NECA_ERR',repr(e))
