import json, pathlib, hashlib, statistics
root=pathlib.Path(__file__).resolve().parent
public=root/'public'
def read(p,default=None):
    return json.loads(p.read_text()) if p.exists() else default
def lines(p):
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
def write(name,obj):
    (public/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def redactor(row):
    row=dict(row)
    if isinstance(row.get('quote'),str):
        q=row.pop('quote')
        row['quoteSha256']=hashlib.sha256(q.encode()).hexdigest()
        row['quoteWords']=len(q.split())
    return row
metrics=read(root/'metrics.json')
grades=[]
for p in sorted(root.glob('grade[1-5].json')):
    grades.extend(read(p))
bylabel={x['label']:x for x in grades}
assert len(bylabel)==20
answers={'A':{},'B':{}}
sources={};attempts={};receipts={};gates={}
for m in metrics:
    name=m['task']+'-'+m['arm']
    p=root/'runs'/(name+'-handoff')
    if not p.exists(): p=root/'runs'/name
    ans=read(p/'answer.json')
    draft=read(p/'draft1.json')
    answers[m['arm']][name]={'firstDraft':[redactor(x) for x in draft] if draft else None,'final':[redactor(x) for x in ans] if ans else None,'blocked':read(p/'blocked.json')}
    sources[name]=lines(p/'sources.jsonl')
    attempts[name]=lines(p/'attempts.jsonl')
    receipts[name]=[read(x) for x in sorted(p.glob('*.receipt.json'))]
    gates[name]=[{**g,'rows':[redactor(r) for r in g['rows']]} for g in lines(p/'gate.jsonl')]
    grade=bylabel[m['label']]
    m['score']=sum(x['score'] for x in grade['items'])
    m['material_integrity_errors']=sum(bool(x['materialIntegrityError']) for x in grade['items'])
    assert len(grade['items'])==3
    wordcounts={}
    for ck,row in zip(m['checks'],ans or []):
        if 'quote_words' in ck:
            wordcounts[row['source']]=wordcounts.get(row['source'],0)+ck['quote_words']
    m['quote_budget_ok']=all(x.get('quote_words',0)<=12 for x in m['checks']) and all(n<=25 for n in wordcounts.values())
for a in ('A','B'):
    write('ANSWERS-'+a+'.json',answers[a])
for name,obj in [('METRICS.json',metrics),('BLIND-GRADES.json',grades),('SOURCE-MANIFEST.json',sources),('ATTEMPTS.json',attempts),('RECEIPTS.json',receipts),('GATE-LOGS.json',gates)]: write(name,obj)
a=[m for m in metrics if m['arm']=='A']; b=[m for m in metrics if m['arm']=='B']
ratios=[y['elapsed']/x['elapsed'] for x,y in zip(a,b)]
print("Scores",sum(x['score'] for x in a),sum(y['score'] for y in b))
print("Time",sum(x['elapsed'] for x in a),sum(y['elapsed'] for y in b),statistics.median(ratios))
for x,y,r in zip(a,b,ratios): print(x['task'],x['score'],y['score'],round(x['elapsed'],2),round(y['elapsed'],2),round(r,3),y['gate_pass'],y['gate_refusals'],x['draft_changes'],y['draft_changes'])
print("Gate passes",sum(bool(m['gate_pass']) for m in b),"refusals",sum(m['gate_refusals'] for m in b),"material integrity",sum(m['material_integrity_errors'] for m in metrics))
print("Attempts",sum(m['attempts'] for m in a),sum(m['attempts'] for m in b),"captures",sum(m['captures'] for m in a),sum(m['captures'] for m in b))
print("All quote/hash checks",all(m['quote_budget_ok'] and m['all_capture_hashes_match'] and all(c.get('url_exact') and c.get('quote_present') and c.get('unchanged') for c in m['checks']) for m in metrics))
print("Handoffs",sum(m['handoff_exists'] for m in metrics))
