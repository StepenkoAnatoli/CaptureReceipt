#!/usr/bin/env python3
"""Thin instrumented invocation of the unchanged CaptureReceipt CLI against draft citations."""
import json,pathlib,subprocess,sys,time
root=pathlib.Path.cwd()
cli=pathlib.Path(sys.argv[1]).resolve()
draft=pathlib.Path(sys.argv[2])
if time.time()-json.loads((root/"START.json").read_text())["epoch"]>300:
    sys.exit("session expired")
data=json.loads(draft.read_text())
if not isinstance(data,list) or len(data)!=3: sys.exit("expected three decisions")
sources={m["capture"]:m for m in map(json.loads,(root/"sources.jsonl").read_text().splitlines())}
rows=[]
for i,row in enumerate(data,1):
    if row.get("source") is None: continue
    p=row["source"]
    if p not in sources: sys.exit("draft names unknown capture (not a substantive gate catch)")
    receipt=p+".receipt.json"
    args=["node",str(cli),"verify",receipt,"--url",row["url"],"--quote",row["quote"]]
    r=subprocess.run(args,capture_output=True,text=True,timeout=15)
    rows.append({"item":i,"capture":p,"url":row["url"],"quote":row["quote"],"exit":r.returncode,"stdout":r.stdout,"stderr":r.stderr})
with (root/"gate.jsonl").open("a") as f: f.write(json.dumps({"draft":draft.name,"at":time.time(),"rows":rows})+"\n")
print(json.dumps(rows))
sys.exit(0 if rows and all(row["exit"]==0 for row in rows) else 1)
