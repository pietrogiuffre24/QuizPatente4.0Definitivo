import json, collections, re, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db=json.load(open(os.path.join(ROOT,'database_quiz.json'),encoding='utf-8'))
print('TOP_KEYS', list(db.keys()) if isinstance(db,dict) else type(db))
for k,v in (db.items() if isinstance(db,dict) else []):
    print('KEY',k,type(v).__name__,len(v) if hasattr(v,'__len__') else '')
    if isinstance(v,list) and v and isinstance(v[0],dict):
        print(' SAMPLE_KEYS',sorted(v[0].keys()))
        print(' SAMPLE',json.dumps(v[0],ensure_ascii=False)[:600])
qs=[]
def collect(x,path=''):
    if isinstance(x,list):
        for i,y in enumerate(x): collect(y,path+'/'+str(i))
    elif isinstance(x,dict):
        if any(k in x for k in ('testo','domanda','question','text','quesito')) and any(k in x for k in ('risposta','answer','correct','corretta','soluzione')):
            qs.append((path,x))
        for k,y in x.items(): collect(y,path+'/'+str(k))
collect(db)
print('QUESTIONS_FOUND',len(qs))
for path,q in qs[:3]: print('QPATH',path,json.dumps(q,ensure_ascii=False)[:800])
