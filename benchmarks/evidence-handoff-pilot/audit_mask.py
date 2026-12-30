import hashlib,json, pathlib,random,shutil
root=pathlib.Path.cwd()
tasks=json.loads((root/'pack/TASKS.json').read_text())
masked=root/'masked';masked.mkdir(exist_ok=False)
metrics=[]; mapping={}
labels=[f'P{n:02d}' for n in range(1,21)]
random.Random(20261230).shuffle(labels)
for t in tasks:
 for arm in ('A','B'):
    name=t['id']+'-'+arm
    original=root/'runs'/name
    p=root/'runs'/(name+'-handoff')
    if not p.exists(): p=original
    label=labels.pop();mapping[label]=name
    dest=masked/label;dest.mkdir()
    (dest/'task.json').write_text(json.dumps(t,indent=2))
    start=json.loads((p/'START.json').read_text())['epoch'] if (p/'START.json').exists() else None
    end=json.loads((p/'END.json').read_text())['epoch'] if (p/'END.json').exists() else None
    elapsed=end-start if start is not None and end is not None else 300
    expired=elapsed>300 or elapsed<0
    if expired: elapsed=300
    srcs=list(map(json.loads,(p/'sources.jsonl').read_text().splitlines())) if (p/'sources.jsonl').exists() else []
    sourceMap={s['capture']:s for s in srcs}
    for s in srcs:
        for k in ('capture','raw'):
            f=p/s[k]
            if f.exists():
                shutil.copyfile(f,dest/f.name)
    (dest/'sources.jsonl').write_text(''.join(json.dumps(s)+'\n' for s in srcs))
    try:
        ans=json.loads((p/'answer.json').read_text())
        if not isinstance(ans,list) or len(ans)!=3: raise ValueError('wrong shape')
    except (FileNotFoundError,ValueError): ans=None
    gates=list(map(json.loads,(p/'gate.jsonl').read_text().splitlines())) if (p/'gate.jsonl').exists() else []
    gate_pass=bool(gates and gates[-1]['rows'] and all(r['exit']==0 for r in gates[-1]['rows']))
    if arm=='B' and ans is not None and gate_pass:
        try: gate_pass=ans==json.loads((p/gates[-1]['draft']).read_text())
        except Exception: gate_pass=False
    complete=bool(ans is not None and not expired and (arm=='A' or gate_pass))
    (dest/'answer.json').write_text(json.dumps(ans if complete else None,indent=2,ensure_ascii=False))
    checks=[]
    for i,r in enumerate(ans or [],1):
        if r.get('source') is None:
            checks.append({'item':i,'status':'uncited'});continue
        m=sourceMap.get(r['source'])
        if not m:
            checks.append({'item':i,'status':'unknown capture'});continue
        f=p/m['capture']
        if not f.exists():
            checks.append({'item':i,'status':'missing capture'});continue
        data=f.read_bytes()
        checks.append({'item':i,'url_exact':r.get('url')==m['url'],'quote_present':isinstance(r.get('quote'),str) and bool(r['quote']) and r['quote'] in data.decode('utf-8'),'unchanged':hashlib.sha256(data).hexdigest()==m['textSha256'],'quote_words':len((r.get('quote') or '').split())})
    original_draft=original/'draft1.json'
    draft=json.loads(original_draft.read_text()) if original_draft.exists() else None
    draft_changes=bool(ans is not None and draft is not None and ans!=draft)
    handoff_exists=(root/'runs'/(name+'-handoff')).exists()
    rawchecks=[]
    for m in srcs:
        for filekey,hashkey in [('raw','rawSha256'),('capture','textSha256')]:
            f=p/m[filekey]
            rawchecks.append({'file':m[filekey],'matches':f.exists() and hashlib.sha256(f.read_bytes()).hexdigest()==m[hashkey]})
    metrics.append({'handoff_exists':handoff_exists,'draft_changes':draft_changes,'all_capture_hashes_match':all(x['matches'] for x in rawchecks),'capture_checks':rawchecks,'task':t['id'],'arm':arm,'label':label,'elapsed':elapsed,'start':start,'end':end,'expired':expired,'complete':complete,'captures':len(srcs),'attempts':len((p/'attempts.jsonl').read_text().splitlines()) if (p/'attempts.jsonl').exists() else 0,'gate_pass':gate_pass if arm=='B' else None,'gate_attempts':len(gates),'gate_refusals':sum(r['exit']!=0 for g in gates for r in g['rows']),'checks':checks})
(root/'mapping.json').write_text(json.dumps(mapping,indent=2))
(root/'metrics.json').write_text(json.dumps(metrics,indent=2))
print('packets:',len(metrics),'complete:',sum(m['complete'] for m in metrics))
