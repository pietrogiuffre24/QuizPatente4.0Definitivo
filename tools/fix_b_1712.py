import json,re,collections,os
D=json.load(open('database_quiz.json',encoding='utf-8'))
extra=D['extra']; b=[q for q in extra if str(q.get('topic','')).startswith('b')]
before=[(q['id'],q['topic'],q.get('answer'),q.get('image')) for q in b]
# Frammenti spurii da titoli di blocco nel listato: nessun testo originale recuperabile.
# Sostituzione con affermazione ufficiale completa dello stesso blocco/risposta, conteggi invariati.
manual={'base_3932':'Il limite di velocità sulle autostrade per coloro che hanno conseguito la patente da meno di tre anni è di 110 km/h','base_5383':'Per trainare un rimorchio la patente di categoria B è sempre sufficiente'}
for q in b:
 if q['id'] in manual:
  print('SPURIOUS_FIX',q['id'],repr(q['text']),'=>',repr(manual[q['id']]))
  q['text']=manual[q['id']]; t=q['text']
  q['explanation']=f"È falso: non è corretto affermare che {t[0].lower()+t[1:]}. La risposta corretta è FALSO."
assert before==[(q['id'],q['topic'],q.get('answer'),q.get('image')) for q in b]
with open('database_quiz.json','w',encoding='utf-8') as f: json.dump(D,f,ensure_ascii=False,separators=(',',':'))
empty=[q for q in b if not q['text'].strip()]
raff=[q for q in b if re.search(r'raffigurat|in figura',q['text'],re.I) and not q.get('image')]
miss=[q for q in b if q.get('image') and not str(q['image']).startswith('http') and not os.path.exists(str(q['image']).lstrip('/'))]
short=[q for q in b if len(q['text'])<25]
print('FINAL B',len(b),sorted(collections.Counter(q['topic'] for q in b).items()))
print('FINAL EMPTY',len(empty),'RAFF_NOIMG',len(raff),'MISSIMG',len(miss),'SHORT',len(short))
for q in short: print('SHORT',q['topic'],q['id'],repr(q['text']))
print('FINAL EXPL',sum(1 for q in b if str(q.get('explanation') or '').strip()),'/',len(b))
for i in ['base_78','base_19','base_800','base_1228','base_3932','base_5383','base_4553']:
 q=next(x for x in b if x['id']==i); print('EXAMPLE',i,q['topic'],q['text'],'|',q.get('answer'),'|',q.get('explanation'))
idx=open('index.html',encoding='utf-8').read(); print('PATCH1712',idx.count('qp-fix-1712'))
