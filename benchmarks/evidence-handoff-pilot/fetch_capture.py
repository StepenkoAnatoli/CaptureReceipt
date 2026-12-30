#!/usr/bin/env python3
"""Common instrumentation: public HTTPS capture, raw and normalized UTF-8 text."""
import datetime as dt, hashlib, json, pathlib, subprocess, sys, time
from html.parser import HTMLParser
from urllib.parse import urlsplit
ROOT = pathlib.Path.cwd()
if len(sys.argv)!=2:
    sys.exit("usage: fetch_capture.py HTTPS_URL inside assigned run folder")
url=sys.argv[1]
u=urlsplit(url)
if u.scheme!="https" or not u.hostname or u.username or u.password:
    sys.exit("public HTTPS URL required")
start=json.loads((ROOT/"START.json").read_text())["epoch"]
if time.time()-start>300:
    sys.exit("five-minute session expired")
log=ROOT/"attempts.jsonl"
n=len(log.read_text().splitlines())+1 if log.exists() else 1
if n>6: sys.exit("six capture attempts exhausted")
with log.open("a") as f: f.write(json.dumps({"attempt":n,"url":url,"at":time.time()})+"\n")
base=f"s{n:02d}"
raw=ROOT/(base+".body")
r=subprocess.run(["curl","-q","-L","--proto","=https","--proto-redir","=https","--silent","--show-error","--fail","--max-time","20","--max-filesize","8388608","-o",str(raw),"-w","%{url_effective}\n%{content_type}\n",url],capture_output=True,text=True,timeout=25)
if r.returncode:
    sys.exit("fetch failed: "+r.stderr.strip()[:200])
final,ctype=r.stdout.splitlines()[:2]
when=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
data=raw.read_bytes()
if not data or len(data)>8388608: sys.exit("empty or oversized response")
class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.skip=[]; self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in {"script","style","noscript","template"}: self.skip.append(tag)
        if not self.skip and tag in {"p","div","li","h1","h2","h3","h4","h5","tr","pre","br","section","article","dt","dd"}: self.parts.append("\n")
    def handle_endtag(self,tag):
        if self.skip:
            if tag==self.skip[-1]: self.skip.pop()
        elif tag in {"p","div","li","h1","h2","h3","h4","h5","tr","pre","section","article","dt","dd"}: self.parts.append("\n")
    def handle_data(self,data):
        if not self.skip:
            self.parts.append(" ".join(data.split())+" ")
try:
    decoded=data.decode("utf-8-sig")
except UnicodeDecodeError:
    sys.exit("non-UTF-8 capture; choose another official source")
if "html" in ctype.lower() or decoded.lstrip().lower().startswith(("<!doctype html","<html")):
    p=Extract(); p.feed(decoded); p.close()
    rendered="\n".join(" ".join(line.split()) for line in "".join(p.parts).splitlines() if line.strip())+"\n"
else: rendered=decoded
if not rendered.strip(): sys.exit("empty text extraction")
path=ROOT/(base+".txt"); path.write_text(rendered,encoding="utf-8",newline="\n")
meta={"capture":path.name,"raw":raw.name,"requestedUrl":url,"url":final,"retrievedAt":when,"contentType":ctype,"rawSha256":hashlib.sha256(data).hexdigest(),"textSha256":hashlib.sha256(path.read_bytes()).hexdigest()}
with (ROOT/"sources.jsonl").open("a") as f: f.write(json.dumps(meta)+"\n")
print(json.dumps(meta))
